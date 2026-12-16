"""卦象工具：六爻装卦 + 梅花易数（含 64 卦名、纳甲、六亲、六神、世应）"""
import argparse, json, random, sys
from lunar_python import Solar

# 八卦：bits 顺序 =(初, 中, 上)，阳=1
BAGUA = {
    "乾": (1, 1, 1), "兑": (1, 1, 0), "离": (1, 0, 1), "震": (1, 0, 0),
    "巽": (0, 1, 1), "坎": (0, 1, 0), "艮": (0, 0, 1), "坤": (0, 0, 0),
}
NAME2BITS = {v: k for k, v in BAGUA.items()}
BAGUA_WX = {"乾": "金", "兑": "金", "离": "火", "震": "木", "巽": "木", "坎": "水", "艮": "土", "坤": "土"}

# 64 卦名：(上卦, 下卦) -> 卦名
NAMES64 = {}
_ROWS = {
    "乾": ["乾为天", "天风姤", "天山遁", "天地否", "天雷无妄", "天水讼", "天火同人", "天泽履"],  # 下卦 乾兑离震巽坎艮坤? 见下修正
}
# 用显式表避免顺序歧义：键为 (上, 下)
_T = [
    ("乾", "乾", "乾为天", "上乾下乾"), ("乾", "巽", "天风姤", "上乾下巽"), ("乾", "艮", "天山遁", "上乾下艮"),
    ("乾", "坤", "天地否", "上乾下坤"), ("乾", "震", "天雷无妄", "上乾下震"), ("乾", "坎", "天水讼", "上乾下坎"),
    ("乾", "离", "天火同人", "上乾下离"), ("乾", "兑", "天泽履", "上乾下兑"),
    ("兑", "乾", "泽天夬", "上兑下乾"), ("兑", "兑", "兑为泽", "上兑下兑"), ("兑", "艮", "泽山咸", "上兑下艮"),
    ("兑", "坤", "泽地萃", "上兑下坤"), ("兑", "震", "泽雷随", "上兑下震"), ("兑", "坎", "泽水困", "上兑下坎"),
    ("兑", "离", "泽火革", "上兑下离"), ("兑", "巽", "泽风大过", "上兑下巽"),
    ("离", "乾", "火天大有", "上离下乾"), ("离", "兑", "火泽睽", "上离下兑"), ("离", "离", "离为火", "上离下离"),
    ("离", "坤", "火地晋", "上离下坤"), ("离", "震", "火雷噬嗑", "上离下震"), ("离", "坎", "火水未济", "上离下坎"),
    ("离", "艮", "火山旅", "上离下艮"), ("离", "巽", "火风鼎", "上离下巽"),
    ("震", "乾", "雷天大壮", "上震下乾"), ("震", "兑", "雷泽归妹", "上震下兑"), ("震", "离", "雷火丰", "上震下离"),
    ("震", "坤", "雷地豫", "上震下坤"), ("震", "震", "震为雷", "上震下震"), ("震", "坎", "雷水解", "上震下坎"),
    ("震", "艮", "雷山小过", "上震下艮"), ("震", "巽", "雷风恒", "上震下巽"),
    ("巽", "乾", "风天小畜", "上巽下乾"), ("巽", "兑", "风泽中孚", "上巽下兑"), ("巽", "离", "风火家人", "上巽下离"),
    ("巽", "坤", "风地观", "上巽下坤"), ("巽", "震", "风雷益", "上巽下震"), ("巽", "坎", "风水涣", "上巽下坎"),
    ("巽", "艮", "风山渐", "上巽下艮"), ("巽", "巽", "巽为风", "上巽下巽"),
    ("坎", "乾", "水天需", "上坎下乾"), ("坎", "兑", "水泽节", "上坎下兑"), ("坎", "离", "水火既济", "上坎下离"),
    ("坎", "坤", "水地比", "上坎下坤"), ("坎", "震", "水雷屯", "上坎下震"), ("坎", "坎", "坎为水", "上坎下坎"),
    ("坎", "艮", "水山蹇", "上坎下艮"), ("坎", "巽", "水风井", "上坎下巽"),
    ("艮", "乾", "山天大畜", "上艮下乾"), ("艮", "兑", "山泽损", "上艮下兑"), ("艮", "离", "山火贲", "上艮下离"),
    ("艮", "坤", "山地剥", "上艮下坤"), ("艮", "震", "山雷颐", "上艮下震"), ("艮", "坎", "山水蒙", "上艮下坎"),
    ("艮", "艮", "艮为山", "上艮下艮"), ("艮", "巽", "山风蛊", "上艮下巽"),
    ("坤", "乾", "地天泰", "上坤下乾"), ("坤", "兑", "地泽临", "上坤下兑"), ("坤", "离", "地火明夷", "上坤下离"),
    ("坤", "坤", "坤为地", "上坤下坤"), ("坤", "震", "地雷复", "上坤下震"), ("坤", "坎", "地水师", "上坤下坎"),
    ("坤", "艮", "地山谦", "上坤下艮"), ("坤", "巽", "地风升", "上坤下巽"),
]
for up, lo, nm, sym in _T:
    NAMES64[(up, lo)] = (nm, sym)

