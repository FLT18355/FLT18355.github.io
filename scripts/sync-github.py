#!/usr/bin/env python3
"""把 GitHub 上的数据同步进 data/*.yaml，喵~

- 手工字段（中文简介、置顶标记、语言颜色）读 data/manual/github.toml
- stars / updated / 最近动态 / 贡献日历都实时抓
- 任何一部分抓失败就保留原来的文件，不让构建挂掉
"""

import json
import subprocess
import sys
import tomllib
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANUAL_PATH = ROOT / "data" / "manual" / "github.toml"
GITHUB_PATH = ROOT / "data" / "github.yaml"
CONTRIB_PATH = ROOT / "data" / "contributions.yaml"

# 没在 toml 里配颜色的语言，按这个顺序轮着来，喵~
# 避开已经用掉的颜色，免得两个语言撞色
FALLBACK_COLORS = ["#b4befe", "#a6e3a1", "#f5c2e7", "#74c7ec"]
OTHER = "其他"


def q(value):
    """YAML 双引号标量，JSON 的转义规则在这儿正好通用。"""
    return json.dumps(str(value), ensure_ascii=False)


def run(cmd):
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd[:3])} 失败：{proc.stderr.strip()}")
    return proc.stdout


def gh_json(*args):
    return json.loads(run(["gh", "api", *args]))


def gh_graphql(query):
    return json.loads(run(["gh", "api", "graphql", "-f", f"query={query}"]))


def fetch_repos(login):
    """仓库可能不止一页，翻到底为止。"""
    repos, page = [], 1
    while True:
        batch = gh_json(f"users/{login}/repos?per_page=100&page={page}&sort=pushed")
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return repos


def fetch_calendar(login):
    query = f'''query {{
  user(login: "{login}") {{
    contributionsCollection {{
      contributionCalendar {{
        totalContributions
        weeks {{ contributionDays {{ date contributionCount }} }}
      }}
    }}
  }}
}}'''
    data = gh_graphql(query)
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def level_for(count, peak):
    """0-4 档，按相对峰值分，跟热力图的深浅对应，喵~"""
    if count <= 0 or peak <= 0:
        return 0
    ratio = count / peak
    if ratio > 0.5:
        return 4
    if ratio > 0.25:
        return 3
    if ratio > 0.1:
        return 2
    return 1


def event_kind(event):
    """归一化成短名字，页面统计活动类型要用，喵~"""
    kind = event.get("type") or ""
    payload = event.get("payload") or {}
    if kind == "CreateEvent":
        return {
            "repository": "repo",
            "branch": "branch",
            "tag": "tag",
        }.get(payload.get("ref_type"), "create")
    return {
        "PushEvent": "push",
        "WatchEvent": "star",
        "ForkEvent": "fork",
        "DeleteEvent": "delete",
        "ReleaseEvent": "release",
        "IssuesEvent": "issue",
        "PullRequestEvent": "pr",
        "PublicEvent": "public",
    }.get(kind, "other")


def describe_event(event):
    """把 GitHub 的事件翻译成人话，喵~"""
    kind = event["type"]
    repo = event["repo"]["name"]
    short = repo.split("/")[-1]
    payload = event.get("payload") or {}

    if kind == "PushEvent":
        commits = payload.get("commits") or []
        if len(commits) == 1:
            return f"更新了 {short} 仓库，1 个提交"
        if len(commits) > 1:
            return f"更新了 {short} 仓库，{len(commits)} 个提交"
        return f"更新了 {short} 仓库"
    if kind == "WatchEvent":
        return f"Star 了 {repo}"
    if kind == "ForkEvent":
        return f"复刻了 {repo}"
    if kind == "CreateEvent":
        ref_type = payload.get("ref_type")
        ref = payload.get("ref")
        if ref_type == "repository":
            return f"创建了仓库 {short}"
        if ref_type == "branch":
            return f"在 {short} 新建了分支 {ref}"
        if ref_type == "tag":
            return f"在 {short} 打了标签 {ref}"
        return f"在 {short} 创建了 {ref_type}"
    if kind == "DeleteEvent":
        return f"在 {short} 删除了 {payload.get('ref_type')}"
    if kind == "ReleaseEvent":
        tag = (payload.get("release") or {}).get("tag_name", "")
        return f"发布了 {short} {tag}".strip()
    if kind == "IssuesEvent":
        action = {"opened": "开了", "closed": "关了", "reopened": "重开了"}.get(payload.get("action"), "处理了")
        return f"在 {short} {action} issue"
    if kind == "PullRequestEvent":
        action = {"opened": "开了", "closed": "关了", "reopened": "重开了"}.get(payload.get("action"), "处理了")
        return f"在 {short} {action} PR"
    if kind == "PublicEvent":
        return f"公开了仓库 {short}"
    return f"在 {short} 有新的 {kind}"


