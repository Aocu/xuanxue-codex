#!/usr/bin/env python3
"""生成可视化命理报告（HTML，可直接在 minis 内置浏览器打开）。

用法：
  python3 report.py --bazi /tmp/b.json --ziwei /tmp/z.json --out ./mingli-out/report.html \
      --name "某某" --note "1990-05-20 10:30 男 北京"
只传其中一个也可以。
"""
import argparse
import json
import html

WX_COLOR = {"木": "#2f7d4f", "火": "#c1442e", "土": "#a8792b", "金": "#8c8c94", "水": "#2b5f8c"}
CSS = """
:root{--bg:#f6f3ec;--ink:#22201c;--sub:#6b6659;--line:#ddd6c6;--card:#fffdf8}
*{box-sizing:border-box}
body{margin:0;padding:28px 18px 60px;background:var(--bg);color:var(--ink);
 font:15px/1.75 "Noto Serif SC",Songti SC,serif}
.wrap{max-width:1000px;margin:0 auto}
h1{font-size:26px;margin:0 0 6px;letter-spacing:.06em}
h2{font-size:19px;margin:38px 0 12px;padding-left:10px;border-left:4px solid #a8792b}
h3{font-size:15px;margin:22px 0 8px;color:var(--sub);letter-spacing:.08em}
.meta{color:var(--sub);font-size:13px;margin-bottom:22px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 20px;margin:14px 0}
table{width:100%;border-collapse:collapse;font-size:14px}
th,td{border-bottom:1px solid var(--line);padding:7px 6px;text-align:center;word-break:break-word}
td{white-space:nowrap;font-size:13px}
td{white-space:normal}
table{table-layout:fixed}
th{color:var(--sub);font-weight:400;font-size:12.5px;letter-spacing:.06em}
td.k{color:var(--sub);font-size:12.5px;text-align:left;width:88px}
.gz{font-size:26px;line-height:1.25;letter-spacing:.1em}
.wx{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:5px;vertical-align:1px}
.bar{height:9px;border-radius:6px;background:#eee;overflow:hidden}
.bar>i{display:block;height:100%}
.zwp{display:grid;grid-template-columns:repeat(4,1fr);grid-template-rows:repeat(4,auto);gap:7px}
.zwp .pctr{line-height:1.9;background:#f3eee2;border:1px dashed #cbbd9a;border-radius:10px;padding:14px;text-align:center;display:flex;flex-direction:column;justify-content:center}
.zw .p{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:9px;min-height:118px;font-size:12.5px}
.zw .p.ming{border-color:#a8792b;box-shadow:0 0 0 2px #f0e0b8 inset}
.zw .p b{display:block;font-size:13px;margin-bottom:3px}
.zw .p .st{display:inline-block;white-space:nowrap;margin:1px 1px;font-size:11.5px}
.zw .p .s{color:#22201c}
.zw .p .m{color:#8c8c94}
.tag{display:inline-block;font-size:11.5px;border:1px solid var(--line);border-radius:999px;padding:1px 8px;margin:2px 4px 2px 0;color:var(--sub)}
.note{font-size:12.5px;color:var(--sub);border-top:1px dashed var(--line);margin-top:26px;padding-top:12px}
"""


def e(x):
    return html.escape(str(x))


