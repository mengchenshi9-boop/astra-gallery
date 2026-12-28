"""Build the offline edition from the public gallery and user-supplied files."""

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote


TOOLS = Path(__file__).resolve().parent
REPO = TOOLS.parent
OUTPUT = "local-viewer.html"
MARK = "<!-- astra-gallery:local-viewer -->"
FOLDERS = {
    "video": ("03_本地视频", {".mp4"}),
    "pic": ("04_效果截图", {".jpg", ".jpeg", ".png", ".webp"}),
    "gif": ("05_动图预览", {".gif"}),
}


def match_files(root, ids):
    """Match numeric prefixes only. Skip ambiguous filenames and external links."""
    media = {number: {} for number in ids}
    for kind, (name, extensions) in FOLDERS.items():
        folder = root / name
        if not folder.is_dir() or folder.resolve() != folder:
            continue
        found = {}
        for path in folder.iterdir():
            match = re.fullmatch(r"([0-9]{1,3})(?:_.*)?", path.stem)
            if not match or path.suffix.lower() not in extensions:
                continue
            number = int(match[1])
            if number in media and path.is_file() and path.resolve() == path:
                found.setdefault(number, []).append(path)
        for number, matches in found.items():
            if len(matches) > 1:
                print(f"跳过重复编号 {name} #{number}", file=sys.stderr)
                continue
            relative = matches[0].relative_to(root).as_posix()
            media[number][kind] = quote(relative, safe="/")
    return media


def build(root):
    cases = json.loads((REPO / "data/cases.json").read_text(encoding="utf-8-sig"))
    media = match_files(root, (int(case["id"]) for case in cases))
    for case in cases:
        case["local"] = media[int(case["id"])]
    for kind, (folder, _) in FOLDERS.items():
        print(f"{folder}  {sum(kind in item for item in media.values())} / {len(cases)}")

    page = (REPO / "index.html").read_text(encoding="utf-8")
    player = (TOOLS / "player.html").read_text(encoding="utf-8")
    payload = json.dumps(cases, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    slot = r'(<script id="cases" type="application/json">).*?(</script>)'
    page, count = re.subn(slot, lambda m: m[1] + payload + m[2], page, flags=re.S)
    if count != 1 or page.count("</body>") != 1:
        raise ValueError("index.html 与离线模板不兼容，请使用同一版本。")
    page = page.replace("</body>", player + "\n</body>")
    return page.replace("<html", MARK + "\n<html", 1)


def main():
    cli = argparse.ArgumentParser(description="用自备素材生成离线选片台。")
    cli.add_argument("folder", type=Path, help="存放三个素材子目录的根目录")
    cli.add_argument("--check", action="store_true", help="仅统计匹配结果，不写文件")
    cli.add_argument("--update", action="store_true", help="更新本工具先前生成的页面")
    args = cli.parse_args()
    root = args.folder.expanduser().resolve()
    if not root.is_dir():
        cli.error("请选择已有的素材根目录。")
    target = root / OUTPUT
    try:
        html = build(root)
        if args.check:
            return
        if args.update and target.exists():
            if target.is_symlink() or not target.is_file():
                cli.error("目标不是普通文件。")
            with target.open("r", encoding="utf-8") as existing:
                if MARK not in existing.read(256):
                    cli.error("目标不是本工具生成的文件，已停止。")
            # Replace only this tool's output, never write through a hard link.
            temp = root / (OUTPUT + ".tmp")
            with temp.open("x", encoding="utf-8") as stream:
                stream.write(html)
            temp.replace(target)
        else:
            with target.open("x", encoding="utf-8") as stream:
                stream.write(html)
    except FileExistsError as exc:
        cli.error(f"{Path(exc.filename).name} 已存在。更新本工具生成的页面可加 --update。")
    except (OSError, ValueError) as exc:
        cli.error(str(exc))
    print(f"已生成 {OUTPUT}")


if __name__ == "__main__":
    main()
