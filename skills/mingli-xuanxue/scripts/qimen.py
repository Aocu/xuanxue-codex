#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""时家奇门（转盘·拆补法）排盘：定局、地盘三奇六仪、九星、八门、八神。

用法:
  python3 qimen.py --date 2026-11-27 --time 10:30
  python3 qimen.py --date 2026-11-27 --time 10:30 --json out.json

口径（须随回答声明）：
  - 时家奇门、转盘、拆补法定局；
  - 中五寄坤二（天禽随天芮，中宫不立门）；
  - 值使门按阳顺阴逆飞宫，其余门按八门环序转；
  - 八神阳顺阴逆按八宫环序排；
  - 仅复算盘面，不作吉凶断语。
"""
import argparse
import json

ZHI = list("子丑寅卯辰巳午未申酉戌亥")
GAN = list("甲乙丙丁戊己庚辛壬癸")
JIU_GONG_NAMES = {1: "坎", 2: "坤", 3: "震", 4: "巽", 5: "中", 6: "乾", 7: "兑", 8: "艮", 9: "离"}
RING = [1, 8, 3, 4, 9, 2, 7, 6]  # 顺时针八宫环（不含中五）
STAR = {1: "天蓬", 2: "天芮", 3: "天冲", 4: "天辅", 5: "天禽", 6: "天心", 7: "天柱", 8: "天任", 9: "天英"}
DOOR = {1: "休门", 2: "死门", 3: "伤门", 4: "杜门", 5: "", 6: "开门", 7: "惊门", 8: "生门", 9: "景门"}
SHEN = ["值符", "螣蛇", "太阴", "六合", "白虎", "玄武", "九地", "九天"]
YI_ORDER = ["戊", "己", "庚", "辛", "壬", "癸", "丁", "丙", "乙"]
YANG_TABLE = {
    "冬至": (1, 7, 4), "惊蛰": (1, 7, 4), "小寒": (2, 8, 5), "大寒": (3, 9, 6),
    "春分": (3, 9, 6), "立春": (8, 5, 2), "雨水": (9, 6, 3), "清明": (4, 1, 7),
    "立夏": (4, 1, 7), "谷雨": (5, 2, 8), "小满": (5, 2, 8), "芒种": (6, 3, 9),
}
YIN_TABLE = {
    "夏至": (9, 3, 6), "白露": (9, 3, 6), "小暑": (8, 2, 5), "大暑": (7, 1, 4),
    "秋分": (7, 1, 4), "立秋": (2, 5, 8), "处暑": (1, 4, 7), "寒露": (6, 9, 3),
    "立冬": (6, 9, 3), "霜降": (5, 8, 2), "小雪": (5, 8, 2), "大雪": (4, 7, 1),
}
XUNSHOU_YI = {0: "戊", 10: "己", 20: "庚", 30: "辛", 40: "壬", 50: "癸"}


def prev_jieqi(solar):
    jq = solar.getLunar().getPrevJieQi(True)
    return jq.getName(), jq.getSolar()


def prev_zhi(solar):
    """最近一个冬至或夏至 → 判阴阳遁。"""
    cur = solar
    for _ in range(30):
        jq = cur.getLunar().getPrevJieQi(True)
        n = jq.getName()
        if n in ("冬至", "夏至"):
            return n
        cur = jq.getSolar().next(-1)
    raise ValueError("未找到冬至/夏至")


def find_futou(day_idx):
    """最近符头（甲/己）的干支序号。"""
    mod = day_idx % 10
    if mod <= 5:
        return day_idx - mod
    return day_idx - (mod - 5)


def yuan_from_zhi(zhi_idx):
    if zhi_idx in (0, 6, 3, 9):
        return "上元"
    if zhi_idx in (2, 8, 5, 11):
        return "中元"
    return "下元"


def build(y, m, d, hh, mm):
    from lunar_python import Solar
    solar = Solar.fromYmdHms(y, m, d, hh, mm, 0)
    lunar = solar.getLunar()
    ec = lunar.getEightChar()
    day_gz = ec.getDay()
    hour_gz = ec.getTime()
    # 六十甲子序号：以干序与支序求
    idx = 0
    for i in range(60):
        if GAN[i % 10] == day_gz[0] and ZHI[i % 12] == day_gz[1]:
            idx = i
            break
    futou = find_futou(idx)
    yuan = yuan_from_zhi(futou % 12)
    jieqi, jieqi_solar = prev_jieqi(solar)
    zhi12 = prev_zhi(solar)
    yang = zhi12 == "冬至"
    table = YANG_TABLE if yang else YIN_TABLE
    if jieqi not in table:
        raise ValueError("节气 %s 不在定局表" % jieqi)
    jux = table[jieqi][{"上元": 0, "中元": 1, "下元": 2}[yuan]]

    # 地盘：阳遁顺布、阴遁逆布（按洛书宫序 1..9）
    dipan = {}
    pos = jux
    for i, yi in enumerate(YI_ORDER):
        dipan[pos] = yi
        pos = (pos % 9) + 1 if yang else ((pos - 2) % 9) + 1

    # 时干支与旬首
    hidx = 0
    for i in range(60):
        if GAN[i % 10] == hour_gz[0] and ZHI[i % 12] == hour_gz[1]:
            hidx = i
            break
    xun = hidx // 10 * 10
    xun_yi = XUNSHOU_YI[xun]
    xun_gong = [g for g, v in dipan.items() if v == xun_yi][0]
    xun_zhi_idx = xun % 12
    hour_zhi_idx = ZHI.index(hour_gz[1])
    step = (hour_zhi_idx - xun_zhi_idx) % 12

    # 值符星、值使门
    zhifu_star = STAR[xun_gong if xun_gong != 5 else 2]
    zhishi_door = DOOR[xun_gong if xun_gong != 5 else 2]
    # 值使落宫：阳顺阴逆飞宫
    zhi_shi_gong = xun_gong
    for _ in range(step):
        zhi_shi_gong = (zhi_shi_gong % 9) + 1 if yang else ((zhi_shi_gong - 2) % 9) + 1
    if zhi_shi_gong == 5:
        zhi_shi_gong = 2  # 寄坤

    # 时干宫（时干为甲时用旬首仪）
    shi_gan = hour_gz[0]
    target_yi = xun_yi if shi_gan == "甲" else shi_gan
    shi_gong = [g for g, v in dipan.items() if v == target_yi][0]
    if shi_gong == 5:
        shi_gong = 2

    # 天盘九星：值符加时干宫（环序旋转）
    star_pos = {}
    a = RING.index(xun_gong if xun_gong != 5 else 2)
    b = RING.index(shi_gong)
    shift = (b - a) % 8
    for g in RING:
        src = RING[(RING.index(g) - shift) % 8]
        star_pos[g] = STAR[src if src != 5 else 2]
    # 天禽寄坤随天芮：凡天芮所在宫，同标天禽
    for g in list(star_pos):
        if star_pos[g] == "天芮":
            star_pos[g] = "天芮·天禽"


    # 天盘干：地盘干随星转（值符宫之干随值符星到时干宫）
    tianpan_gan = {}
    for g in RING:
        src = RING[(RING.index(g) - shift) % 8]
        tianpan_gan[g] = dipan[src]

    # 中五宫干寄坤二：若中宫有干，坤二宫同标寄干
    if dipan.get(5):
        tianpan_gan[2] = (tianpan_gan.get(2, "") + "/寄" + dipan[5]) if tianpan_gan.get(2) else dipan[5]

    # 八门：值使门落宫，其余按环序
    door_pos = {}
    door_shift = (RING.index(zhi_shi_gong) - RING.index(xun_gong if xun_gong != 5 else 2)) % 8
    for g in RING:
        src = RING[(RING.index(g) - door_shift) % 8]
        door_pos[g] = DOOR[src]

    # 八神：值符落时干宫，阳顺阴逆
    shen_pos = {}
    start = RING.index(shi_gong)
    for k, name in enumerate(SHEN):
        gi = (start + k) % 8 if yang else (start - k) % 8
        shen_pos[RING[gi]] = name

    grid = []
    for g in range(1, 10):
        grid.append({
            "gong": g, "name": JIU_GONG_NAMES[g],
            "dipan": dipan.get(g, ""),
            "tianpan": tianpan_gan.get(g, ""),
            "star": star_pos.get(g, "天禽" if g == 5 else ""),
            "door": door_pos.get(g, ""),
            "shen": shen_pos.get(g, ""),
        })

    return {
        "input": "%04d-%02d-%02d %02d:%02d" % (y, m, d, hh, mm),
        "day_gz": day_gz, "hour_gz": hour_gz,
        "jieqi": jieqi, "jieqi_time": jieqi_solar.toYmdHms(),
        "yinyang": "阳遁" if yang else "阴遁", "ju": jux, "yuan": yuan,
        "futou": GAN[futou % 10] + ZHI[futou % 12],
        "xunshou": XUNSHOU_YI[xun] + "（" + hour_gz + "旬）",
        "zhifu": zhifu_star, "zhishi": zhishi_door,
        "zhishi_gong": zhi_shi_gong, "shi_gong": shi_gong,
        "grid": grid,
        "note": "拆补法·转盘·中五寄坤；盘面可复算，不作吉凶断语。",
    }


def render(r):
    L = []
    a = L.append
    a("═" * 46)
    a(" 时家奇门（转盘·拆补）  %s" % r["input"])
    a(" 日柱 %s  时柱 %s  节气 %s" % (r["day_gz"], r["hour_gz"], r["jieqi"]))
    a(" %s %d局（%s，符头 %s）  值符 %s  值使 %s" % (
        r["yinyang"], r["ju"], r["yuan"], r["futou"], r["zhifu"], r["zhishi"]))
    a(" 旬首 %s  时干宫 %s  值使落宫 %s" % (
        r["xunshou"], r["shi_gong"], r["zhishi_gong"]))
    a("─" * 46)
    cells = {c["gong"]: c for c in r["grid"]}
    layout = [[4, 9, 2], [3, 5, 7], [8, 1, 6]]
    for row in layout:
        a("  " + " | ".join("%s%s 地盘%s 天盘%s %s %s %s" % (
            cells[g]["name"], g, cells[g]["dipan"] or "-",
            cells[g]["tianpan"] or "-", cells[g]["star"] or "-",
            cells[g]["door"] or "-", cells[g]["shen"] or "-") for g in row))
    a("═" * 46)
    a(" 注：" + r["note"])
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description="时家奇门排盘")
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
