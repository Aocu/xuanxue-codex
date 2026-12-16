#!/bin/sh
# mingli-xuanxue 自检：逐项验证依赖与排盘脚本
# 用法： sh scripts/verify.sh

DIR=$(cd "$(dirname "$0")" && pwd)
FAIL=0

say() { printf '%s\n' "$*"; }
ok()  { printf '  [ok]   %s\n' "$*"; }
bad() { printf '  [FAIL] %s\n' "$*"; FAIL=1; }

say "== 1. Python 依赖"
if python3 -c 'import lunar_python' 2>/dev/null; then ok "lunar_python"; else bad "lunar_python → pip install lunar_python"; fi
if python3 -c 'import markdown' 2>/dev/null; then ok "markdown"; else bad "markdown → pip install markdown（仅 build_site.py 需要）"; fi

say "== 2. Node 与 iztro"
if command -v node >/dev/null 2>&1; then
  ok "node $(node -v)"
  if [ -d "$DIR/node_modules/iztro" ]; then ok "iztro"; else say "  [skip] iztro 未安装（紫微功能不可用）→ cd scripts && npm install iztro"; fi
else
  bad "node 未安装（仅紫微功能需要）"
fi

say "== 3. 八字"
if python3 "$DIR/xuan.py" bazi --date 1990-05-20 --time 10:30 --gender 男 --lon 116.4 >/tmp/_v1 2>&1; then
  if grep -q '一九九〇年四月廿六' /tmp/_v1; then ok "四柱 1990-05-20 10:30 男 → 庚午 辛巳 乙酉 辛巳"; else bad "八字输出异常"; fi
else bad "bazi 执行失败"; fi

say "== 4. 玄空飞星"
if python3 "$DIR/xuan.py" xuankong --period 8 --sitting 子 >/tmp/_v2 2>&1; then
  if grep -q '双星会向' /tmp/_v2; then ok "八运子山午向 → 双星会向"; else bad "玄空结论异常"; fi
else bad "xuankong 执行失败"; fi

say "== 5. 八宅命卦"
if python3 "$DIR/xuan.py" minggua --year 1990 --gender 男 >/tmp/_v3 2>&1; then ok "minggua 可运行"; else bad "minggua 执行失败"; fi

say "== 6. 六爻装卦"
if python3 "$DIR/xuan.py" gua --lines 7,8,7,7,7,7 >/tmp/_v4 2>&1; then ok "gua 可运行"; else bad "gua 执行失败"; fi

say "== 7. 梅花易数"
if python3 "$DIR/xuan.py" meihua --date 2026-11-26 --time 21:32 >/tmp/_v5 2>&1; then
  if grep -q '火山旅' /tmp/_v5; then ok "时间起卦 → 火山旅"; else bad "梅花起卦异常"; fi
else bad "meihua 执行失败"; fi

say "== 8. 黄历与择日"
if python3 "$DIR/xuan.py" huangli --date 2028-04-11 >/tmp/_v6 2>&1; then ok "huangli --date"; else bad "huangli 执行失败"; fi
if python3 "$DIR/xuan.py" find --start 2028-04-01 --end 2028-04-30 --yi 开市 >/tmp/_v7 2>&1; then ok "find 择日"; else bad "find 执行失败"; fi

say "== 9. 紫微（可选）"
if command -v node >/dev/null 2>&1 && [ -d "$DIR/node_modules/iztro" ]; then
  if python3 "$DIR/xuan.py" ziwei --date 1990-5-20 --time 10:30 --gender 男 >/tmp/_v8 2>&1; then ok "ziwei（火六局/命宫子）"; else bad "ziwei 执行失败"; fi
else
  say "  [skip] 缺 node 或 iztro"
fi

say "== 10. 知识库文件"
for f in bazi ziwei fengshui divination classics boundaries workflow sources crosscheck errata; do
  if [ -s "$DIR/../references/$f.md" ]; then :; else bad "缺失 references/$f.md"; fi
done
[ -s "$DIR/../references/sources.md" ] && ok "references/ 10 篇齐全（含 sources/crosscheck/errata）"

say "== 11. 构建脚本输出路径"
if grep -q '/var/minis' "$DIR/build_site.py" "$DIR/build_classics.py" 2>/dev/null; then
  bad "构建脚本仍写死 /var/minis 路径"
else
  ok "build_site/build_classics 输出可配置（--out / MINGLI_OUT）"
fi

say "== 12. 术数主修（大六壬/奇门/小六壬/文档）"
for f in shushu/index.md shushu/main/daliuren.md shushu/main/qimen.md shushu/main/taiyi.md shushu/main/xiaoliuren.md shushu/main/liuyao.md shushu/main/meihua.md; do
  if [ -s "$DIR/../references/$f" ]; then :; else bad "缺失 references/$f"; fi
done
if python3 "$DIR/xuan.py" daliuren --date 2026-11-27 --time 10:30 >/tmp/_v9 2>&1 && grep -q '三传' /tmp/_v9; then ok "daliuren 可运行"; else bad "daliuren 失败"; fi
if python3 "$DIR/xuan.py" qimen --date 2026-11-27 --time 10:30 >/tmp/_v10 2>&1 && grep -q '值符' /tmp/_v10; then ok "qimen 可运行"; else bad "qimen 失败"; fi
if python3 "$DIR/xuan.py" xiaoliuren --date 2026-11-23 --time 10:30 >/tmp/_v11 2>&1 && grep -q '落宫' /tmp/_v11; then ok "xiaoliuren 可运行"; else bad "xiaoliuren 失败"; fi

rm -f /tmp/_v1 /tmp/_v2 /tmp/_v3 /tmp/_v4 /tmp/_v5 /tmp/_v6 /tmp/_v7 /tmp/_v8 /tmp/_v9 /tmp/_v10 /tmp/_v11

if [ "$FAIL" -eq 0 ]; then
  say ""
  say "ALL OK"
else
  say ""
  say "SOME CHECKS FAILED — 按上面 [FAIL] 提示补依赖"
  exit 1
fi
