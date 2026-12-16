#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""大六壬排盘：天地盘、四课、三传（九宗门简化）、十二天将、旬空、驿马。

用法:
  python3 daliuren.py --date 2026-11-27 --time 10:30
  python3 daliuren.py --date 2026-11-27 --time 10:30 --json out.json

口径（须随回答声明）：
  - 月将按中气换将（雨水后亥将…冬至后丑将）；
  - 昼夜贵人按卯—申为昼、酉—寅为夜；
  - 贵人顺逆：贵人临亥子丑寅卯辰顺布，临巳午未申酉戌逆布；
  - 三传取法：贼克→比用→涉害（孟仲季简法）→遥克→昴星→别责→八专→伏吟→返吟。
    涉害深度为简化判定，流派有异；仅作排盘演示，不作断语。
"""
import argparse
import json

ZHI = list("子丑寅卯辰巳午未申酉戌亥")
ZHI_WX = "水土木木土火火土金金土水"
GAN_WX = dict(zip("甲乙丙丁戊己庚辛壬癸", "木木火火土土金金水水"))
JI_GONG = {"甲": 2, "乙": 4, "丙": 5, "丁": 7, "戊": 5, "己": 7,
           "庚": 8, "辛": 10, "壬": 11, "癸": 1}
# 中气 → 月将（地支序）
ZHONGQI_TO_GENERAL = {
    "冬至": 1, "大寒": 0, "雨水": 11, "春分": 10, "谷雨": 9, "小满": 8,
    "夏至": 7, "大暑": 6, "处暑": 5, "秋分": 4, "霜降": 3, "小雪": 2,
}
GENERAL_NAME = {11: "登明", 10: "河魁", 9: "从魁", 8: "传送", 7: "小吉",
                6: "胜光", 5: "太乙", 4: "天罡", 3: "太冲", 2: "功曹",
                1: "大吉", 0: "神后"}
JIANG = ["贵人", "螣蛇", "朱雀", "六合", "勾陈", "青龙",
         "天空", "白虎", "太常", "玄武", "太阴", "天后"]
GUI_REN = {  # 日干 → (昼贵, 夜贵)
    "甲": (1, 7), "戊": (1, 7), "庚": (1, 7), "乙": (0, 8), "己": (0, 8),
    "丙": (11, 9), "丁": (11, 9), "壬": (5, 3), "癸": (5, 3), "辛": (6, 2),
}
YIMA = {"申": "寅", "子": "寅", "辰": "寅", "寅": "申", "午": "申", "戌": "申",
        "巳": "亥", "酉": "亥", "丑": "亥", "亥": "巳", "卯": "巳", "未": "巳"}


def ke(a, b):
    """a 克 b ?"""
    return {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}[a] == b


def zhi_wx(z):
    return ZHI_WX[ZHI.index(z)]


def general_for(solar):
    """按最近中气定月将：从当前时刻向前找最近的中气（跳过十二节）。"""
    cur = solar
    for _ in range(8):
        jq = cur.getLunar().getPrevJieQi(True)
        name = jq.getName()
        if name in ZHONGQI_TO_GENERAL:
            return ZHONGQI_TO_GENERAL[name], name
        cur = jq.getSolar().next(-1)
    raise ValueError("未能定位中气")


def build(y, m, d, hh, mm, sect=1):
    from lunar_python import Solar
    solar = Solar.fromYmdHms(y, m, d, hh, mm, 0)
    lunar = solar.getLunar()
    ec = lunar.getEightChar()
    day_gz = ec.getDay()
    day_gan, day_zhi = day_gz[0], day_gz[1]
    hour_zhi = lunar.getTimeZhi()

    gen_idx, gen_qi = general_for(solar)
    t = ZHI.index(hour_zhi)
    offset = (gen_idx - t) % 12
    tianpan = [(i + offset) % 12 for i in range(12)]  # 地盘 i 上的天盘支序

    def up(zhi_idx):
        return tianpan[zhi_idx % 12]

    # 四课
    gan_gong = JI_GONG[day_gan]
    gan_yang = up(gan_gong)
    gan_yin = up(gan_yang)
    zhi_yang = up(ZHI.index(day_zhi))
    zhi_yin = up(zhi_yang)
    # (下, 上) 以地支序表示
    courses = [(gan_gong, gan_yang), (gan_yang, gan_yin),
               (ZHI.index(day_zhi), zhi_yang), (zhi_yang, zhi_yin)]

    # 日干五行与阴阳
    gan_wx = GAN_WX[day_gan]
    gan_yang_flag = day_gan in "甲丙戊庚壬"

    def wx_of(idx):
        return ZHI_WX[idx]

    # 贼克候选
    zei, ke_cand = [], []  # 下贼上 / 上克下
    for i, (down, up_) in enumerate(courses):
        if ke(wx_of(down), wx_of(up_)):
            zei.append((i, up_))
        elif ke(wx_of(up_), wx_of(down)):
            ke_cand.append((i, up_))

    def same_yinyang(zhi_idx):
        return (zhi_idx % 2 == 0) == gan_yang_flag

    def biyong(cands):
        if len(cands) == 1:
            return cands[0][1]
        filt = [c for c in cands if same_yinyang(c[1])]
        if len(filt) == 1:
            return filt[0][1]
        use = filt if filt else cands
        # 涉害简法：取孟(寅申巳亥)优先，再仲，再季
        order = {"孟": 0, "仲": 1, "季": 2}
        def cat(z):
            if z in (2, 8, 5, 11):
                return 0
            if z in (0, 6, 3, 9):
                return 1
            return 2
        use = sorted(use, key=lambda c: (cat(c[1]), c[0]))
        return use[0][1]

    chuan = None
    method = ""
    if zei:
        chuan = biyong(zei)
        method = "贼克"
    elif ke_cand:
        chuan = biyong(ke_cand)
        method = "克"
    else:
        # 遥克：上神克日干（弹射）优先，日干克上神（蒿矢）次之
        ups = [c[1] for c in courses]
        tan = [u for u in ups if ke(wx_of(u), gan_wx)]
        hao = [u for u in ups if ke(gan_wx, wx_of(u))]
        if tan:
            chuan = biyong([(0, u) for u in tan])
            method = "遥克·弹射"
        elif hao:
            chuan = biyong([(0, u) for u in hao])
            method = "遥克·蒿矢"
        elif offset == 6:
            chuan = ZHI.index(YIMA[day_zhi])
            method = "返吟"
        elif offset == 0:
            chuan = gan_yang if gan_yang_flag else zhi_yang
            method = "伏吟"
        else:
            # 昴星
            if gan_yang_flag:
                chuan = up(9)  # 酉上神
                method = "昴星·阳"
            else:
                # 酉下神：天盘酉所临地盘
                chuan = (9 - offset) % 12
                method = "昴星·阴"
            # 别责：四课不备（去重后少于4）
            uniq = len({(c[0], c[1]) for c in courses})
            if uniq < 4 and method.startswith("昴星"):
                he_gan = {"甲": "己", "己": "甲", "乙": "庚", "庚": "乙", "丙": "辛",
                          "辛": "丙", "丁": "壬", "壬": "丁", "戊": "癸", "癸": "戊"}[day_gan]
                if gan_yang_flag:
                    chuan = up(JI_GONG[he_gan])
                    method = "别责·阳"
                else:
                    third = {"申": "子", "子": "辰", "辰": "申", "寅": "午", "午": "戌",
                             "戌": "寅", "巳": "酉", "酉": "丑", "丑": "巳",
                             "亥": "卯", "卯": "未", "未": "亥"}[day_zhi]
                    chuan = up(ZHI.index(third))
                    method = "别责·阴"

    # 中末传：初传上神
    mid = up(chuan)
    last = up(mid)
    # 伏吟特殊：刑链
    if method == "伏吟":
        def xing(z):
            xing_map = {0: 3, 3: 0, 1: 10, 10: 1, 2: 5, 5: 2, 4: 4, 6: 6,
                        7: 7, 8: 8, 9: 9, 11: 11}
            return xing_map[z]
        mid = xing(chuan)
        if mid == chuan:
            mid = (chuan + 6) % 12
        last = xing(mid)
        if last == mid:
            last = (mid + 6) % 12

    # 天将
    is_day = 3 <= t <= 8  # 卯至申
    gui = GUI_REN[day_gan][0 if is_day else 1]
    gui_pos = (gui - offset) % 12  # 贵人临地盘宫
    forward = gui_pos in (11, 0, 1, 2, 3, 4)
    jiang_by_tianpan = {}
    for k, name in enumerate(JIANG):
        pos = (gui_pos + k) % 12 if forward else (gui_pos - k) % 12
        jiang_by_tianpan[(pos + offset) % 12] = name

    # 旬空：用 lunar_python 的八字旬空
    xunkong = ec.getDayXunKong()

    def zname(i):
        return ZHI[i]

    return {
        "input": "%04d-%02d-%02d %02d:%02d" % (y, m, d, hh, mm),
        "day_gz": day_gz,
        "hour_zhi": hour_zhi,
        "month_general": {"zhi": zname(gen_idx), "name": GENERAL_NAME[gen_idx], "qi": gen_qi},
        "offset": offset,
        "tianpan": [{"dipan": zname(i), "tianpan": zname(tianpan[i]),
                     "jiang": jiang_by_tianpan.get(tianpan[i], "")} for i in range(12)],
        "courses": [{"down": zname(c[0]), "up": zname(c[1]),
                     "jiang": jiang_by_tianpan.get(c[1], "")} for c in courses],
        "sanchuan": {"chu": zname(chuan), "zhong": zname(mid), "mo": zname(last),
                     "method": method,
                     "jiang": [jiang_by_tianpan.get(chuan, ""),
                               jiang_by_tianpan.get(mid, ""),
                               jiang_by_tianpan.get(last, "")]},
        "xunkong": xunkong,
        "yima": YIMA[day_zhi],
        "note": "排盘层可复算；三传流派有异，涉害为简法；不作预测依据。",
    }


def render(r):
    L = []
    a = L.append
    a("═" * 52)
    a(" 大六壬排盘  %s  日柱 %s  时支 %s" % (r["input"], r["day_gz"], r["hour_zhi"]))
    a(" 月将：%s（%s，按中气 %s）  旬空：%s  驿马：%s" % (
        r["month_general"]["zhi"], r["month_general"]["name"],
        r["month_general"]["qi"], r["xunkong"], r["yima"]))
    a("─" * 52)
    a(" 四课（下/上·天将）：")
    for i, c in enumerate(r["courses"], 1):
        a("   %d课  %s / %s  %s" % (i, c["down"], c["up"], c["jiang"]))
    a(" 三传：%s → %s → %s   [%s]" % (
        r["sanchuan"]["chu"], r["sanchuan"]["zhong"], r["sanchuan"]["mo"],
        r["sanchuan"]["method"]))
    a(" 天将：%s / %s / %s" % tuple(r["sanchuan"]["jiang"]))
    a("─" * 52)
    a(" 天地盘（地盘→天盘·将）：")
    for row in r["tianpan"]:
        a("   %s → %s  %s" % (row["dipan"], row["tianpan"], row["jiang"]))
    a("═" * 52)
    a(" 注：" + r["note"])
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description="大六壬排盘")
    ap.add_argument("--date", required=True)
    ap.add_argument("--time", default="12:00")
    ap.add_argument("--json", nargs="?", const="-", metavar="PATH")
    a = ap.parse_args()
    y, m, d = [int(x) for x in a.date.split("-")]
    hh, mm = [int(x) for x in a.time.split(":")]
    r = build(y, m, d, hh, mm)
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
