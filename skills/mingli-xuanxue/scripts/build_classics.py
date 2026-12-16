#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 references/classics.md 渲染成双栏对照本（古籍原文 / 现代注解）单页 HTML。"""

import html
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "references", "classics.md")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.environ.get("MINGLI_OUT", os.path.join(os.getcwd(), "mingli-out")), "classics.html")


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t, flags=re.S)
    t = t.replace("**", "")
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return t


def blocks(text):
    """通用段落渲染：空行分段，- 开头成列表。"""
    out = []
    for chunk in re.split(r"\n\s*\n", text.strip()):
        lines = [l.strip() for l in chunk.strip().split("\n") if l.strip()]
        if not lines:
            continue
        if all(l.startswith("- ") for l in lines):
            out.append("<ul>" + "".join(f"<li>{inline(l[2:])}</li>" for l in lines) + "</ul>")
        else:
            out.append("<p>" + "<br>".join(inline(l) for l in lines) + "</p>")
    return "\n".join(out)


def render_pairs(text):
    """把【原文】【白话】【现代解读/应用】三连切成对照卡。"""
    text = text.replace("**【原文】**", "【原文】").replace("**【白话】**", "【白话】")
    text = re.sub(r"\*\*【现代解读([^】]*)】\*\*", r"【现代解读\1】", text)
    parts = re.split(r"(?=【原文】)", text)
    cards = []
    for p in parts:
        p = p.strip()
        if not p.startswith("【原文】"):
            continue
        m = re.search(r"【白话】", p)
        if not m:
            continue
        src = p[len("【原文】"):m.start()].strip().strip("*").strip()
        rest = p[m.end():]
        m2 = re.search(r"【现代解读[^】]*】", rest)
        if m2:
            vern = rest[:m2.start()].strip()
            note = rest[m2.end():].strip()
        else:
            vern, note = rest.strip(), ""
        cards.append(
            '<article class="pair">'
            '<div class="src"><span class="tag">古籍原文</span>'
            f'<div class="classic">{inline(src).replace(chr(10), "<br>")}</div></div>'
            '<div class="mod"><span class="tag alt">白话</span>'
            f'<div class="vern">{inline(vern)}</div>'
            + (f'<div class="note"><span class="tag alt2">现代注解</span>{inline(note)}</div>' if note else "")
            + "</div></article>"
        )
    return "\n".join(cards), len(cards)


def parse(md):
    chapters, cur, sec, buf = [], None, None, []

    def flush():
        nonlocal sec, buf
        if cur is not None and sec is not None:
            cur["sections"].append({"title": sec, "body": "\n".join(buf).strip()})
        sec, buf = None, []

    for line in md.split("\n"):
        if line.startswith("## "):
            flush()
            if cur:
                chapters.append(cur)
            cur = {"title": line[3:].strip(), "sections": []}
        elif line.startswith("### "):
            flush()
            sec = line[4:].strip()
        elif cur is not None:
            if sec is None:
                continue
            buf.append(line)
    flush()
    if cur:
        chapters.append(cur)
    return chapters


def build(chapters):
    nav, toc, body = [], [], []
    total = 0
    for i, ch in enumerate(chapters):
        cid = f"ch{i}"
        if ch["title"] != "版本与引用说明":
            nav.append(f'<a href="#{cid}" class="navlink">{html.escape(ch["title"])}</a>')
        toc.append(f'<div class="toc-ch"><a href="#{cid}">{html.escape(ch["title"])}</a><div class="toc-sub">'
                   + "".join(f'<a href="#{cid}s{j}">{html.escape(s["title"])}</a>'
                             for j, s in enumerate(ch["sections"]))
                   + "</div></div>")
        buf = [f'<section class="chapter" id="{cid}">',
               f'<div class="chapter-head"><span class="chnum">{i + 1:02d}</span>'
               f'<h2>{html.escape(ch["title"])}</h2></div>']
        for j, s in enumerate(ch["sections"]):
            sid = f"{cid}s{j}"
            t = s["title"]
            buf.append(f'<div class="sec" id="{sid}"><h3>{html.escape(t)}</h3>')
            if t == "原文精读":
                cards, n = render_pairs(s["body"])
                total += n
                buf.append(f'<div class="pairs" data-count="{n}">{cards}</div>')
            elif t == "交叉验证":
                buf.append('<div class="cv">' + blocks(s["body"]) + "</div>")
            elif t == "与其他五部的关系":
                buf.append('<div class="rel">' + blocks(s["body"]) + "</div>")
            else:
                buf.append('<div class="prose">' + blocks(s["body"]) + "</div>")
            buf.append("</div>")
        buf.append("</section>")
        body.append("\n".join(buf))
    return "\n".join(nav), "\n".join(toc), "\n".join(body), total


