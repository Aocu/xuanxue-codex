import os, re, sys, markdown

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(SRC, "references")
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(
    os.environ.get("MINGLI_OUT", os.path.join(os.getcwd(), "mingli-out")), "index.html")

DOCS = [
    ("bazi.md", "八字", "四柱、藏干十神、旺衰与取用"),
    ("ziwei.md", "紫微斗数", "星曜、四化、三方四正、大限流年"),
    ("fengshui.md", "风水", "形势与理气、八宅、玄空飞星"),
    ("divination.md", "占筮", "六爻、梅花易数、择日"),
    ("classics.md", "典籍精读", "周易 · 道德经 · 庄子 · 传习录 · 阴符经 · 清静经"),
    ("sources.md", "文献与可信度", "源流、版本、分级、检索入口"),
    ("crosscheck.md", "交叉验证", "四源法、争议对照、结论分级"),
    ("boundaries.md", "边界", "能说什么、不能说什么"),
    ("workflow.md", "解盘工作流", "提问顺序、推演分工、措辞规范"),
    ("errata.md", "审校记录", "本次删改条目与依据"),
    ("shushu/index.md", "术数总览", "28 门：主修八门、辅修、不收录"),
]

md = markdown.Markdown(extensions=["tables", "fenced_code", "toc"])
parts, nav = [], []
for fn, title, sub in DOCS:
    p = os.path.join(REF, fn)
    if not os.path.exists(p):
        continue
    md.reset()
    body = md.convert(open(p, encoding="utf-8").read())
    body = re.sub(r"^\s*<h1[^>]*>.*?</h1>", "", body, count=1, flags=re.S).strip()
    parts.append('<section id="%s"><h1 class="dtitle">%s</h1><p class="dsub">%s</p>%s</section>'
                 % (fn[:-3], title, sub, body))
    nav.append('<a class="nv" href="#%s">%s<span>%s</span></a>' % (fn[:-3], title, sub))
CSS = """
:root{--ink:#1b1a17;--sub:#6d6759;--paper:#f7f4ec;--line:#ddd4c2;--gold:#9a7b3f}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);
 font:15px/1.85 -apple-system,"PingFang SC","Noto Serif SC",serif}
.wrap{max-width:760px;margin:0 auto;padding:22px 18px 120px}
.hero{padding:26px 0 20px;border-bottom:2px solid var(--ink);margin-bottom:8px}
.hero h1{font-size:25px;margin:0 0 6px;letter-spacing:.08em}
.hero p{margin:0;color:var(--sub);font-size:13px}
.nav{display:flex;flex-wrap:wrap;gap:8px;padding:14px 0;border-bottom:1px solid var(--line);margin-bottom:26px}
.nv{display:block;text-decoration:none;color:var(--ink);border:1px solid var(--line);
 border-radius:9px;padding:8px 11px;font-size:13.5px;background:#fffdf7}
.nv span{display:block;color:var(--sub);font-size:11px;margin-top:2px}
section{padding:18px 0 30px;border-bottom:1px dashed var(--line)}
.dtitle{font-size:20px;margin:0 0 4px}
.dsub{color:var(--sub);font-size:12.5px;margin:0 0 16px}
section h2{font-size:16.5px;margin:26px 0 8px;padding-left:9px;border-left:3px solid var(--gold)}
section h3{font-size:14.5px;margin:18px 0 6px;color:#3a352c}
p{margin:.55em 0}
blockquote{margin:12px 0;padding:10px 14px;background:#efe9db;border-left:3px solid var(--gold);
 color:#3d3a31;font-size:14px;border-radius:0 6px 6px 0}
code{background:#ece5d6;padding:1px 4px;border-radius:4px;font-size:13px}
table{width:100%;border-collapse:collapse;margin:12px 0;font-size:13px;background:#fffdf7}
th,td{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
th{background:#efe9db;font-weight:600}
ul,ol{padding-left:20px}
hr{border:0;border-top:1px solid var(--line);margin:18px 0}
.banner{display:block;text-decoration:none;color:var(--ink);background:#fffdf7;
 border:1px solid var(--line);border-left:4px solid #96382c;border-radius:8px;
 padding:11px 13px;margin:14px 0 6px}
.banner b{font-size:14.5px;letter-spacing:.06em;color:#96382c}
.banner span{display:block;color:var(--sub);font-size:11.5px;margin-top:3px;line-height:1.6}
.foot{color:var(--sub);font-size:12px;padding-top:20px}
"""

html = ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>命理 · 玄学 · 风水 知识库</title><style>%s</style></head><body>'
        '<div class="wrap"><div class="hero"><h1>命理 · 玄学 · 风水</h1>'
        '<p>可复现的排盘工具 + 古籍与现代注解的交叉验证知识库。盘面事实来自规则推演，'
        '解读属传统体系内的语言，不构成预测或专业意见。</p></div>'
        '<a class="banner" href="classics.html"><b>典籍对照本</b><span>周易 · 道德经 · 庄子 · 王阳明 · 阴符经 · 清静经 —— 左原文 / 右注解，双栏对照，含版本异文与交叉验证</span></a>'
        '<div class="nav">%s</div>%s'
        '<div class="foot">工具：scripts/xuan.py（八字/紫微/玄空/八宅/六爻/梅花/黄历）· '
        'references/*.md 为本页正文来源。</div></div></body></html>'
        % (CSS, "".join(nav), "".join(parts)))

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8").write(html)
print("written: %s %d bytes, %d docs" % (OUT, len(html.encode()), len(parts)))