# 纳甲：每卦内三爻 / 外三爻（干+支），初→上
NAJIA = {
    "乾": (["甲子", "甲寅", "甲辰"], ["壬午", "壬申", "壬戌"]),
    "坤": (["乙未", "乙巳", "乙卯"], ["癸丑", "癸亥", "癸酉"]),
    "震": (["庚子", "庚寅", "庚辰"], ["庚午", "庚申", "庚戌"]),
    "巽": (["辛丑", "辛亥", "辛酉"], ["辛未", "辛巳", "辛卯"]),
    "坎": (["戊寅", "戊辰", "戊午"], ["戊申", "戊戌", "戊子"]),
    "离": (["己卯", "己丑", "己亥"], ["己酉", "己未", "己巳"]),
    "艮": (["丙辰", "丙午", "丙申"], ["丙戌", "丙子", "丙寅"]),
    "兑": (["丁巳", "丁卯", "丁丑"], ["丁亥", "丁酉", "丁未"]),
}
GAN_WX = {"甲": "木", "乙": "木", "丙": "火", "丁": "火", "戊": "土", "己": "土", "庚": "金", "辛": "金", "壬": "水", "癸": "水"}
ZHI_WX = {"子": "水", "丑": "土", "寅": "木", "卯": "木", "辰": "土", "巳": "火", "午": "火",
          "未": "土", "申": "金", "酉": "金", "戌": "土", "亥": "水"}
SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}


def liuqin(palace_wx, yao_wx):
    if yao_wx == palace_wx:
        return "兄弟"
    if SHENG.get(yao_wx) == palace_wx:
        return "父母"
    if SHENG.get(palace_wx) == yao_wx:
        return "子孙"
    if KE.get(palace_wx) == yao_wx:
        return "妻财"
    if KE.get(yao_wx) == palace_wx:
        return "官鬼"
    return "?"


def build_palace(home):
    base = BAGUA[home] * 2
    def flip(idxs):
        b = list(base)
        for i in idxs:
            b[i] ^= 1
        return tuple(b)
    return [
        (base, 6, "本宫"), (flip([0]), 1, "一世"), (flip([0, 1]), 2, "二世"),
        (flip([0, 1, 2]), 3, "三世"), (flip([0, 1, 2, 3]), 4, "四世"),
        (flip([0, 1, 2, 3, 4]), 5, "五世"), (flip([0, 1, 2, 4]), 4, "游魂"),
        (flip([4]), 3, "归魂"),
    ]


GUA_INFO = {}
for _h in BAGUA:
    for _bits, _shi, _kind in build_palace(_h):
        GUA_INFO[_bits] = (_h, _shi, _kind)

LIUSHEN = ["青龙", "朱雀", "勾陈", "螣蛇", "白虎", "玄武"]
LIUSHEN_BY_GAN = {"甲": 0, "乙": 0, "丙": 1, "丁": 1, "戊": 2, "己": 3, "庚": 4, "辛": 4, "壬": 5, "癸": 5}