CSS = """
:root{--paper:#f7f2e7;--paper2:#fdfaf3;--ink:#2a2521;--ink2:#5b5248;--line:#ddd2bd;
--red:#96382c;--red-soft:#b8543f;--jade:#3d6a5f;--gold:#a8894f;}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);
font-family:"Songti SC","Noto Serif CJK SC","Source Han Serif SC",Georgia,serif;
line-height:1.85;-webkit-text-size-adjust:100%}
body::before{content:"";position:fixed;inset:0;pointer-events:none;opacity:.5;
background:radial-gradient(circle at 18% 8%,rgba(255,255,255,.6),transparent 45%),
radial-gradient(circle at 85% 92%,rgba(180,150,95,.10),transparent 50%)}
a{color:var(--red);text-decoration:none}
header.top{position:relative;padding:38px 24px 26px;border-bottom:1px solid var(--line);
background:linear-gradient(180deg,#fbf7ee,#f5efe2)}
header.top .wrap{max-width:1120px;margin:0 auto}
.kicker{font-size:12px;letter-spacing:.34em;color:var(--gold);text-transform:uppercase}
h1{margin:.28em 0 .18em;font-size:clamp(26px,5.2vw,42px);font-weight:600;letter-spacing:.04em}
.sub{color:var(--ink2);font-size:clamp(13px,3.3vw,15px);max-width:44em;margin:0}
.meta{margin-top:16px;display:flex;flex-wrap:wrap;gap:8px}
.pill{font-size:12px;border:1px solid var(--line);border-radius:999px;padding:3px 11px;
color:var(--ink2);background:rgba(255,255,255,.55);letter-spacing:.08em}
nav.bar{position:sticky;top:0;z-index:30;background:rgba(247,242,231,.95);
backdrop-filter:blur(8px);border-bottom:1px solid var(--line);overflow-x:auto}
nav.bar .in{max-width:1120px;margin:0 auto;display:flex;gap:2px;padding:0 8px;white-space:nowrap}
nav.bar a{display:block;padding:12px 7px;font-size:12px;color:var(--ink2);border-bottom:2px solid transparent}
nav.bar a:hover{color:var(--red)}
nav.bar a.on{color:var(--red);border-bottom-color:var(--red)}
.tools{position:sticky;top:45px;z-index:25;background:rgba(247,242,231,.985);border-bottom:1px solid var(--line)}
.tools .in{max-width:1120px;margin:0 auto;display:flex;gap:10px;align-items:center;padding:9px 14px;flex-wrap:wrap}
.seg{display:flex;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#fff}
.seg button{border:0;background:transparent;padding:6px 12px;font:inherit;font-size:13px;
color:var(--ink2);cursor:pointer}
.seg button.on{background:var(--red);color:#fff}
.search{flex:1;min-width:130px;max-width:280px;border:1px solid var(--line);border-radius:8px;
padding:6px 11px;font:inherit;font-size:13px;background:#fff;color:var(--ink)}
.hit{font-size:12px;color:var(--ink2)}
main{max-width:1120px;margin:0 auto;padding:0 14px 60px;display:grid;
grid-template-columns:minmax(0,1fr);gap:0}
@media(min-width:1000px){main{grid-template-columns:220px minmax(0,1fr);gap:34px;padding-right:24px}}
aside{display:none;padding-top:30px;position:sticky;top:96px;align-self:start;max-height:calc(100vh - 110px);overflow:auto}
@media(min-width:1000px){aside{display:block}}
.toc-ch{margin-bottom:16px}
.toc-ch>a{font-size:15px;font-weight:600;color:var(--ink)}
.toc-sub{display:flex;flex-direction:column;border-left:1px solid var(--line);margin:6px 0 0 2px}
.toc-sub a{font-size:12.5px;padding:2px 0 2px 12px;color:var(--ink2)}
.toc-sub a:hover{color:var(--red)}
section.chapter{padding-top:34px;scroll-margin-top:100px}
.chapter-head{display:flex;align-items:baseline;gap:12px;border-bottom:2px solid var(--ink);
padding-bottom:8px;margin-bottom:6px}
.chnum{font-family:ui-monospace,monospace;font-size:12px;color:var(--gold);letter-spacing:.1em}
h2{margin:0;font-size:clamp(21px,4.4vw,28px);font-weight:600;letter-spacing:.06em}
h3{font-size:15px;letter-spacing:.18em;color:var(--jade);margin:26px 0 10px;font-weight:600}
h3::before{content:"·";margin-right:7px;color:var(--gold)}
.prose,.cv,.rel{font-size:15px;color:#3a332c}
.prose p,.cv p,.rel p{margin:0 0 1em}
.prose ul,.rel ul{margin:0 0 1em;padding-left:1.3em}
.prose li,.rel li{margin:.25em 0}
code{font-family:ui-monospace,monospace;font-size:12px;background:#efe6d4;padding:1px 5px;border-radius:3px;word-break:break-all}
.pairs{display:flex;flex-direction:column;gap:16px;margin-top:12px}
.pair{display:grid;grid-template-columns:minmax(0,1fr);gap:0;border:1px solid var(--line);
border-radius:12px;overflow:hidden;background:var(--paper2);box-shadow:0 1px 0 rgba(120,95,60,.06)}
@media(min-width:760px){.pair{grid-template-columns:minmax(0,0.86fr) minmax(0,1fr)}}
.src{background:#f4ecdb;border-bottom:1px solid var(--line);padding:16px 17px}
@media(min-width:760px){.src{border-bottom:0;border-right:1px solid var(--line)}}
.tag{display:inline-block;font-size:10.5px;letter-spacing:.22em;color:var(--red);
border:1px solid rgba(150,56,44,.35);border-radius:3px;padding:1px 7px;margin-bottom:9px}
.tag.alt{color:var(--jade);border-color:rgba(61,106,95,.35)}
.tag.alt2{color:var(--gold);border-color:rgba(168,137,79,.4);margin-top:14px;display:block;width:max-content}
.classic{font-size:15.5px;line-height:2.05;letter-spacing:.03em;color:#332c25}
.vern{font-size:14px;color:#4b4238;line-height:1.85}
.note{font-size:14px;color:#3c4a45;line-height:1.85}
.mod{padding:16px 17px}
.cv{background:#fbf6ea;border-left:3px solid var(--gold);border-radius:0 10px 10px 0;padding:14px 16px}
.cv p:last-child{margin-bottom:0}
.cv strong{color:var(--red)}
.rel{background:#f3f6f3;border-left:3px solid var(--jade);border-radius:0 10px 10px 0;padding:14px 16px}
.rel p:last-child{margin-bottom:0}
body.mode-src .mod{display:none}
body.mode-src .pair{grid-template-columns:minmax(0,1fr)}
body.mode-src .src{border-right:0}
body.mode-mod .src{display:none}
body.mode-mod .pair{grid-template-columns:minmax(0,1fr)}
body.mode-mod .src{border-right:0}
.hidden{display:none!important}
footer{max-width:1120px;margin:0 auto;padding:26px 16px 60px;border-top:1px solid var(--line);
color:var(--ink2);font-size:12.5px}
.back{position:fixed;right:14px;bottom:18px;z-index:40;opacity:0;visibility:hidden;transition:.25s;background:var(--red);color:#fff;
border-radius:999px;padding:9px 14px;font-size:12px;box-shadow:0 4px 14px rgba(0,0,0,.18)}
.back.show{opacity:1;visibility:visible}
@media print{nav.bar,.tools,aside,.back{display:none}main{display:block}}
"""

