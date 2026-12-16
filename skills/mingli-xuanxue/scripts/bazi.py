#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""八字排盘：四柱、藏干、十神、纳音、空亡、神煞、五行力量、旺衰、大运流年。

用法:
  python3 bazi.py --date 1990-05-20 --time 10:30 --gender 男
  python3 bazi.py --date 1990-05-20 --time 10:30 --gender 女 --lon 104.06 --json out.json
  python3 bazi.py --date 1990-05-20 --time 10:30 --gender 男 --year 2026

依赖: pip install lunar_python
说明: 真太阳时校正需 --lon（出生地经度），未给则按北京时间。
"""
import argparse
import json
import math
import sys
from datetime import datetime, timedelta

from lunar_python import Solar

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from core import (GAN, ZHI, GAN_WUXING, GAN_YINYANG, ZHI_WUXING, ZHI_CANGGAN, CANGGAN_WEIGHT,
                  SHISHEN_MEANING, shishen, wuxing_relation, SHENGXIAO)

GAN_WX = GAN_WUXING
ZHI_WX = ZHI_WUXING

# ---------- 神煞表 ----------
TIANYI = {"甲": "丑未", "戊": "丑未", "庚": "丑未", "乙": "子申", "己": "子申",
          "丙": "亥酉", "丁": "亥酉", "辛": "午寅", "壬": "卯巳", "癸": "卯巳"}
WENCHANG = {"甲": "巳", "乙": "午", "丙": "申", "戊": "申", "丁": "酉", "己": "酉",
            "庚": "亥", "辛": "子", "壬": "寅", "癸": "卯"}
YIMA = {"申": "寅", "子": "寅", "辰": "寅", "寅": "申", "午": "申", "戌": "申",
        "巳": "亥", "酉": "亥", "丑": "亥", "亥": "巳", "卯": "巳", "未": "巳"}
TAOHUA = {"申": "酉", "子": "酉", "辰": "酉", "寅": "卯", "午": "卯", "戌": "卯",
          "巳": "午", "酉": "午", "丑": "午", "亥": "子", "卯": "子", "未": "子"}
HUAGAI = {"申": "辰", "子": "辰", "辰": "辰", "寅": "戌", "午": "戌", "戌": "戌",
          "巳": "丑", "酉": "丑", "丑": "丑", "亥": "未", "卯": "未", "未": "未"}
JIANGXING = {"申": "子", "子": "子", "辰": "子", "寅": "午", "午": "午", "戌": "午",
             "巳": "酉", "酉": "酉", "丑": "酉", "亥": "卯", "卯": "卯", "未": "卯"}
YANGREN = {"甲": "卯", "丙": "午", "戊": "午", "庚": "酉", "壬": "子",
           "乙": "寅", "丁": "巳", "己": "巳", "辛": "申", "癸": "亥"}
LUSHEN = {"甲": "寅", "乙": "卯", "丙": "巳", "戊": "巳", "丁": "午", "己": "午",
          "庚": "申", "辛": "酉", "壬": "亥", "癸": "子"}
TIANDE = {"寅": "丁", "卯": "申", "辰": "壬", "巳": "辛", "午": "亥", "未": "甲",
          "申": "癸", "酉": "寅", "戌": "丙", "亥": "乙", "子": "巳", "丑": "庚"}
YUEDE = {"寅": "丙", "午": "丙", "戌": "丙", "申": "壬", "子": "壬", "辰": "壬",
         "亥": "甲", "卯": "甲", "未": "甲", "巳": "庚", "酉": "庚", "丑": "庚"}
GUCHEN = {"亥": "寅", "子": "寅", "丑": "寅", "寅": "巳", "卯": "巳", "辰": "巳",
          "巳": "申", "午": "申", "未": "申", "申": "亥", "酉": "亥", "戌": "亥"}
GUASU = {"亥": "戌", "子": "戌", "丑": "戌", "寅": "丑", "卯": "丑", "辰": "丑",
         "巳": "辰", "午": "辰", "未": "辰", "申": "未", "酉": "未", "戌": "未"}

SHISHEN_SHORT = {"比肩": "比", "劫财": "劫", "食神": "食", "伤官": "伤", "偏财": "才",
                 "正财": "财", "七杀": "杀", "正官": "官", "偏印": "枭", "正印": "印"}


def equation_of_time_minutes(dt):
    """均时差（分钟），近似公式，误差 < 30 秒。"""
    n = dt.timetuple().tm_yday
    b = 2 * math.pi * (n - 81) / 364.0
    return 9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b)


def true_solar_time(dt, lon):
    """北京时间 → 出生地真太阳时。"""
    return dt + timedelta(minutes=(lon - 120.0) * 4.0 + equation_of_time_minutes(dt))


def build(y, m, d, hh, mm, gender, lon=None, sect=2, year=None):
    raw = datetime(y, m, d, hh, mm)
    dt = true_solar_time(raw, lon) if lon is not None else raw
    solar = Solar.fromYmdHms(dt.year, dt.month, dt.day, dt.hour, dt.minute, 0)
    lunar = solar.getLunar()
    ec = lunar.getEightChar()
    ec.setSect(sect)

    day_gan = ec.getDayGan()
    pillars = []
    for key, label in [("Year", "年柱"), ("Month", "月柱"), ("Day", "日柱"), ("Time", "时柱")]:
        gan = getattr(ec, "get%sGan" % key)()
        zhi = getattr(ec, "get%sZhi" % key)()
        cang = getattr(ec, "get%sHideGan" % key)()
        ss_gan = getattr(ec, "get%sShiShenGan" % key)() if key != "Day" else "日主"
        ss_zhi = getattr(ec, "get%sShiShenZhi" % key)()
        pillars.append({
            "label": label,
            "ganzhi": gan + zhi,
            "gan": gan, "zhi": zhi,
            "gan_wuxing": GAN_WX[gan], "zhi_wuxing": ZHI_WX[zhi],
            "canggan": cang,
            "shishen_gan": ss_gan,
            "shishen_zhi": ss_zhi,
            "nayin": getattr(ec, "get%sNaYin" % key)(),
            "dishi": getattr(ec, "get%sDiShi" % key)(),
            "xunkong": getattr(ec, "get%sXunKong" % key)(),
        })

    # 五行力量（天干 1.0；地支藏干按 1.0/0.4/0.2 加权；月支额外加权）
    power = {w: 0.0 for w in ["木", "火", "土", "金", "水"]}
    detail = []
    for p in pillars:
        add = 1.0 * (1.3 if p["label"] == "月柱" else 1.0)
        power[p["gan_wuxing"]] += add
        detail.append((p["label"] + "干" + p["gan"], p["gan_wuxing"], round(add, 2)))
        zhi_scale = 1.5 if p["label"] == "月柱" else 1.0
        for i, g in enumerate(p["canggan"]):
            w = CANGGAN_WEIGHT[i] * zhi_scale
            power[GAN_WX[g]] += w
            detail.append((p["label"] + "支" + p["zhi"] + "藏" + g, GAN_WX[g], round(w, 2)))

    total = sum(power.values()) or 1.0
    power_pct = {k: round(v / total * 100, 1) for k, v in power.items()}

    # 十神统计（天干 + 藏干）
    ss_count = {k: 0.0 for k in SHISHEN_SHORT}
    for p in pillars:
        if p["label"] != "日柱":
            ss_count[shishen(day_gan, p["gan"])] += 1.0
        for i, g in enumerate(p["canggan"]):
            if p["label"] == "日柱" and i == 0 and g == day_gan:
                pass
            ss_count[shishen(day_gan, g)] += CANGGAN_WEIGHT[i]
    ss_count = {k: round(v, 2) for k, v in ss_count.items() if v > 0}

    # 旺衰（扶抑法简化打分）：日主得令/得地/得势
    dw = GAN_WX[day_gan]
    support = sum(v for k, v in power.items() if k == dw or wuxing_relation(dw, k) == "生我")
    ratio = support / total

    month_zhi = pillars[1]["zhi"]
    month_wx = ZHI_WX[month_zhi]
    rel_month = wuxing_relation(dw, month_wx)
    season = {"同": "得令（当令）", "生我": "得令（受生）", "我生": "失令（泄气）",
              "我克": "失令（耗身）", "克我": "失令（受克）"}[rel_month]

    if ratio >= 0.55:
        strength = "偏强"
    elif ratio <= 0.45:
        strength = "偏弱"
    else:
        strength = "中和"

    # 用神方向（扶抑 + 调候提示，仅作参考）
    yong = []
    if strength == "偏弱":
        yong.append("印（生我）、比劫（同我）：先补支持与同类，避免过度消耗")
    elif strength == "偏强":
        yong.append("食伤（我生）、财（我克）、官杀（克我）：以输出、承担与现实约束疏导")
    else:
        yong.append("以调候与流通为主，忌一方过旺")
    if month_wx in ("水", "土") and month_zhi in ("子", "丑", "亥"):
        yong.append("调候：冬生偏寒，喜火暖局（丙丁、巳午）")
    if month_zhi in ("巳", "午", "未"):
        yong.append("调候：夏生偏燥，喜水润局（壬癸、亥子）")

    # 神煞
    day_zhi = pillars[2]["zhi"]
    year_zhi = pillars[0]["zhi"]
    all_zhi = [p["zhi"] for p in pillars]
    shensha = {}

    def mark(name, targets, basis):
        hit = [z for z in targets if z in all_zhi]
        if hit:
            shensha[name] = {"hits": hit, "basis": basis}

    mark("天乙贵人", list(TIANYI[day_gan]), "日干")
    mark("文昌贵人", [WENCHANG[day_gan]], "日干")
    mark("禄神", [LUSHEN[day_gan]], "日干")
    mark("羊刃", [YANGREN[day_gan]], "日干")
    mark("驿马", [YIMA[year_zhi]], "年支")
    mark("桃花(咸池)", [TAOHUA[year_zhi]], "年支")
    mark("华盖", [HUAGAI[year_zhi]], "年支")
    mark("将星", [JIANGXING[year_zhi]], "年支")
    mark("天德贵人", [TIANDE[month_zhi]], "月支")
    mark("月德贵人", [YUEDE[month_zhi]], "月支")
    mark("孤辰", [GUCHEN[year_zhi]], "年支")
    mark("寡宿", [GUASU[year_zhi]], "年支")

    # 大运
    yun = ec.getYun(1 if gender == "男" else 0)
    start = {
        "years": yun.getStartYear(), "months": yun.getStartMonth(),
        "days": yun.getStartDay(), "hours": yun.getStartHour(),
        "solar": yun.getStartSolar().toYmd(),
        "text": "出生后 %d 年 %d 个月 %d 天 %d 小时起运（交运日 %s）" % (
            yun.getStartYear(), yun.getStartMonth(), yun.getStartDay(), yun.getStartHour(),
            yun.getStartSolar().toYmd()),
    }
    dayun = []
    for dy in yun.getDaYun()[1:9]:
        item = {"index": dy.getIndex(), "ganzhi": dy.getGanZhi(),
                "start_year": dy.getStartYear(), "end_year": dy.getEndYear(),
                "start_age": dy.getStartAge(), "end_age": dy.getEndAge()}
        if dy.getGanZhi():
            item["shishen_gan"] = shishen(day_gan, dy.getGanZhi()[0])
        dayun.append(item)

    # 目标年流年
    target_year = year or datetime.now().year
    liunian = None
    for dy in yun.getDaYun():
        for ln in dy.getLiuNian():
            if ln.getYear() == target_year:
                liunian = {"year": target_year, "ganzhi": ln.getGanZhi(), "age": ln.getAge(),
                           "dayun": dy.getGanZhi(),
                           "shishen_gan": shishen(day_gan, ln.getGanZhi()[0])}
    if not liunian:
        ln_ganzhi = None
        try:
            from lunar_python import LunarYear
            ln_ganzhi = LunarYear.fromYear(target_year).getGanZhi()
        except Exception:
            pass
        if ln_ganzhi:
            liunian = {"year": target_year, "ganzhi": ln_ganzhi,
                       "shishen_gan": shishen(day_gan, ln_ganzhi[0])}

    # 空亡（日柱旬空）
    xunkong_day = pillars[2]["xunkong"]

    result = {
        "input": {
            "birth": "%04d-%02d-%02d %02d:%02d" % (y, m, d, hh, mm),
            "gender": gender,
            "longitude": lon,
            "true_solar_time": dt.strftime("%Y-%m-%d %H:%M") if lon is not None else None,
            "sect": sect,
        },
        "lunar": {
            "date": lunar.toString(),
            "year": lunar.getYearInChinese() + "年",
            "shengxiao": SHENGXIAO[pillars[0]["zhi"]],
            "jieqi_month": lunar.getJieQi() or "",
        },
        "pillars": pillars,
        "day_master": {"gan": day_gan, "wuxing": dw, "yinyang": GAN_YINYANG[day_gan],
                       "image": {"甲": "参天大木", "乙": "花草藤萝", "丙": "太阳之火",
                                 "丁": "灯烛之火", "戊": "城墙厚土", "己": "田园之土",
                                 "庚": "刀剑之金", "辛": "珠玉之金", "壬": "江海之水",
                                 "癸": "雨露之水"}[day_gan]},
        "wuxing_power": power_pct,
        "wuxing_raw": {k: round(v, 2) for k, v in power.items()},
        "shishen_count": ss_count,
        "strength": {"season": season, "support_ratio": round(ratio, 3),
                     "verdict": strength, "method": "天干1.0/藏干1.0·0.4·0.2/月支×1.5 加权，仅扶抑法粗判"},
        "yongshen_hint": yong,
        "shensha": shensha,
        "xunkong": xunkong_day,
        "extra": {"taiyuan": ec.getTaiYuan() + "（" + ec.getTaiYuanNaYin() + "）",
                  "minggong": ec.getMingGong() + "（" + ec.getMingGongNaYin() + "）",
                  "shengong": ec.getShenGong() + "（" + ec.getShenGongNaYin() + "）",
                  "taixi": ec.getTaiXi() + "（" + ec.getTaiXiNaYin() + "）"},
        "yun": {"start": start, "dayun": dayun},
        "liunian": liunian,
    }
    return result



def wpad(s, width):
    """按显示宽度补空格（CJK 计 2 列）"""
    import unicodedata
    w = sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)
    return s + " " * max(0, width - w)

def render_text(r):
    L = []
    a = L.append
    a("═" * 58)
    a(" 八字排盘  %s  %s" % (r["input"]["birth"], r["input"]["gender"] + "命"))
    if r["input"]["true_solar_time"]:
        a(" 真太阳时  %s（经度 %.2f°）" % (r["input"]["true_solar_time"], r["input"]["longitude"]))
    a(" 农历 %s  生肖%s" % (r["lunar"]["date"], r["lunar"]["shengxiao"]))
    a("─" * 58)
    a("        " + "".join(wpad(n, 11) for n in ("年柱", "月柱", "日柱", "时柱")))
    a(" 天干   " + "".join(wpad(p["gan"], 11) for p in r["pillars"]))
    a(" 地支   " + "".join(wpad(p["zhi"], 11) for p in r["pillars"]))
    a(" 干十神 " + "".join(wpad(p["shishen_gan"], 11) for p in r["pillars"]))
    a(" 支十神 " + "".join(wpad("·".join(p["shishen_zhi"]), 11) for p in r["pillars"]))
    a(" 藏干   " + "".join(wpad("".join(p["canggan"]), 11) for p in r["pillars"]))
    a(" 纳音   " + "".join(wpad(p["nayin"], 11) for p in r["pillars"]))
    a(" 星运   " + "".join(wpad(p["dishi"], 11) for p in r["pillars"]))
    a(" 空亡   " + "".join(wpad(p["xunkong"], 11) for p in r["pillars"]))
    a("─" * 58)
    dm = r["day_master"]
    a(" 日主：%s%s（%s）  %s" % (dm["yinyang"], dm["gan"], dm["wuxing"], dm["image"]))
    st = r["strength"]
    a(" 月令：%s → %s；帮扶比 %.1f%% → %s" % (r["pillars"][1]["zhi"], st["season"], st["support_ratio"] * 100, st["verdict"]))
    a(" 五行： " + "  ".join("%s%.1f%%" % (k, v) for k, v in r["wuxing_power"].items()))
    a(" 十神： " + "  ".join("%s%.2f" % (k, v) for k, v in sorted(r["shishen_count"].items(), key=lambda x: -x[1])))
    a(" 用神方向（仅参考）：")
    for y in r["yongshen_hint"]:
        a("   · " + y)
    if r["shensha"]:
        a(" 神煞：")
        for k, v in r["shensha"].items():
            a("   · %s：%s（%s）" % (k, "、".join(v["hits"]), v["basis"]))
    a("─" * 58)
    a(" " + r["yun"]["start"]["text"])
    a(" 大运：")
    for d in r["yun"]["dayun"]:
        a("   %2d. %s  %d-%d  %d-%d岁  %s" % (d["index"], d["ganzhi"] or "（未起运）",
                                              d["start_year"], d["end_year"],
                                              d["start_age"] or 0, d["end_age"] or 0,
                                              d.get("shishen_gan", "")))
    if r["liunian"]:
        ln = r["liunian"]
        a(" %d 流年：%s（%s）｜所处大运 %s" % (ln["year"], ln["ganzhi"], ln.get("shishen_gan", ""), ln.get("dayun", "")))
    a("─" * 58)
    e = r["extra"]
    a(" 胎元 %s｜命宫 %s｜身宫 %s｜胎息 %s" % (e["taiyuan"], e["minggong"], e["shengong"], e["taixi"]))
    a(" 注：旺衰/用神为扶抑法粗判，非定论；专业判断需结合格局、调候、通根透干与具体事项。")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description="八字排盘")
    ap.add_argument("--date", required=True, help="公历生日 YYYY-MM-DD")
    ap.add_argument("--time", default="12:00", help="出生时间 HH:MM")
    ap.add_argument("--gender", default="男", choices=["男", "女"])
    ap.add_argument("--lon", type=float, help="出生地经度（东经为正），给则做真太阳时校正")
    ap.add_argument("--sect", type=int, default=2, choices=[1, 2], help="1=晚子时算次日 2=晚子时算当日")
    ap.add_argument("--year", type=int, help="查看某年流年")
    ap.add_argument("--json", nargs="?", const="-", metavar="PATH",
                    help="输出 JSON：不带路径打到标准输出，带路径写入文件")
    args = ap.parse_args()
    y, m, d = [int(x) for x in args.date.split("-")]
    hh, mm = [int(x) for x in args.time.split(":")]
    r = build(y, m, d, hh, mm, args.gender, args.lon, args.sect, args.year)
    if args.json:
        txt = json.dumps(r, ensure_ascii=False, indent=2)
        if args.json == "-":
            print(txt)
        else:
            with open(args.json, "w", encoding="utf-8") as f:
                f.write(txt)
            print("written: %s" % args.json)
    else:
        print(render_text(r))


if __name__ == "__main__":
    main()