def bazi_section(d):
    ps = d["pillars"]
    out = ['<h2>一、八字四柱</h2>']
    inp = d.get("input", {})
    out.append('<div class="meta">%s ｜ 真太阳时 %s ｜ 农历 %s ｜ 生肖%s</div>' % (
        e(inp.get("birth", "")), e(inp.get("true_solar_time", "")),
        e(d["lunar"]["date"]), e(d["lunar"]["shengxiao"])))
    rows = [
        ("天干", [p["gan"] for p in ps], "gz"),
        ("地支", [p["zhi"] for p in ps], "gz"),
        ("干十神", [p["shishen_gan"] for p in ps], ""),
        ("支十神", ["·".join(p["shishen_zhi"]) for p in ps], ""),
        ("藏干", ["".join(p["canggan"]) for p in ps], ""),
        ("纳音", [p["nayin"] for p in ps], ""),
        ("星运", [p["dishi"] for p in ps], ""),
        ("空亡", [p["xunkong"] for p in ps], ""),
    ]
    t = ['<div class="card"><table><tr><th></th>' +
         "".join('<th>%s</th>' % e(p["label"]) for p in ps) + "</tr>"]
    for label, vals, cls in rows:
        t.append('<tr><td class="k">%s</td>' % label +
                 "".join('<td class="%s">%s</td>' % (cls, e(v)) for v in vals) + "</tr>")
    t.append("</table></div>")
    out += t

    wp = d.get("wuxing_power") or {}
    if wp:
        out.append('<h3>五行能量占比（权重计数，非断语）</h3><div class="card">')
        for k in ["木", "火", "土", "金", "水"]:
            v = wp.get(k, 0)
            out.append('<div style="display:flex;align-items:center;gap:10px;margin:7px 0">'
                       '<span style="width:34px"><span class="wx" style="background:%s"></span>%s</span>'
                       '<div class="bar" style="flex:1"><i style="width:%s%%;background:%s"></i></div>'
                       '<span style="width:54px;text-align:right;color:#6b6659;font-size:12.5px">%s%%</span></div>'
                       % (WX_COLOR[k], k, min(100, v), WX_COLOR[k], v))
        out.append("</div>")

    st = d.get("strength") or {}
    if st:
        out.append('<div class="card"><h3 style="margin-top:0">旺衰与用神提示</h3>')
        for k, v in st.items():
            out.append('<div>· %s：%s</div>' % (e(k), e(v)))
        for v in (d.get("yongshen_hint") or []):
            out.append('<div>· %s</div>' % e(v))
        out.append("</div>")

    sc = d.get("shishen_count") or {}
    if sc:
        out.append('<div class="card"><h3 style="margin-top:0">十神分布</h3><div>' +
                   "".join('<span class="tag">%s %s</span>' % (e(k), e(v)) for k, v in sc.items()) + "</div></div>")
    ss = d.get("shensha") or {}
    if ss:
        out.append('<div class="card"><h3 style="margin-top:0">神煞</h3><div>' +
                   "".join('<span class="tag">%s：%s</span>' % (e(k), e("、".join(v.get("hits", [])) if isinstance(v, dict) else v)) for k, v in ss.items()) +
                   "</div><div class=\"note\" style=\"border:0;margin-top:10px;padding:0\">神煞只作辅助，不单独定吉凶。</div></div>")

    yun = d.get("yun") or {}
    dy = yun.get("dayun") or []
    if dy:
        out.append('<h3>大运</h3><div class="card"><div style="color:#6b6659;font-size:12.5px;margin-bottom:8px">%s</div><table><tr>'
                   '<th>序</th><th>干支</th><th>起止年</th><th>年龄</th><th>十神</th></tr>' % e((yun.get("start") or {}).get("text", "")))
        for x in dy[:8]:
            out.append('<tr><td>%s</td><td class="gz" style="font-size:19px">%s</td><td>%s-%s</td><td>%s</td><td>%s</td></tr>'
                       % (e(x.get("index", "")), e(x.get("ganzhi", "")), e(x.get("start_year", "")),
                          e(x.get("end_year", "")), e("%s-%s岁" % (x.get("start_age", ""), x.get("end_age", ""))),
                          e(x.get("shishen_gan", ""))))
        out.append("</table></div>")
    return "\n".join(out)


