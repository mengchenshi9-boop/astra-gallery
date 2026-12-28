"""Regenerate the single-page gallery, CSV exports and category handbooks."""

import argparse
import csv
import html
import io
import json
import re
from collections import defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = {
    "动画与视觉": "animation", "影视与剪辑": "film", "游戏与模拟": "games",
    "产品与交互": "product", "生活与空间": "living", "办公与研究": "office",
    "商业与数据": "business", "建筑与设计": "architecture", "开发与工具": "development",
    "教育与科普": "education", "运动与分析": "sports", "历史与人文": "history",
    "城市与旅行": "cities", "自然与物理": "science", "角色与建模": "modeling",
}
EXPLICIT = {"明写 Astra", "官网演示"}
DIRECT = {"指令原文短摘", "片中指令短摘"}
COLUMNS = {
    "id": "案例编号", "cat": "领域", "title": "标题", "by": "作者或发布账号",
    "platform": "平台", "date": "发布日期或标注日（北京时间）", "evidence": "模型依据",
    "url": "作品原帖", "cue": "建议观看区间", "effect": "画面效果", "tier": "公开信息类型",
    "given": "公开信息或原句", "quote_label": "原文类型", "quote": "短摘",
    "source": "指令或说明出处", "source_hint": "查找位置", "prompt": "中文练习（编辑另写，未逐条运行）",
    "limit": "注意事项", "profile": "账号主页或官方说明", "extras": "相关链接",
    "supplements": "附片出处", "case_url": "在线案例页", "tip": "精选看点",
    "priority": "精选顺序", "pickOrder": "推荐顺序", "length": "参考时长（秒）",
    "start": "建议开始秒", "end": "建议结束秒", "cover": "参考定格秒",
    "res": "编码宽高", "display_res": "显示宽高", "frames": "参考帧数",
    "bytes": "参考字节数", "sha": "参考视频 SHA-256",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_url(url):
    parts = urlsplit(url)
    require(parts.scheme == "https" and parts.hostname and not parts.username
            and not re.search(r'[\s<>\\()"]', url), f"Invalid public URL: {url}")


def validate(cases):
    require(cases, "Empty directory")
    for key in ("id", "key", "url", "case_url", "sha", "prompt"):
        require(len({x[key] for x in cases}) == len(cases), f"Duplicate {key}")
    for field, flag in [("priority", "star"), ("pickOrder", "boom8")]:
        ranks = sorted(x[field] for x in cases if x[flag])
        require(ranks == list(range(1, len(ranks) + 1)), field)
    clip_ids = set()
    for x in cases:
        i = x["id"]
        require(re.fullmatch(r"\d{2,3}", i) and i == f"{int(i):02d}", i)
        require(x["cat"] in CATEGORIES and x["by"] and x["prompt"] and x["effect"], i)
        require(x["evidence"] in EXPLICIT | {"原文简写 6.3A", "原文只写 GPT-6.3"}, i)
        require(x["level"] in {"Q", "P", "D", "N", "F", "V"}, i)
        require(bool(x["quote"]) == bool(x["quote_label"]) == (x["level"] in ("Q", "P")), i)
        require(x["case_url"].endswith("#case-" + i), i)
        require(not {"pic", "gif", "video", "local"}.intersection(x), i)
        require(x["star"] == bool(x["priority"]) and x["boom8"] == bool(x["pickOrder"]), i)
        require(not x["star"] or x["evidence"] in EXPLICIT, i)
        require(0 <= x["start"] < x["end"] <= x["length"] + .01, i)
        require(0 <= x["cover"] <= x["length"], i)
        require(x["hasTry"] == (x["tryIndex"] >= 0)
                and -1 <= x["tryIndex"] < len(x["extras"]), i)
        date.fromisoformat(x["date"])
        for url in (x["profile"], x["url"], x["source"], x["case_url"]):
            check_url(url)
        for label, url in x["extras"]:
            require(label, i)
            check_url(url)
        for clip in x["supplements"]:
            require(clip["id"].startswith(i + "-") and clip["id"] not in clip_ids, i)
            clip_ids.add(clip["id"])
            check_url(clip["url"])
        for item in [x, *x["supplements"]]:
            require(re.fullmatch(r"[0-9a-f]{64}", item["sha"]), i)
            require(item["length"] > 0 and item["frames"] > 0 and item["bytes"] > 0, i)


def page(cases):
    strict = sum(x["evidence"] in EXPLICIT for x in cases)
    stats = {
        "TOTAL": len(cases), "CATS": len({x["cat"] for x in cases}),
        "STRICT": strict, "OTHER": len(cases) - strict,
        "TRY": sum(x["hasTry"] for x in cases), "QUOTES": sum(bool(x["quote"]) for x in cases),
        "DIRECT": sum(x["quote_label"] in DIRECT for x in cases),
        "RELATED": sum(bool(x["supplements"]) for x in cases),
    }
    text = (ROOT / "src/index.template.html").read_text(encoding="utf-8")
    players = (ROOT / "src/players.js").read_text(encoding="utf-8")
    text = text.replace("@@PLAYERS@@", players)
    for name, number in stats.items():
        text = text.replace("@@" + name + "@@", str(number))
    require(re.findall(r"@@[A-Z]+@@", text) == ["@@CASES@@"], "Template markers")
    raw = json.dumps(cases, separators=(",", ":"), ensure_ascii=False).replace("<", r"\u003c")
    return text.replace("@@CASES@@", raw)


def csv_bytes(rows):
    # Keep cells as text if a future contribution begins with a spreadsheet operator.
    def cell(v):
        return "'" + v if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")) else v

    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    for row in rows:
        writer.writerow([cell(v) for v in row])
    return stream.getvalue().encode("utf-8-sig")


def table(cases):
    yield COLUMNS.values()
    for x in cases:
        row = dict(x)
        row["id"] = "案例" + x["id"]
        row["extras"] = " | ".join(f"{t} {u}" for t, u in x["extras"])
        row["supplements"] = " | ".join(f"{c['title']} {c['url']}" for c in x["supplements"])
        for k in ("priority", "pickOrder"):
            row[k] = row[k] or ""
        yield [row[key] for key in COLUMNS]


def clips(cases):
    yield ["案例编号", "附片编号", "附片", "来源或发布者", "发布页", "参考时长（秒）",
           "编码宽高", "帧数", "参考字节数", "参考视频 SHA-256"]
    for x in cases:
        for c in x["supplements"]:
            yield ["案例" + x["id"], "附片" + c["id"], c["title"], c["by"], c["url"],
                   c["length"], c["res"], c["frames"], c["bytes"], c["sha"]]


def md(value):
    return re.sub(r"([\\\[\]*_~" + chr(96) + r"])", r"\\\1", html.escape(value, quote=False))


def link(title, url):
    return f"[{md(title)}]({url})"


def chapter(name, cases):
    lines = [f"# {name} · {len(cases)} 例", "", "[全部领域](README.md) · [文章](../articles/README.md) · [数据说明](../data/README.md)",
             "", "点击标题看案例详情，点击作者看原帖。中文练习由编辑另写，未逐条运行。视频及原文短摘的权利归各自权利人。", ""]
    for x in cases:
        title = link(x["title"], x["case_url"])
        author = link(x["by"], x["url"])
        lines += [f"## {x['id']}　{title}", "",
                  f"{author} · {x['platform']} · {x['date']} · **{x['evidence']}** · 建议看 {x['cue']}",
                  "", md(x["effect"]), ""]
        if x["tip"]:
            lines += [f"**看点**　{md(x['tip'])}", ""]
        source = link("出处 · " + x["source_hint"], x["source"])
        lines += [f"**{x['tier']}**　{md(x['given'])}　{source}", ""]
        if x["quote"] and x["quote"] != x["given"]:
            lines += [f"> {x['quote_label']}　{md(x['quote'])}", ""]
        lines += [f"**中文练习**　{md(x['prompt'])}", "", f"**提醒**　{md(x['limit'])}", ""]
        other = [link(t, u) for t, u in x["extras"]]
        other += [link("附片 · " + c["title"] + " / " + c["by"], c["url"]) for c in x["supplements"]]
        if other:
            lines += [" · ".join(other), ""]
    lines.append("[返回领域目录](README.md)")
    return "\n".join(lines) + "\n"


def excerpts(cases):
    quoted = [x for x in cases if x["quote"]]
    direct = [x for x in quoted if x["quote_label"] in DIRECT]
    lines = ["# 公开原文摘录与出处", "",
             "[领域目录](README.md) · [数据说明](../data/README.md) · [许可范围](../NOTICE.md)", "",
             "短摘只保留一部分上下文。点击作者回原帖，点击「查找位置」查看出处。点击案例标题可看编辑另写的中文练习。", ""]
    for name, items in [("指令原文和片中指令", direct),
                        ("作者描述、参考写法及其他材料", [x for x in quoted if x["quote_label"] not in DIRECT])]:
        lines += [f"## {name} · {len(items)} 例", ""]
        for x in items:
            lines += [f"### {x['id']}　" + link(x["title"], x["case_url"]), "",
                      " · ".join([link(x["by"], x["url"]), x["quote_label"],
                                  link("查找位置 · " + x["source_hint"], x["source"])]),
                      "", "> " + md(x["quote"]), ""]
    return "\n".join(lines)


def outputs(cases):
    yield "index.html", page(cases).encode()
    yield "data/cases.csv", csv_bytes(table(cases))
    yield "data/supplements.csv", csv_bytes(clips(cases))
    yield "catalog/excerpts.md", excerpts(cases).encode()
    groups = defaultdict(list)
    for x in cases:
        groups[x["cat"]].append(x)
    lines = ["# 按领域读案例", "", "[回到首页](../README.md) · [按专题阅读](../articles/README.md) · [查原文短摘](excerpts.md) · [查看数据说明](../data/README.md)",
             "", "每条都附作者或发布者、原帖、效果、公开信息、中文练习和使用提醒。", "",
             "| 领域 | 案例 | 明确标注 Astra 或官网 | 附指令片段 | 附体验或源码 |", "| --- | ---: | ---: | ---: | ---: |"]
    for name, slug in CATEGORIES.items():
        group = groups[name]
        if not group:
            continue
        explicit = sum(x["evidence"] in EXPLICIT for x in group)
        direct = sum(x["quote_label"] in DIRECT for x in group)
        demos = sum(x["hasTry"] for x in group)
        lines.append(f"| [{name}]({slug}.md) | {len(group)} | {explicit} | {direct} | {demos} |")
        yield f"catalog/{slug}.md", chapter(name, group).encode()
    yield "catalog/README.md", ("\n".join(lines) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check generated files without writing")
    args = parser.parse_args()
    cases = json.loads((ROOT / "data/cases.json").read_text(encoding="utf-8"))
    validate(cases)
    stale = []
    for name, content in outputs(cases):
        path = ROOT / name
        if args.check:
            if not path.is_file() or path.read_bytes() != content:
                stale.append(name)
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(content)
    if stale:
        raise SystemExit("Run python scripts/build.py to update: " + ", ".join(stale))
    print(f"OK: {len(cases)} cases, {len(set(x['cat'] for x in cases))} categories, "
          f"{sum(len(x['supplements']) for x in cases)} companion clips")


if __name__ == "__main__":
    main()
