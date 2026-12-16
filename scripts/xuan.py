#!/usr/bin/env python3
"""玄学工具箱总入口：统一调度 bazi / ziwei / fengshui / gua / huangli 各子脚本。

用法：
  python3 xuan.py yun                                   # 当前三元九运
  python3 xuan.py bazi --date 1990-05-20 --time 10:30 --gender 男 [--lon 116.4] [--json out.json]
  python3 xuan.py daliuren --date 2026-11-27 --time 10:30   # 大六壬
  python3 xuan.py qimen --date 2026-11-27 --time 10:30      # 时家奇门（拆补·转盘）
  python3 xuan.py xiaoliuren --date 2026-11-23 --time 10:30 # 小六壬
  python3 xuan.py ziwei --date 1990-05-20 --time 10:30 --gender 男
  python3 xuan.py xuankong --period 8 --sitting 子 [--facing 午]
  python3 xuan.py minggua --year 1990 --gender 男
  python3 xuan.py gua --lines 7,8,9,6,7,8 [--date] [--time]
  python3 xuan.py meihua --date 2026-11-23 --time 14:20 [--num1 3 --num2 5]
  python3 xuan.py huangli --date 2026-11-23
  python3 xuan.py bazhai --sitting 子 --year 1990 --gender 男  # 宅卦八方
  python3 xuan.py shan --degree 187.5                        # 度数→二十四山
  python3 xuan.py find --start 2026-12-01 --end 2026-12-31 --yi 嫁娶 --avoid 安葬
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = {
    "bazi": ("bazi.py", None),
    "daliuren": ("daliuren.py", None),
    "qimen": ("qimen.py", None),
    "xiaoliuren": ("xiaoliuren.py", None),
    "ziwei": ("ziwei.mjs", "node"),
    "xuankong": ("fengshui.py", None),
    "minggua": ("fengshui.py", None),
    "yun": ("fengshui.py", None),
    "bazhai": ("fengshui.py", None),
    "shan": ("fengshui.py", None),
    "gua": ("gua.py", None),
    "meihua": ("gua.py", None),
    "huangli": ("huangli.py", None),
    "find": ("huangli.py", None),
}
ALIAS = {"xuankong": ["xuankong"], "minggua": ["minggua"], "yun": ["yun"],
         "bazhai": ["bazhai"], "shan": ["shan"],
         "gua": ["lines"], "meihua": ["meihua"], "huangli": [], "find": ["find"]}


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    cmd = sys.argv[1]
    if cmd not in ROUTES:
        print("未知子命令：%s\n" % cmd + __doc__)
        return 2
    script, runner = ROUTES[cmd]
    args = ALIAS.get(cmd, []) + sys.argv[2:]
    if cmd == "huangli" and (len(args) == 0 or args[0] not in ("day", "find")):
        args = ["day"] + args
    full = os.path.join(HERE, script)
    argv = ([runner] if runner else [sys.executable]) + [full] + args
    return subprocess.call(argv)


if __name__ == "__main__":
    sys.exit(main())