def ziwei_section(z):
    out = ['<h2>二、紫微斗数命盘</h2>']
    out.append('<div class="meta">%s ｜ %s ｜ 五行局 %s ｜ 命主 %s ｜ 身主 %s ｜ 命宫 %s ｜ 身宫 %s</div>' % (
        e(z.get("solarDate")), e(z.get("chineseDate")), e(z.get("fiveElementsClass")),
        e(z.get("soul")), e(z.get("body")),
        e(z.get("earthlyBranchOfSoulPalace")), e(z.get("earthlyBranchOfBodyPalace"))))

    def stars(arr):
        res = []
        for s in arr:
            cls = "s" if s.get("brightness") in ("庙", "旺", "得", "利") else "m"
            mut = '<span style="color:#c1442e">%s</span>' % e(s["mutagen"]) if s.get("mutagen") else ""
            res.append('<span class="%s st">%s%s%s</span>' % (cls, e(s["name"]),
                                                       "(" + e(s["brightness"]) + ")" if s.get("brightness") else "", mut))
        return " ".join(res) or "—"

    P = {p["name"]: p for p in z["palaces"]}
    cell = {p["earthlyBranch"]: p for p in z["palaces"]}
    # 传统方盘：外圈十二宫，中心放盘面信息
    pos = {"巳": (1, 1), "午": (1, 2), "未": (1, 3), "申": (1, 4),
           "辰": (2, 1), "酉": (2, 4),
           "卯": (3, 1), "戌": (3, 4),
           "寅": (4, 1), "丑": (4, 2), "子": (4, 3), "亥": (4, 4)}
    out.append('<div class="zwp">')
    for br, (r, c) in pos.items():
        p = cell.get(br)
        if not p:
            continue
        cls = "p ming" if p["name"] == "命宫" else "p"
        rng = p.get("decadal", {}).get("range") if isinstance(p.get("decadal"), dict) else None
        out.append('<div class="%s" style="grid-row:%d;grid-column:%d">'
                   '<b>%s%s <span style="color:#8c8c94;font-size:11.5px">%s</span></b>'
                   '<div class="s">%s</div><div class="m" style="margin-top:4px">%s</div>'
                   '<div style="color:#8c8c94;font-size:11px;margin-top:5px">%s</div></div>'
                   % (cls, r, c, e(p["heavenlyStem"]), e(br), e(p["name"]),
                      stars(p.get("majorStars", [])), stars(p.get("minorStars", [])),
                      e("%s-%s" % tuple(rng)) if rng else ""))
    out.append('<div class="pctr" style="grid-row:2/4;grid-column:2/4">'
               '<div style="font-size:15px;letter-spacing:.1em">%s</div>'
               '<div style="font-size:12.5px;color:#6b6659;line-height:2;margin-top:8px">'
               '五行局 %s<br>命主 %s ｜ 身主 %s<br>命宫 %s ｜ 身宫 %s<br>%s</div></div>'
               % (e(z.get("chineseDate", "")), e(z.get("fiveElementsClass", "")), e(z.get("soul", "")),
                  e(z.get("body", "")), e(z.get("earthlyBranchOfSoulPalace", "")),
                  e(z.get("earthlyBranchOfBodyPalace", "")), e(z.get("lunarDate", ""))))
    out.append("</div>")
    tri = [P.get("命宫"), P.get("财帛"), P.get("官禄"), P.get("迁移")]
    out.append('<div class="card"><h3 style="margin-top:0">三方四正</h3>')
    for p in tri:
        if p:
            out.append('<div>· <b>%s</b>（%s%s）%s</div>' % (e(p["name"]), e(p["heavenlyStem"]),
                        e(p["earthlyBranch"]), stars(p.get("majorStars", []))))
    out.append("</div>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bazi")
    ap.add_argument("--ziwei")
    ap.add_argument("--out", required=True)
    ap.add_argument("--name", default="命盘报告")
    ap.add_argument("--note", default="")
    a = ap.parse_args()

    body = []
    if a.bazi:
        body.append(bazi_section(json.load(open(a.bazi, encoding="utf-8"))))
    if a.ziwei:
        body.append(ziwei_section(json.load(open(a.ziwei, encoding="utf-8"))))
    body.append('<div class="note">本报告由脚本按固定规则生成，盘面事实可复现；'
                '解读属传统体系内的语言，不构成对未来的预测，也不替代医疗、法律、金融等专业意见。'
                '同一命盘不同流派结论可能相反，这源于体系允许多解。</div>')

    doc = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title><style>%s.zwp .pctr .gz{white-space:nowrap}
</style></head><body><div class="wrap">
<h1>%s</h1><div class="meta">%s</div>
%s
</div></body></html>""" % (e(a.name), CSS, e(a.name), e(a.note), "\n".join(body))
    open(a.out, "w", encoding="utf-8").write(doc)
    print("written:", a.out, len(doc), "bytes")


if __name__ == "__main__":
    main()
