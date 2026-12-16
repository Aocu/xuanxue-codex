#!/usr/bin/env python3
"""打包技能为可分发 zip。

用法:
    python3 scripts/pack.py                 # 输出到 ./mingli-out/mingli-xuanxue-skill.zip
    python3 scripts/pack.py --out /tmp/x.zip

打包内容: SKILL.md / INSTALL.md / references / scripts（排除 node_modules）/ preview（已生成的 HTML 样例）
"""
import argparse
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHARED = os.environ.get("MINGLI_OUT", os.path.join(os.getcwd(), "mingli-out"))
NAME = "mingli-xuanxue"

PREVIEW = [
    ("index.html", "index.html"),
    ("classics.html", "classics.html"),
    ("case-19900520.html", "case-19900520.html"),
    ("open-shop-calc.html", "open-shop-calc.html"),
]

SCRIPT_EXT = (".py", ".mjs", ".js", ".sh", ".json", ".md", ".txt")


def collect():
    items = []
    for fn in ("SKILL.md", "INSTALL.md", "README.md", "AGENTS.md", "LICENSE", "Makefile", "install.py"):
        p = os.path.join(ROOT, fn)
        if os.path.exists(p):
            items.append((p, f"{NAME}/{fn}"))
    for d in ("docs", "bin", ".cursor"):
        base = os.path.join(ROOT, d)
        for r, _dirs, files in os.walk(base):
            for fn in sorted(files):
                p = os.path.join(r, fn)
                rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
                items.append((p, f"{NAME}/{rel}"))
    refdir = os.path.join(ROOT, "references")
    for base, _dirs, files in os.walk(refdir):
        for fn in sorted(files):
            if fn.endswith(".md"):
                p = os.path.join(base, fn)
                rel = os.path.relpath(p, refdir).replace(os.sep, "/")
                items.append((p, f"{NAME}/references/{rel}"))
    sdir = os.path.join(ROOT, "scripts")
    for fn in sorted(os.listdir(sdir)):
        p = os.path.join(sdir, fn)
        if os.path.isfile(p) and fn.endswith(SCRIPT_EXT):
            items.append((p, f"{NAME}/scripts/{fn}"))
    for src, dst in PREVIEW:
        p = os.path.join(ROOT, "preview", src)
        if os.path.exists(p):
            items.append((p, f"{NAME}/preview/{dst}"))
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(SHARED, f"{NAME}-skill.zip"))
    a = ap.parse_args()
    items = collect()
    if not items:
        raise SystemExit("没有可打包的文件，检查路径")
    with zipfile.ZipFile(a.out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for src, dst in items:
            z.write(src, dst)
    size = os.path.getsize(a.out)
    print(f"packed {len(items)} files -> {a.out} ({size/1024:.0f} KB)")
    for _, dst in items:
        print("  ", dst)


if __name__ == "__main__":
    main()
