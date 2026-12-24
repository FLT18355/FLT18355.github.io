#!/usr/bin/env python3
"""生成 OG 卡片图，喵~

读 content/ 里每篇文章的 frontmatter，画一张 Catppuccin Mocha 的卡片，
再用 rsvg-convert 转成 1200x630 的 PNG，放到 static/og/。

依赖：python3 标准库 + rsvg-convert + Noto CJK 字体。
用法：
    python3 scripts/gen-og.py            # 只补缺失或过期的
    python3 scripts/gen-og.py --force    # 全部重画
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
OUT_DIR = ROOT / "static" / "og"

SITE_NAME = "FLT18355"
SITE_DESC = "在终端里，做点好用的东西。Rust、终端工具与项目记录。"

W, H = 1200, 630
PAD = 80

# Catppuccin Mocha，喵~
C = {
    "base": "#1e1e2e",
    "mantle": "#181825",
    "crust": "#11111b",
    "surface": "#313244",
    "overlay": "#7f849c",
    "subtext": "#a6adc8",
    "text": "#cdd6f4",
    "mauve": "#cba6f7",
    "lavender": "#b4befe",
    "pink": "#f5c2e7",
    "peach": "#fab387",
    "teal": "#94e2d5",
    "sapphire": "#74c7ec",
}

PALETTE = ["mauve", "lavender", "pink", "peach", "teal", "sapphire"]

SERIF = "Noto Serif CJK SC, Source Han Serif SC, serif"
SANS = "Noto Sans CJK SC, Source Han Sans SC, sans-serif"
MONO = "JetBrains Mono, Noto Sans Mono CJK SC, monospace"


def esc(text: str) -> str:
    """XML 转义，别让 & < > 把 SVG 弄坏喵~"""
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def width_of(ch: str) -> float:
    """粗略估一下字宽：中文算 1，西文和数字算 0.55。"""
    return 1.0 if ord(ch) > 0x2E80 else 0.55


def wrap(text: str, max_units: float, max_lines: int) -> list[str]:
    """按估算宽度折行，超出行数就省略。"""
    text = re.sub(r"\s+", " ", text).strip()
    lines: list[str] = []
    current = ""
    used = 0.0

    for ch in text:
        w = width_of(ch)
        if used + w > max_units and current:
            lines.append(current)
            current, used = ch, w
            if len(lines) == max_lines:
                break
        else:
            current += ch
            used += w

    if current and len(lines) < max_lines:
        lines.append(current)

    consumed = sum(len(line) for line in lines)
    if consumed < len(text) and lines:
        lines[-1] = lines[-1][:-1] + "…" if lines[-1] else "…"

    return lines


def parse_front_matter(path: Path) -> dict:
    """只认几个简单字段，够画卡片就行。"""
    raw = path.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---", raw, re.S)
    data: dict[str, str] = {}
    if not match:
        return data

    for line in match.group(1).splitlines():
        kv = re.match(r"^(\w+):\s*(.*)$", line)
        if not kv:
            continue
        key, value = kv.group(1), kv.group(2).strip()
        if value.startswith("[") and value.endswith("]"):
            value = value[1:-1]
        data[key] = value.strip().strip('"').strip("'")

    return data


def tags_of(data: dict) -> list[str]:
    raw = data.get("tags", "")
    return [t.strip().strip('"').strip("'") for t in raw.split(",") if t.strip()]


def build_svg(title: str, desc: str, tags: list[str], kicker: str) -> str:
    title_lines = wrap(title, max_units=15, max_lines=2)
    desc_lines = wrap(desc, max_units=38, max_lines=2)

    title_y = 268 if len(title_lines) == 1 else 232
    title_parts = []
    for i, line in enumerate(title_lines):
        y = title_y + i * 84
        title_parts.append(
            f'<text x="{PAD}" y="{y}" font-family="{SERIF}" font-size="68" '
            f'font-weight="700" fill="{C["text"]}">{esc(line)}</text>'
        )

    desc_parts = []
    for i, line in enumerate(desc_lines):
        y = 448 + i * 44
        desc_parts.append(
            f'<text x="{PAD}" y="{y}" font-family="{SANS}" font-size="28" '
            f'fill="{C["subtext"]}">{esc(line)}</text>'
        )

    dots = "".join(
        f'<circle cx="{PAD + i * 30}" cy="556" r="7" fill="{C[PALETTE[i]]}"/>'
        for i in range(len(PALETTE))
    )

    tag_text = " · ".join(f"#{t}" for t in tags[:3])
    tag_svg = ""
    if tag_text:
        tag_svg = (
            f'<text x="{W - PAD}" y="556" text-anchor="end" font-family="{MONO}" '
            f'font-size="22" fill="{C["mauve"]}">{esc(tag_text)}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <rect width="{W}" height="{H}" fill="{C["base"]}"/>
  <rect x="0" y="0" width="{W}" height="8" fill="{C["mauve"]}"/>
  <rect x="0" y="8" width="{W * 0.34:.0f}" height="8" fill="{C["lavender"]}"/>
  <text x="{PAD}" y="132" font-family="{MONO}" font-size="26" letter-spacing="6"
        fill="{C["overlay"]}">{esc(kicker)}</text>
  {"".join(title_parts)}
  {"".join(desc_parts)}
  <rect x="{PAD}" y="500" width="1040" height="1" fill="{C["surface"]}"/>
  {dots}
  {tag_svg}
</svg>
"""


def render(svg: str, target: Path) -> bool:
    """SVG 写临时文件，再让 rsvg-convert 转 PNG。"""
    if not shutil.which("rsvg-convert"):
        print("找不到 rsvg-convert，先装 librsvg 喵~", file=sys.stderr)
        return False

    tmp = target.with_suffix(".svg")
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_text(svg, encoding="utf-8")

    try:
        subprocess.run(
            ["rsvg-convert", "-w", str(W), "-h", str(H), "-o", str(target), str(tmp)],
            check=True,
            capture_output=True,
        )
    except subprocess.CalledProcessError as exc:
        print(f"转换失败：{target} — {exc.stderr.decode()[:200]}", file=sys.stderr)
        return False
    finally:
        tmp.unlink(missing_ok=True)

    return True


def needs_update(source: Path, target: Path, force: bool) -> bool:
    if force or not target.exists():
        return True
    return source.stat().st_mtime > target.stat().st_mtime


def main() -> int:
    force = "--force" in sys.argv
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    done = 0

    for source in sorted(CONTENT.rglob("*.md")):
        if source.name == "_index.md":
            continue

        target = OUT_DIR / f"{source.stem}.png"
        if not needs_update(source, target, force):
            continue

        data = parse_front_matter(source)
        title = data.get("title", source.stem)
        desc = data.get("description") or data.get("summary") or SITE_DESC
        date = data.get("date", "")[:10]
        kicker = f"{SITE_NAME} · {date}" if date else SITE_NAME

        svg = build_svg(title, desc, tags_of(data), kicker)
        if render(svg, target):
            done += 1
            print(f"✓ {target.relative_to(ROOT)}")

    site_target = OUT_DIR / "site.png"
    if force or not site_target.exists():
        svg = build_svg(SITE_DESC, "Rust · TUI · Linux", [], SITE_NAME)
        if render(svg, site_target):
            done += 1
            print(f"✓ {site_target.relative_to(ROOT)}")

    print(f"共生成 {done} 张，喵~")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
