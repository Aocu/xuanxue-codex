#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""风水排盘：八宅（命卦/宅卦/九星方位）、二十四山、玄空飞星（三元九运）。

用法:
  python3 fengshui.py minggua --year 1990 --gender 男
  python3 fengshui.py bazhai --year 1990 --gender 男 --sitting 子
  python3 fengshui.py shan --degree 187.5
  python3 fengshui.py xuankong --period 9 --sitting 子 --facing 午
  python3 fengshui.py xuankong --period 8 --sitting 子 --facing 午 --json

口径:
  - 命卦公式：1900-1999 男(100-后两位)%9、女(后两位-4)%9；2000+ 男(99-后两位)%9、女(后两位+6)%9；
    余 0 作 9；余 5 男作坤、女作艮。
  - 八宅九星由卦爻变推出：上变生气、中变绝命、初变祸害、初中变天医、中上变五鬼、初上变六煞、三变延年。
  - 玄空：运星入中顺飞（洛书次序），山星/向星取本山所在宫之运星，按该星对应卦中「与坐向同元龙」之山的阴阳定顺逆。
  - 三元九运：一运1864起，每运20年；2024-2043 为九运。
"""
import argparse
import json
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from core import (BAGUA_BITS, BAGUA_DIRECTION, BAGUA_LUOSHU, LUOSHU_BAGUA, LUOSHU_GRID,
                  FLIGHT_ORDER, feixing, SANSHAN24, SHAN_BY_NAME, shan_from_degree, minggua,
                  bazhai_star, DONG_SI, XI_SI, BAGUA_WUXING, GAN, ZHI)

JIXIONG_ORDER = ["生气", "延年", "天医", "伏位", "祸害", "六煞", "五鬼", "绝命"]
JIXIONG_ADVICE = {
    "生气": "最吉。宜主卧、书房、常活动区；利生发、人际、进取。",
    "延年": "吉。宜卧室、客厅；利关系稳定、健康与长久。",
    "天医": "吉。宜卧室、老人房、养病休养位；利健康与恢复。",
    "伏位": "小吉。宜书房、静室、储物；主平稳守成。",
    "祸害": "凶。宜储物间、卫浴、走廊；不宜久卧。",
    "六煞": "凶。宜卫浴、杂物、过道；主口舌、情绪与人际耗损。",
    "五鬼": "大凶。宜卫浴、储物、空置；忌卧室与灶。",
    "绝命": "大凶。宜卫浴、储物、少停留；忌卧床、书桌、灶位。",
}
BAZHAI_XIANGXI = {  # 宅卦 → 各方位九星（由 core.bazhai_star 计算，此处保留歌诀校验）
    "乾": "六天五祸绝延生", "坎": "五天生延绝祸六", "艮": "六绝祸生延天五",
    "震": "延生祸绝五天六", "巽": "天五六祸生绝延", "离": "六五绝延祸生天",
    "坤": "天延绝生祸五六", "兑": "生祸延绝六五天",
}


def san_yuan_nine_yun(year=None):
    """年份 → (元, 运)。1864 起一运。"""
    import datetime
    y = year or datetime.date.today().year
    if y < 1864:
        return None
    n = (y - 1864) // 20
    period = n % 9 + 1
    yuan = ["上元", "中元", "下元"][n // 3 % 3] if n < 9 else ["上元", "中元", "下元"][(n % 9) // 3]
    start = 1864 + n * 20
    return {"period": period, "yuan": yuan, "start": start, "end": start + 19}


def bazhai_table(home_gua):
    """宅卦（或命卦）→ 八方九星表。方位取后天八卦方位。"""
    rows = []
    for gua, direction in BAGUA_DIRECTION.items():
        if gua == home_gua:
            name, luck, star = "伏位", "小吉", "左辅"
        else:
            name, luck, star = bazhai_star(home_gua, gua)
        rows.append({"direction": direction, "gua": gua,
                     "star": name, "xing": star, "luck": luck,
                     "advice": JIXIONG_ADVICE[name]})
    rows.sort(key=lambda r: JIXIONG_ORDER.index(r["star"]))
    return rows


def xuankong(period, sitting, facing=None):
    """玄空飞星排盘。sitting/facing 为二十四山名。"""
    s = SHAN_BY_NAME[sitting]
    if facing is None:
        idx = [x["name"] for x in SANSHAN24].index(sitting)
        facing = SANSHAN24[(idx + 12) % 24]["name"]
    f = SHAN_BY_NAME[facing]

    yun_pan = feixing(period, True)          # 运盘：当运星入中顺飞

    def mount_pan(shan):
        """山/向盘：取该山所在宫位的运星，再看该运星对应卦中同元龙之山的阴阳。"""
        gua = shan["gua"]
        star = yun_pan[gua]
        star_gua = LUOSHU_BAGUA[star]
        # 该星卦中与目标山同元龙的那一山
        same_yuan = [x for x in SANSHAN24 if x["gua"] == star_gua and x["yuan"] == shan["yuan"]]
        ref = same_yuan[0] if same_yuan else shan
        forward = ref["yang"]
        return feixing(star, forward), star, ref["name"], forward

    shan_pan, shan_center, shan_ref, shan_fwd = mount_pan(s)
    xiang_pan, xiang_center, xiang_ref, xiang_fwd = mount_pan(f)

    grid = []
    for row in LUOSHU_GRID:
        line = []
        for gua in row:
            line.append({
                "gua": gua,
                "direction": BAGUA_DIRECTION.get(gua, "中"),
                "yun": yun_pan[gua],
                "shan": shan_pan[gua],
                "xiang": xiang_pan[gua],
            })
        grid.append(line)

    # 格局判定
    s_gua, f_gua = s["gua"], f["gua"]
    shan_at_sit, shan_at_face = shan_pan[s_gua], shan_pan[f_gua]
    xiang_at_sit, xiang_at_face = xiang_pan[s_gua], xiang_pan[f_gua]
    if shan_at_sit == period and xiang_at_face == period:
        pattern = "旺山旺向"
        note = "当运山星到坐、向星到向。宜坐实朝空，主丁财两旺，最利此运。"
    elif shan_at_face == period and xiang_at_sit == period:
        pattern = "上山下水"
        note = "山星到向、向星到坐，与形势要求相反。宜坐空朝实（背水面山）化解，否则丁财受损。"
    elif shan_at_face == period and xiang_at_face == period:
        pattern = "双星会向"
        note = "山向两当运星同到向首。宜向首开门、见水见路，利财；坐山宜高实补丁。"
    elif shan_at_sit == period and xiang_at_sit == period:
        pattern = "双星会坐"
        note = "山向两当运星同到坐山。宜坐后有水有路（后门/后窗），利财；前方向首宜平和。"
    else:
        pattern = "一般格局"
        note = "当运星未形成上述四种典型组合，需结合城门、七星打劫与形峦具体论。"

    return {
        "period": period,
        "sitting": s, "facing": f,
        "shan_center": shan_center, "shan_ref": shan_ref, "shan_forward": shan_fwd,
        "xiang_center": xiang_center, "xiang_ref": xiang_ref, "xiang_forward": xiang_fwd,
        "grid": grid, "pattern": pattern, "note": note,
    }


def render_xuankong(r):
    L = []
    a = L.append
    a("═" * 56)
    a(" 玄空飞星  %d 运  %s山%s向" % (r["period"], r["sitting"]["name"], r["facing"]["name"]))
    a(" 山星：运星%d（%s宫）→ 取%s卦%s（%s）%s飞" % (
        r["shan_center"], LUOSHU_BAGUA[r["shan_center"]], LUOSHU_BAGUA[r["shan_center"]],
        r["shan_ref"], "阳" if r["shan_forward"] else "阴", "顺" if r["shan_forward"] else "逆"))
    a(" 向星：运星%d（%s宫）→ 取%s卦%s（%s）%s飞" % (
        r["xiang_center"], LUOSHU_BAGUA[r["xiang_center"]], LUOSHU_BAGUA[r["xiang_center"]],
        r["xiang_ref"], "阳" if r["xiang_forward"] else "阴", "顺" if r["xiang_forward"] else "逆"))
    a("─" * 56)
    a("        %-14s %-14s %-14s" % ("东南 " + r["grid"][0][0]["gua"], "南 " + r["grid"][0][1]["gua"], "西南 " + r["grid"][0][2]["gua"]))
    for row in r["grid"]:
        cells = []
        for c in row:
            cells.append("%d-%d-%d" % (c["yun"], c["shan"], c["xiang"]))
        a("        %-14s %-14s %-14s" % tuple(cells))
    a("        格式：运星-山星-向星")
    a("─" * 56)
    a(" 格局：%s" % r["pattern"])
    a(" %s" % r["note"])
    a(" 提示：玄空重「形峦配理气」。飞星只给理气框架，实际断事须看实地山水、门窗、楼层与动线。")
    return "\n".join(L)


def render_bazhai(name, gua, rows, extra=None):
    L = []
    a = L.append
    a("═" * 56)
    a(" %s：%s卦（%s）" % (name, gua, BAGUA_DIRECTION[gua]))
    a(" 属性：%s" % ("东四命/东四宅" if gua in DONG_SI else "西四命/西四宅"))
    a("─" * 56)
    a(" 方位     卦   九星    吉凶    用法")
    for r in rows:
        a(" %-6s %-3s %-6s %-6s %s" % (r["direction"], r["gua"], r["star"], r["luck"], r["advice"]))
    if extra:
        a("─" * 56)
        a(extra)
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description="风水排盘")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("minggua", help="八宅命卦与八方吉凶")
    p1.add_argument("--year", type=int, required=True)
    p1.add_argument("--gender", required=True, choices=["男", "女"])
    p1.add_argument("--json", action="store_true")

    p2 = sub.add_parser("bazhai", help="宅卦（坐向）八方吉凶，可叠加命卦看宅命相配")
    p2.add_argument("--sitting", help="坐山（二十四山名，如 子/丑/艮/寅/甲）")
    p2.add_argument("--facing", help="朝向（不给则取对宫）")
    p2.add_argument("--year", type=int, help="叠加命卦用")
    p2.add_argument("--gender", choices=["男", "女"])
    p2.add_argument("--json", action="store_true")

    p3 = sub.add_parser("shan", help="度数 → 二十四山/卦/元龙/阴阳")
    p3.add_argument("--degree", type=float, required=True)
    p3.add_argument("--json", action="store_true")

    p4 = sub.add_parser("xuankong", help="玄空飞星排盘")
    p4.add_argument("--period", type=int, help="运（1-9），不给则按当前年份推算")
    p4.add_argument("--sitting", required=True)
    p4.add_argument("--facing")
    p4.add_argument("--json", action="store_true")

    p5 = sub.add_parser("yun", help="年份 → 三元九运")
    p5.add_argument("--json", action="store_true", help="输出 JSON")
    p5.add_argument("--year", type=int)

    args = ap.parse_args()

    if args.cmd == "minggua":
        gua = minggua(args.year, args.gender)
        rows = bazhai_table(gua)
        if args.json:
            print(json.dumps({"year": args.year, "gender": args.gender, "gua": gua,
                              "group": "东四" if gua in DONG_SI else "西四", "rows": rows},
                             ensure_ascii=False, indent=2))
        else:
            print(render_bazhai("%d 年%s命" % (args.year, args.gender), gua, rows))

    elif args.cmd == "bazhai":
        if not args.sitting:
            ap.error("bazhai 需要 --sitting")
        s = SHAN_BY_NAME[args.sitting]
        home = s["gua"]
        rows = bazhai_table(home)
        extra = None
        if args.year and args.gender:
            mg = minggua(args.year, args.gender)
            match = "相配（同属%s）" % ("东四" if mg in DONG_SI else "西四") if (mg in DONG_SI) == (home in DONG_SI) else "不配（东西四混）"
            extra = "宅命：命卦 %s（%s）｜宅卦 %s（%s）→ %s" % (
                mg, "东四" if mg in DONG_SI else "西四", home, "东四" if home in DONG_SI else "西四", match)
        if args.json:
            print(json.dumps({"sitting": s, "home_gua": home, "rows": rows}, ensure_ascii=False, indent=2))
        else:
            print(render_bazhai("宅卦（坐%s）" % args.sitting, home, rows, extra))

    elif args.cmd == "shan":
        s = shan_from_degree(args.degree)
        if args.json:
            print(json.dumps(s, ensure_ascii=False))
        else:
            print("度数 %.1f° → %s山（%s卦·%s·%s）" % (args.degree, s["name"], s["gua"], s["yuan"], "阳" if s["yang"] else "阴"))

    elif args.cmd == "xuankong":
        period = args.period or san_yuan_nine_yun()["period"]
        r = xuankong(period, args.sitting, args.facing)
        if args.json:
            print(json.dumps(r, ensure_ascii=False, indent=2))
        else:
            print(render_xuankong(r))

    elif args.cmd == "yun":
        d = san_yuan_nine_yun(args.year)
        if getattr(args, "json", False):
            print(json.dumps(d, ensure_ascii=False))
        else:
            yy = args.year or "今年"
            print("%s → 第 %d 运（%s）  该运起止 %d–%d" %
                  (yy, d["period"], d["yuan"].replace("元元","元"), d["start"], d["end"]))
            print("  九运表：一运1864-1883 二运1884-1903 三运1904-1923 四运1924-1943 "
                  "五运1944-1963(寄坤艮) 六运1964-1983 七运1984-2003 八运2004-2023 九运2024-2043")


if __name__ == "__main__":
    main()