def zhuanggua(bits, day_gan="甲"):
    """bits: 本卦六爻 (初→上)，返回装卦明细"""
    up, lo = NAME2BITS[bits[3:]], NAME2BITS[bits[:3]]
    palace, shi, kind = GUA_INFO[bits]
    pw = BAGUA_WX[palace]
    rows = []
    for i in range(6):
        if i < 3:
            nj = NAJIA[lo][0][i]
        else:
            nj = NAJIA[up][1][i - 3]
        gan, zhi = nj[0], nj[1]
        rows.append({
            "爻位": ["初", "二", "三", "四", "五", "上"][i],
            "阴阳": "阳" if bits[i] else "阴",
            "纳甲": nj,
            "五行": ZHI_WX[zhi],
            "六亲": liuqin(pw, ZHI_WX[zhi]),
            "六神": LIUSHEN[(LIUSHEN_BY_GAN.get(day_gan, 0) + i) % 6],
            "世应": "世" if i + 1 == shi else ("应" if i + 1 == (shi + 3 - 1) % 6 + 1 else ""),
        })
    return {"卦名": NAMES64[(up, lo)][0], "卦象": NAMES64[(up, lo)][1],
            "上卦": up, "下卦": lo, "宫": palace, "宫五行": pw,
            "世爻": shi, "卦型": kind, "爻": rows}


def toss_coins():
    """三枚铜钱：3背=老阳9，2背=少阴8，1背=少阳7，0背=老阴6"""
    out = []
    for _ in range(6):
        n = sum(random.choice([1, 0]) for _ in range(3))
        out.append({3: 9, 2: 8, 1: 7, 0: 6}[n])
    return out


def from_numbers(nums):
    """6 个数（6/7/8/9），初爻在前"""
    return [int(x) for x in nums]


def meihua(y, m, d, hour_zhi_idx, month_lunar, day_lunar):
    """梅花易数时间起卦。hour_zhi_idx: 子=1..亥=12"""
    year_num = (y - 4) % 12 + 1          # 子年=1
    s1 = year_num + month_lunar + day_lunar
    up_i = s1 % 8 or 8
    s2 = s1 + hour_zhi_idx
    lo_i = s2 % 8 or 8
    dong = s2 % 6 or 6
    gua_num = {1: "乾", 2: "兑", 3: "离", 4: "震", 5: "巽", 6: "坎", 7: "艮", 8: "坤"}
    up, lo = gua_num[up_i], gua_num[lo_i]
    bits = BAGUA[lo] + BAGUA[up]
    return bits, dong, {"上卦数": up_i, "下卦数": lo_i, "动爻": dong,
                        "计算": "%d+%d+%d=%d→上卦%d；+%d=%d→下卦%d；%d%%6=%d" %
                                (year_num, month_lunar, day_lunar, s1, up_i, hour_zhi_idx, s2, lo_i, s2, dong)}


def bian(bits, dong):
    b = list(bits)
    b[dong - 1] ^= 1
    return tuple(b)


def hugua(bits):
    """互卦：下互=2,3,4；上互=3,4,5"""
    lo = tuple(bits[1:4])
    up = tuple(bits[2:5])
    return lo + up


def tiyong(bits, dong):
    """体用：动爻所在卦为用，另一为体"""
    dong_in_lower = dong <= 3
    ti_bits = bits[3:] if dong_in_lower else bits[:3]
    yong_bits = bits[:3] if dong_in_lower else bits[3:]
    return NAME2BITS[ti_bits], NAME2BITS[yong_bits]