JS = """
const links=[...document.querySelectorAll('nav.bar a')];
const secs=[...document.querySelectorAll('section.chapter')];
const io=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){
links.forEach(a=>a.classList.toggle('on',a.getAttribute('href')==='#'+e.target.id));}})},
{rootMargin:'-45% 0px -50% 0px'});
secs.forEach(s=>io.observe(s));
document.querySelectorAll('.seg button').forEach(b=>b.onclick=()=>{
document.querySelectorAll('.seg button').forEach(x=>x.classList.remove('on'));
b.classList.add('on');document.body.className='mode-'+b.dataset.m;});
const q=document.getElementById('q'),hit=document.getElementById('hit');
q.addEventListener('input',()=>{const v=q.value.trim();let n=0;
document.querySelectorAll('.pair').forEach(p=>{const ok=!v||p.textContent.includes(v);
p.classList.toggle('hidden',!ok);if(ok)n++;});
hit.textContent=v?('命中 '+n+' 组'):'';});
const bk=document.querySelector('.back');
addEventListener('scroll',()=>bk.classList.toggle('show',scrollY>700),{passive:true});
"""


def main():
    md = open(SRC, encoding="utf-8").read()
    chapters = parse(md)
    nav, toc, body, total = build(chapters)
    doc = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>典籍精读 · 古籍原文与现代注解对照</title>
<style>{CSS}</style></head><body>
<header class="top"><div class="wrap">
<div class="kicker">Classics · Text &amp; Commentary</div>
<h1>典籍精读</h1>
<p class="sub">周易 · 道德经 · 庄子 · 王阳明心学 · 阴符经 · 清静经。左栏为古籍原文，右栏为白话与注解；每章末列"交叉验证"，标出古义与后世通行解释之间的裂缝。</p>
<div class="meta"><span class="pill">6 部典籍</span><span class="pill">{total} 组原文对照</span>
<span class="pill">帛书 / 郭店 / 王弼本异文标注</span><span class="pill">只作文本诠释，不作断语</span></div>
</div></header>
<nav class="bar"><div class="in">{nav}</div></nav>
<div class="tools"><div class="in">
<div class="seg"><button data-m="both" class="on">对照</button><button data-m="src">只看原文</button><button data-m="mod">只看注解</button></div>
<input id="q" class="search" placeholder="搜索原文或注解…">
<span class="hit" id="hit"></span>
</div></div>
<main><aside>{toc}</aside><div>{body}</div></main>
<footer>原文据中華古詩文古書籍網、古文島、王陽明 wiki 等页面转录并逐字比对（详见文末《版本与引用说明》）；清静经据通行本，未与《道藏》影印本对校。异文一律标注，不作补写。本页只作文本与思想史诠释，不用于占断吉凶。</footer>
<a class="back" href="#">↑ 顶部</a>
<script>{JS}</script></body></html>"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write(doc)
    print(f"ok: {OUT}  chapters={len(chapters)} pairs={total} bytes={len(doc)}")


if __name__ == "__main__":
    main()