def build_github(repos, events, manual):
    profile = manual.get("profile", {})
    login = profile.get("login", "FLT18355")
    hand = manual.get("repos", {})
    colors = manual.get("languages", {}).get("colors", {})
    language_max = manual.get("language_max", 5)

    user = gh_json(f"users/{login}")

    # 仓库：按最近推送排序，手工字段优先
    ordered = sorted(repos, key=lambda r: r.get("pushed_at") or "", reverse=True)
    rows = []
    for repo in ordered:
        name = repo["name"]
        entry = hand.get(name, {})
        rows.append({
            "name": name,
            "desc": entry.get("desc") or repo.get("description") or "暂无简介。",
            "language": repo.get("language") or "",
            "stars": repo.get("stargazers_count", 0),
            "updated": (repo.get("pushed_at") or "")[:10],
            "url": repo.get("html_url") or f"https://github.com/{login}/{name}",
            "fork": bool(repo.get("fork")),
            "pinned": bool(entry.get("pinned")),
        })

    # 语言分布：其他永远垫底，同 count 保持首次出现的顺序，喵~
    counts = Counter(row["language"] or OTHER for row in rows)
    names = sorted(counts, key=lambda n: (n == OTHER, -counts[n]))
    langs, spare = [], 0
    for name in names:
        color = colors.get(name)
        if not color:
            color = FALLBACK_COLORS[spare % len(FALLBACK_COLORS)]
            spare += 1
        langs.append({"name": name, "count": counts[name], "color": color})

    # 最近动态：同一天同一件事只留一条
    seen, activity = set(), []
    for event in events:
        date = (event.get("created_at") or "")[:10]
        text = describe_event(event)
        key = (date, text)
        if key in seen:
            continue
        seen.add(key)
        activity.append({
            "date": date,
            "text": text,
            "type": event_kind(event),
            "url": f"https://github.com/{event['repo']['name']}",
        })
        if len(activity) >= 12:
            break

    # events 接口返回的顺序本身就不严格，自己按日期排一下，喵~
    activity.sort(key=lambda item: item["date"], reverse=True)

    lines = ["profile:"]
    lines.append(f'  login: {q(login)}')
    lines.append(f'  name: {q(profile.get("name") or login)}')
    lines.append(f'  url: {q(user.get("html_url") or f"https://github.com/{login}")}')
    lines.append(f'  followers: {user.get("followers", 0)}')
    lines.append(f'  following: {user.get("following", 0)}')
    lines.append(f'  stars: {sum(row["stars"] for row in rows)}')
    lines.append(f'  joined: {q((user.get("created_at") or "")[:10])}')
    if profile.get("summary"):
        lines.append(f'  summary: {q(profile["summary"])}')
    focus = profile.get("focus") or []
    if focus:
        lines.append("  focus:")
        for item in focus:
            lines.append(f"    - {q(item)}")
    lines.append("")
    lines.append(f"language_max: {language_max}")
    lines.append("")
    lines.append("languages:")
    for lang in langs:
        lines.append(f"  - name: {q(lang['name'])}")
        lines.append(f"    count: {lang['count']}")
        lines.append(f"    color: {q(lang['color'])}")
    lines.append("")
    lines.append("repos:")
    for row in rows:
        lines.append(f"  - name: {q(row['name'])}")
        lines.append(f"    desc: {q(row['desc'])}")
        lines.append(f"    language: {q(row['language'])}")
        lines.append(f"    stars: {row['stars']}")
        lines.append(f"    updated: {q(row['updated'])}")
        lines.append(f"    url: {q(row['url'])}")
        lines.append(f"    fork: {'true' if row['fork'] else 'false'}")
        lines.append(f"    pinned: {'true' if row['pinned'] else 'false'}")
    lines.append("")
    lines.append("activity:")
    for item in activity:
        lines.append(f"  - date: {q(item['date'])}")
        lines.append(f"    text: {q(item['text'])}")
        lines.append(f"    type: {item['type']}")
        lines.append(f"    url: {q(item['url'])}")
    lines.append("")

    return "\n".join(lines), len(rows), len(activity)


def build_contributions(calendar):
    weeks = calendar["weeks"]
    days = [day for week in weeks for day in week["contributionDays"]]
    if not days:
        raise RuntimeError("贡献日历是空的")

    total = sum(day["contributionCount"] for day in days)
    peak = max((day["contributionCount"] for day in days), default=0)
    active = sum(1 for day in days if day["contributionCount"] > 0)

    lines = [
        f"total: {total}",
        f"active_days: {active}",
        f"start: {q(days[0]['date'])}",
        f"end: {q(days[-1]['date'])}",
        f"max: {peak}",
        "weeks:",
    ]
    for week in weeks:
        lines.append("  - days:")
        for day in week["contributionDays"]:
            count = day["contributionCount"]
            lines.append(f'      - [{q(day["date"])}, {count}, {level_for(count, peak)}]')
    lines.append("")

    return "\n".join(lines), total, active


def main():
    if not MANUAL_PATH.exists():
        print(f"缺少手工配置：{MANUAL_PATH}", file=sys.stderr)
        return 1

    with MANUAL_PATH.open("rb") as handle:
        manual = tomllib.load(handle)

    login = manual.get("profile", {}).get("login", "FLT18355")
    status = 0

    # 先算两份内容，都成功再落盘，避免写一半，喵~
    try:
        repos = fetch_repos(login)
        events = gh_json(f"users/{login}/events/public?per_page=100")
        text, repo_count, event_count = build_github(repos, events, manual)
    except Exception as error:  # noqa: BLE001
        print(f"仓库与动态没抓到，保留原文件：{error}", file=sys.stderr)
        text = None
        status = 1

    if text is not None:
        GITHUB_PATH.write_text(text, encoding="utf-8")
        print(f"github.yaml 已更新：{repo_count} 个仓库，{event_count} 条动态")

    try:
        calendar = fetch_calendar(login)
        contrib, total, active = build_contributions(calendar)
    except Exception as error:  # noqa: BLE001
        print(f"贡献日历没抓到，保留原文件：{error}", file=sys.stderr)
        contrib = None
        status = 1

    if contrib is not None:
        CONTRIB_PATH.write_text(contrib, encoding="utf-8")
        print(f"contributions.yaml 已更新：{total} 次贡献，{active} 个活跃日")

    return status


if __name__ == "__main__":
    sys.exit(main())
