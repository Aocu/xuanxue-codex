#!/usr/bin/env python3
"""黄历与择日：day 查看某日，find 在区间内挑选符合条件的日子。"""
import argparse, json
from lunar_python import Solar

def build_day(y, m, d):
    solar = Solar.fromYmd(y, m, d)
    l = solar.getLunar()
    return {
        "solar": "%04d-%02d-%02d" % (y, m, d),
        "week": "星期" + "日一二三四五六"[solar.getWeek()],
        "lunar": l.toString(),
        "year_gz": l.getYearInGanZhi() + "年",
        "shengxiao": l.getYearShengXiao(),
        "day_gz": l.getDayInGanZhi(),
        "nayin": l.getDayNaYin(),
        "zhixing": l.getZhiXing(),
        "tianshen": l.getDayTianShen(),
        "tianshen_luck": l.getDayTianShenLuck(),
        "xiu": l.getXiu() + "宿（" + l.getXiuLuck() + "）",
        "chong": l.getDayChongDesc(),
        "sha": l.getDaySha(),
        "pengzu": l.getPengZuGan() + "，" + l.getPengZuZhi(),
        "lu": l.getDayLu(),
        "jishen": l.getDayJiShen(),
        "xiongsha": l.getDayXiongSha(),
        "yi": l.getDayYi(),
        "ji": l.getDayJi(),
        "jieqi": l.getJieQi() or "",
        "xunkong": l.getDayXunKong(),
    }

def render(d):
    out = []
    a = out.append
    a("═" * 46)
    a(" %s  %s   农历%s" % (d["solar"], d["week"], d["lunar"]))
    a(" %s%s   日柱 %s   纳音 %s" % (d["year_gz"], d["shengxiao"], d["day_gz"], d["nayin"]))
    if d["jieqi"]:
        a(" 节气：%s" % d["jieqi"])
    a("─" * 46)
    a(" 建除 %s   值神 %s（%s）" % (d["zhixing"], d["tianshen"], d["tianshen_luck"]))
    a(" 二十八宿 %s   日禄 %s   旬空 %s" % (d["xiu"], d["lu"], d["xunkong"]))
    a(" 冲煞 %s   煞%s" % (d["chong"], d["sha"]))
    a(" 彭祖百忌：%s" % d["pengzu"])
    a(" 吉神宜趋：%s" % "、".join(d["jishen"]))
    a(" 凶煞宜忌：%s" % "、".join(d["xiongsha"]))
    a("──────────────────────────────────────────────")
    a(" 宜：%s" % "、".join(d["yi"]))
    a(" 忌：%s" % "、".join(d["ji"]))
    a("═" * 46)
    return "\n".join(out)

def cmd_day(args):
    y, m, d = [int(x) for x in args.date.split("-")]
    d = build_day(y, m, d)
    print(json.dumps(d, ensure_ascii=False, indent=2) if args.json else render(d))

def cmd_find(args):
    from datetime import date, timedelta
    y1, m1, d1 = [int(x) for x in args.start.split("-")]
    y2, m2, d2 = [int(x) for x in args.end.split("-")]
    cur, end = date(y1, m1, d1), date(y2, m2, d2)
    need = args.yi or []
    ban = args.avoid or []
    hits = []
    while cur <= end:
        info = build_day(cur.year, cur.month, cur.day)
        if all(k in info["yi"] for k in need) and not any(k in info["ji"] for k in ban):
            hits.append(info)
        cur += timedelta(days=1)
    print("区间内匹配 %d 天（条件：宜%s / 忌不含%s）" % (len(hits), "、".join(need) or "任意", "、".join(ban) or "无"))
    for h in hits:
        print(" %s %s  %s  %s  宜:%s" % (h["solar"], h["week"], h["day_gz"], h["zhixing"], "、".join(h["yi"])[:40]))

def main():
    p = argparse.ArgumentParser(description="黄历 / 择日")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("day"); a.add_argument("--date", required=True); a.add_argument("--json", action="store_true"); a.set_defaults(f=cmd_day)
    b = sub.add_parser("find"); b.add_argument("--start", required=True); b.add_argument("--end", required=True)
    b.add_argument("--yi", nargs="*"); b.add_argument("--avoid", nargs="*"); b.set_defaults(f=cmd_find)
    args = p.parse_args(); args.f(args)

if __name__ == "__main__":
    main()
