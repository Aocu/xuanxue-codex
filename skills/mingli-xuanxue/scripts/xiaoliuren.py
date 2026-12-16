#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""小六壬掌诀：按农历月、日、时顺数六宫。

用法:
  python3 xiaoliuren.py --date 2026-11-23 --time 10:30
  python3 xiaoliuren.py --month 10 --day 15 --hour 6      # 农历月日、时支序（子=1）
  python3 xiaoliuren.py --date 2026-11-23 --time 10:30 --json out.json

口径：大安起正月顺数至月；从该宫起初一顺数至日；再从该宫起子时顺数至时。
六宫为民俗速占，只输出落宫与传统标签，不作预测依据。
"""
import argparse
import json

PALACES = ["大安", "留连", "速喜", "赤口", "小吉", "空亡"]
NOTES = {
    "大安": "传统标签：安定、平稳",
    "留连": "传统标签：拖延、纠缠",
    "速喜": "传统标签：喜讯、快速",
    "赤口": "传统标签：口舌、争执",
    "小吉": "传统标签：和合、小吉",
    "空亡": "传统标签：落空、无果",
}


def hour_order(hh):
    """小时 → 时支序（子=1，丑=2 … 亥=12）。23:00 起为子时。"""
    return ((hh + 1) // 2 % 12) + 1


def cast(month, day, hour):
    """返回三步落宫与最终落宫（索引从 0 起）。"""
    step1 = (month - 1) % 6
    step2 = (step1 + day - 1) % 6
    step3 = (step2 + hour - 1) % 6
    return step1, step2, step3


def build(args):
    if args.date and args.time:
        from lunar_python import Solar
        y, m, d = [int(x) for x in args.date.split("-")]
        hh, mm = [int(x) for x in args.time.split(":")]
        lunar = Solar.fromYmd(y, m, d).getLunar()
        month = abs(lunar.getMonth())
        day = lunar.getDay()
        hour = hour_order(hh)
        src = "公历 %s %s → 农历%s月%s日 时支序 %d" % (args.date, args.time, month, day, hour)
    elif args.month and args.day and args.hour:
        month, day, hour = args.month, args.day, args.hour
        src = "手工输入：农历%s月%s日 时支序 %d" % (month, day, hour)
    else:
        raise SystemExit("需要 --date/--time，或 --month/--day/--hour 三件套")

    s1, s2, s3 = cast(month, day, hour)
    return {
        "source": src,
        "month": month, "day": day, "hour": hour,
        "steps": [PALACES[s1], PALACES[s2], PALACES[s3]],
        "result": PALACES[s3],
        "note": NOTES[PALACES[s3]],
        "boundary": "民俗速占，只作文化了解，不作决策或预测依据。",
    }


def render(r):
    return "\n".join([
        "═" * 40,
        " 小六壬（掌诀顺数）",
        " %s" % r["source"],
        " 月宫 → %s" % r["steps"][0],
        " 日宫 → %s" % r["steps"][1],
        " 时宫 → %s" % r["steps"][2],
        " 落宫：%s（%s）" % (r["result"], r["note"]),
        " 说明：%s" % r["boundary"],
        "═" * 40,
    ])


def main():
    ap = argparse.ArgumentParser(description="小六壬掌诀")
    ap.add_argument("--date")
    ap.add_argument("--time")
    ap.add_argument("--month", type=int)
    ap.add_argument("--day", type=int)
    ap.add_argument("--hour", type=int, help="时支序：子=1 丑=2 … 亥=12")
    ap.add_argument("--json", nargs="?", const="-", metavar="PATH")
    a = ap.parse_args()
    r = build(a)
    if a.json:
        txt = json.dumps(r, ensure_ascii=False, indent=2)
        if a.json == "-":
            print(txt)
        else:
            open(a.json, "w", encoding="utf-8").write(txt)
            print("written: %s" % a.json)
    else:
        print(render(r))


if __name__ == "__main__":
    main()
