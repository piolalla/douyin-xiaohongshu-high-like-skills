#!/usr/bin/env python3
import argparse
import html
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ModuleNotFoundError:
    fallbacks = [
        Path.home() / "anaconda3/bin/python3",
        Path.home() / "miniconda3/bin/python3",
    ]
    for interpreter in fallbacks:
        if interpreter.exists() and Path(sys.executable).resolve() != interpreter.resolve():
            os.execv(str(interpreter), [str(interpreter), __file__, *sys.argv[1:]])
    raise SystemExit(
        "Pillow is required to render JPG output. Install Pillow or run this script "
        "with a Python environment that provides PIL."
    )


def font(size, bold=False):
    candidates = [
        ("/System/Library/Fonts/PingFang.ttc", 1 if bold else 0),
        (
            "/System/Library/Fonts/STHeiti Medium.ttc"
            if bold
            else "/System/Library/Fonts/STHeiti Light.ttc",
            0,
        ),
        ("/System/Library/Fonts/Helvetica.ttc", 0),
    ]
    for path, index in candidates:
        try:
            return ImageFont.truetype(path, size=size, index=index)
        except OSError:
            continue
    return ImageFont.load_default()


def wrap(draw, text, face, max_width):
    lines, current = [], ""
    for char in str(text):
        trial = current + char
        if current and draw.textbbox((0, 0), trial, font=face)[2] > max_width:
            lines.append(current)
            current = char
        else:
            current = trial
    if current or not lines:
        lines.append(current)
    return lines


def slugify(value):
    value = re.sub(r"\s+", "-", value.strip().lower())
    value = re.sub(r"[^a-z0-9\u4e00-\u9fff-]+", "", value)
    return value.strip("-") or "posts"


def threshold_display(value):
    if value >= 10000 and value % 10000 == 0:
        return f"{value // 10000}万"
    return f"{value:,}"


