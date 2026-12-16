#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""跨平台自检（Windows/macOS/Linux）：python scripts/verify.py"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
FAIL = 0


def say(msg):
    print(msg)


def ok(msg):
    print("  [ok]   %s" % msg)


def bad(msg):
    global FAIL
    FAIL = 1
    print("  [FAIL] %s" % msg)


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPTS / "xuan.py"), *args],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def main():
    say("== 1. Python 依赖")
    for mod in ("lunar_python", "markdown"):
        try:
            __import__(mod)
            ok(mod)
        except Exception:
            bad("%s 未安装 → pip install lunar_python markdown" % mod)

    say("== 2. Node 与 iztro（可选）")
    import shutil
    if shutil.which("node"):
        ok("node")
        if (SCRIPTS / "node_modules" / "iztro").exists():
            ok("iztro")
        else:
            say("  [skip] 未安装 iztro（紫微功能不可用）→ cd scripts && npm install iztro")
    else:
        say("  [skip] 未安装 node（紫微功能不可用）")

    checks = [
        ("八字", ["bazi", "--date", "1990-05-20", "--time", "10:30", "--gender", "男", "--lon", "116.4"], "真太阳时"),
        ("玄空", ["xuankong", "--period", "8", "--sitting", "子"], "双星会向"),
        ("八宅", ["minggua", "--year", "1990", "--gender", "男"], "坎"),
        ("六爻", ["gua", "--lines", "7,8,7,7,7,7"], "卦"),
        ("梅花", ["meihua", "--date", "2026-11-26", "--time", "21:32"], "火山旅"),
        ("黄历", ["huangli", "--date", "2028-04-11"], "宜"),
        ("大六壬", ["daliuren", "--date", "2026-11-27", "--time", "10:30"], "三传"),
        ("奇门", ["qimen", "--date", "2026-11-27", "--time", "10:30"], "值符"),
        ("小六壬", ["xiaoliuren", "--date", "2026-11-23", "--time", "10:30"], "落宫"),
    ]
    for i, (name, args, marker) in enumerate(checks, 3):
        r = run(*args)
        if r.returncode == 0 and marker in r.stdout:
            ok("%s 可运行" % name)
        else:
            bad("%s 执行失败" % name)

    say("== 13. 知识库文件")
    need = ["references/sources.md", "references/crosscheck.md", "references/errata.md",
            "references/shushu/index.md", "references/shushu/main/daliuren.md",
            "references/shushu/main/qimen.md", "references/shushu/main/taiyi.md",
            "references/shushu/main/xiaoliuren.md", "references/shushu/main/liuyao.md",
            "references/shushu/main/meihua.md"]
    missing = [p for p in need if not (ROOT / p).is_file()]
    if missing:
        bad("缺失：%s" % ", ".join(missing))
    else:
        ok("知识库文件齐全")

    say("")
    if FAIL:
        say("SOME CHECKS FAILED")
        sys.exit(1)
    say("ALL OK")


if __name__ == "__main__":
    main()