def render(g, dong=None, extra=None, title="六爻装卦"):
    L = []
    L.append("═" * 54)
    L.append(" %s：%s（%s）" % (title, g["卦名"], g["卦象"]))
    L.append(" 卦宫：%s宫（%s）  %s  世爻：%s" % (g["宫"], g["宫五行"], g["卦型"], g["世爻"]))
    L.append("─" * 54)
    for i in range(5, -1, -1):   # 上爻 → 初爻
        y = g["爻"][i]
        mark = "●" if dong and (i + 1) == dong else " "
        L.append(" %s%s %s%s  %s %s  %s  %-2s %s" % (
            mark, y["爻位"], y["阴阳"] if y["阴阳"] == "阳" else "阴",
            "━" if y["阴阳"] == "阳" else "┅", y["六亲"], y["纳甲"],
            y["五行"], y["世应"], y["六神"]))
    if extra:
        L.append("─" * 54)
        for x in extra:
            L.append(" " + x)
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description="六爻 / 梅花易数起卦装卦")
    ap.add_argument("cmd", choices=["coins", "meihua", "lines"])
    ap.add_argument("--date", default="", help="起卦公历日期 YYYY-MM-DD（默认今天）")
    ap.add_argument("--time", default="", help="起卦时间 HH:MM")
    ap.add_argument("--lines", default="", help="手工六爻，如 7,8,9,6,7,8（初爻在前）")
    ap.add_argument("--day-gan", default="", help="用于六神；默认取起卦日的日干")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    import datetime
    now = datetime.datetime.now()
    ds = a.date or now.strftime("%Y-%m-%d")
    ts = a.time or now.strftime("%H:%M")
    y, m, d = [int(x) for x in ds.split("-")]
    hh, mm = [int(x) for x in ts.split(":")]
    solar = Solar.fromYmdHms(y, m, d, hh, mm, 0)
    lunar = solar.getLunar()
    day_gan = a.day_gan or lunar.getDayGan()
    dong = None
    extra = []
    if a.cmd == "meihua":
        zhi_idx = ((hh + 1) // 2) % 12 + 1
        bits, dong, info = meihua(y, m, d, zhi_idx, lunar.getMonth(), lunar.getDay())
        title = "梅花易数·时间起卦"
        extra.append("起卦：%s %s（农历%s月%s日 %s时）" % (ds, ts, lunar.getMonthInChinese(),
                                                          lunar.getDayInChinese(), lunar.getTimeZhi()))
        extra.append("取数：" + info["计算"])
        g = zhuanggua(bits, day_gan)
        bg = zhuanggua(bian(bits, dong), day_gan)
        hg = hugua(bits)
        ti, yong = tiyong(bits, dong)
        rel = {"生": "用生体，主顺、有外力相助", "克": "用克体，主受制、阻力",
               "比": "体用比和，主顺遂"}.get("比", "")
        tw, yw = BAGUA_WX[ti], BAGUA_WX[yong]
        if SHENG.get(yw) == tw:
            rel = "用生体：得助，事易成"
        elif KE.get(tw) == yw:
            rel = "体克用：可成，但需费力掌控"
        elif SHENG.get(tw) == yw:
            rel = "体生用：泄气耗损，易空忙"
        elif KE.get(yw) == tw:
            rel = "用克体：受制，阻力大"
        else:
            rel = "体用比和：顺遂"
        extra += ["体卦：%s（%s）  用卦：%s（%s）  → %s" % (ti, tw, yong, yw, rel),
                  "互卦：%s " % NAMES64[(NAME2BITS[hg[3:]], NAME2BITS[hg[:3]])][0],
                  "变卦：%s " % bg["卦名"]]
        print(json.dumps({"本卦": g, "变卦": bg, "动爻": dong, "体用": [ti, yong], "断": rel},
                         ensure_ascii=False, indent=2) if a.json else render(g, dong, extra, title))
        return
    nums = from_numbers(a.lines.split(",")) if a.cmd == "lines" else toss_coins()
    if len(nums) != 6:
        sys.exit("需要 6 个爻值")
    bits = tuple(1 if n in (7, 9) else 0 for n in nums)
    g = zhuanggua(bits, day_gan)
    dongs = [i + 1 for i, n in enumerate(nums) if n in (6, 9)]
    extra.append("起卦：%s %s  日干%s  爻值 %s" % (ds, ts, day_gan, ",".join(map(str, nums))))
    extra.append("动爻：%s" % ("、".join("%d爻" % x for x in dongs) if dongs else "无（静卦）"))
    if dongs:
        b = bits
        for x in dongs:
            b = bian(b, x)
        bg = zhuanggua(b, day_gan)
        extra.append("变卦：%s（%s）" % (bg["卦名"], bg["卦象"]))
    hg = hugua(bits)
    extra.append("互卦：%s" % NAMES64[(NAME2BITS[hg[3:]], NAME2BITS[hg[:3]])][0])
    print(json.dumps({"本卦": g, "爻值": nums, "动爻": dongs}, ensure_ascii=False, indent=2)
          if a.json else render(g, dongs[0] if len(dongs) == 1 else None, extra, "六爻·铜钱起卦"))


if __name__ == "__main__":
    main()