def short_datetime(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed.strftime("%m-%d %H:%M")


def normalize(data):
    posts = sorted(
        data["posts"],
        key=lambda p: (
            int(p["likes_detail_value"]),
            datetime.fromisoformat(p["published_bjt"].replace("Z", "+00:00")),
        ),
        reverse=True,
    )
    normalized = dict(data)
    normalized["posts"] = []
    for rank, post in enumerate(posts, 1):
        item = dict(post)
        item["rank"] = rank
        item.setdefault("published_display", short_datetime(item["published_bjt"]))
        normalized["posts"].append(item)
    return normalized


def make_html(data, path, title, meta):
    rows = []
    for post in data["posts"]:
        kind_class = "single" if post["content_type"] == "单人" else "multi"
        rows.append(
            "<tr>"
            f"<td class='rank'>{post['rank']}</td>"
            f"<td>{html.escape(post['published_display'])}</td>"
            f"<td class='likes'>{html.escape(post['likes_detail_display'])}</td>"
            f"<td>{html.escape(post['author'])}</td>"
            f"<td>{html.escape(post['title'])}</td>"
            f"<td><span class='type {kind_class}'><span class='dot'></span>"
            f"{html.escape(post['content_type'])}</span></td>"
            "</tr>"
        )
    document = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<style>
:root{{--navy:#17233c;--text:#172033;--muted:#5e6b7e;--line:#dde4ee;--stripe:#f6f8fb;--coral:#d9574f;--teal:#177c76;--indigo:#6557c5}}
*{{box-sizing:border-box}} body{{margin:0;background:#fff;color:var(--text);font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}}
.topline{{height:10px;background:var(--coral)}} main{{max-width:1540px;margin:0 auto;padding:44px 54px 64px}}
h1{{margin:0 0 10px;color:var(--navy);font-size:40px;letter-spacing:-.02em}} .meta{{margin:0 0 28px;color:var(--muted);font-size:18px}}
.table-wrap{{overflow:visible}} table{{width:100%;border-collapse:separate;border-spacing:0;table-layout:fixed;font-size:16px}}
thead th{{padding:16px 14px;background:var(--navy);color:#fff;text-align:left}} thead th:first-child{{border-radius:12px 0 0 12px}} thead th:last-child{{border-radius:0 12px 12px 0}}
tbody tr:nth-child(even){{background:var(--stripe)}} td{{padding:15px 14px;border-bottom:1px solid var(--line);vertical-align:top;overflow-wrap:anywhere}}
th:nth-child(1),td:nth-child(1){{width:6%;text-align:center}} th:nth-child(2),td:nth-child(2){{width:16%}} th:nth-child(3),td:nth-child(3){{width:12%}} th:nth-child(4),td:nth-child(4){{width:19%}} th:nth-child(5),td:nth-child(5){{width:37%}} th:nth-child(6),td:nth-child(6){{width:10%}}
.rank,.likes{{font-variant-numeric:tabular-nums;font-weight:700}} .likes{{color:var(--coral)}} .type{{display:inline-flex;align-items:center;gap:.4em;white-space:nowrap}} .dot{{width:.55em;height:.55em;border-radius:50%}} .single{{color:var(--teal)}} .multi{{color:var(--indigo)}} .single .dot{{background:var(--teal)}} .multi .dot{{background:var(--indigo)}}
@media(max-width:760px){{main{{padding:28px 18px}}h1{{font-size:28px}}table{{font-size:12px}}td,thead th{{padding:10px 6px}}}}
</style>
</head>
<body><div class="topline"></div><main>
<h1>{html.escape(title)}</h1><p class="meta">{html.escape(meta)}</p>
<div class="table-wrap"><table aria-label="{html.escape(title)}">
<thead><tr><th>序号</th><th>发布时间（北京）</th><th>点赞</th><th>作者</th><th>作品</th><th>内容</th></tr></thead>
<tbody>{''.join(rows)}</tbody>
</table></div></main></body></html>"""
    path.write_text(document, encoding="utf-8")


def make_jpg(data, path, title, meta):
    width, margin = 1600, 72
    cols = [78, 235, 158, 295, 565, 125]
    xs = [margin]
    for col in cols[:-1]:
        xs.append(xs[-1] + col)
    title_f, meta_f = font(54, True), font(27)
    head_f, body_f, body_b = font(23, True), font(24), font(24, True)
    probe = Image.new("RGB", (width, 100), "white")
    probe_draw = ImageDraw.Draw(probe)
    layouts = []
    for post in data["posts"]:
        row = [
            post["rank"],
            post["published_display"],
            post["likes_detail_display"],
            post["author"],
            post["title"],
            post["content_type"],
        ]
        lines = [wrap(probe_draw, value, body_f, cols[i] - 28) for i, value in enumerate(row)]
        layouts.append((row, lines, max(70, 24 + max(map(len, lines)) * 34)))

    top, title_h, meta_h, header_h, bottom = 56, 78, 62, 62, 54
    height = top + title_h + meta_h + header_h + sum(x[2] for x in layouts) + bottom
    image = Image.new("RGB", (width, height), "#ffffff")
    draw = ImageDraw.Draw(image)
    navy, text, muted = "#17233c", "#172033", "#5e6b7e"
    line, stripe = "#dde4ee", "#f6f8fb"
    coral, teal, indigo = "#d9574f", "#177c76", "#6557c5"

    draw.rectangle((0, 0, width, 11), fill=coral)
    draw.text((margin, top), title, font=title_f, fill=navy)
    y = top + title_h
    draw.text((margin, y), meta, font=meta_f, fill=muted)
    y += meta_h
    draw.rounded_rectangle((margin, y, width - margin, y + header_h), radius=12, fill=navy)
    for index, label in enumerate(["序号", "发布时间（北京）", "点赞", "作者", "作品", "内容"]):
        draw.text((xs[index] + 14, y + 16), label, font=head_f, fill="#ffffff")
    y += header_h

    for row_index, (row, lines, row_h) in enumerate(layouts):
        if row_index % 2:
            draw.rectangle((margin, y, width - margin, y + row_h), fill=stripe)
        draw.line((margin, y + row_h - 1, width - margin, y + row_h - 1), fill=line)
        for col_index, cell_lines in enumerate(lines):
            face = body_b if col_index in (0, 2) else body_f
            fill = coral if col_index == 2 else text
            if col_index == 5:
                fill = teal if row[5] == "单人" else indigo
            ty = y + (row_h - len(cell_lines) * 34) / 2
            tx = xs[col_index] + 14
            if col_index == 5:
                draw.ellipse((tx, ty + 11, tx + 12, ty + 23), fill=fill)
                tx += 22
            for line_text in cell_lines:
                draw.text((tx, ty), line_text, font=face, fill=fill)
                ty += 34
        y += row_h
    image.save(path, "JPEG", quality=95, subsampling=0, optimize=True)


def make_markdown(data, path, title, meta):
    lines = [f"# {title}", "", meta, ""]
    for post in data["posts"]:
        lines.append(
            f"{post['rank']}. [{post['title']}]({post['url']}) — "
            f"{post['author']}｜{post['likes_detail_display']}｜"
            f"{post['published_display']}｜{post['content_type']}"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Render verified post data to HTML, JPG, Markdown, and normalized JSON.")
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--basename")
    parser.add_argument("--title")
    parser.add_argument(
        "--allow-draft",
        action="store_true",
        help="render an explicitly labeled incomplete_draft artifact",
    )
    args = parser.parse_args()

    data = json.loads(args.dataset.read_text(encoding="utf-8"))
    is_douyin_rerun = (
        data.get("platform") == "douyin"
        and data.get("run_mode") == "independent_rerun"
    )
    is_draft = data.get("coverage_status") == "incomplete_draft"
    if is_douyin_rerun and data.get("coverage_status") != "complete":
        if not (is_draft and args.allow_draft):
            raise SystemExit(
                "Refusing to render a normal final table: Douyin independent reruns "
                "must have coverage_status=complete. Use --allow-draft only for an "
                "explicitly labeled incomplete_draft."
            )
    normalized = normalize(data)
    platform_label = "抖音" if normalized["platform"] == "douyin" else "小红书"
    title = args.title or f"{platform_label}「{normalized['celebrity']}」高赞作品汇总"
    if is_draft:
        title = f"未完成草稿｜{title}"
    meta = (
        ("覆盖未完成｜" if is_draft else "")
        +
        f"点赞 ≥ {threshold_display(int(normalized['threshold']))}｜"
        f"共{len(normalized['posts'])}条｜统计截止：北京时间 "
        f"{normalized['verified_at_bjt'].replace('T', ' ')[:16]}"
    )
    basename = args.basename or f"{normalized['platform']}-{slugify(normalized['celebrity'])}-high-like"
    args.output_dir.mkdir(parents=True, exist_ok=True)
    html_path = args.output_dir / f"{basename}-table.html"
    jpg_path = args.output_dir / f"{basename}-table.jpg"
    md_path = args.output_dir / f"{basename}-links.md"
    json_path = args.output_dir / f"{basename}-normalized.json"

    make_html(normalized, html_path, title, meta)
    make_jpg(normalized, jpg_path, title, meta)
    make_markdown(normalized, md_path, title, meta)
    json_path.write_text(json.dumps(normalized, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "html": str(html_path),
        "jpg": str(jpg_path),
        "markdown": str(md_path),
        "json": str(json_path),
        "count": len(normalized["posts"]),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
