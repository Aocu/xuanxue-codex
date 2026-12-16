---
name: mingli-xuanxue
description: 中国传统命理/玄学/风水知识库与可执行排盘工具：八字四柱（真太阳时、藏干十神、纳音、神煞、五行占比、大运流年）、紫微斗数（iztro，三方四正、四化、大限）、玄空飞星（三元九运、二十四山、运/山/向盘）、八宅命卦、六爻装卦与梅花易数、大六壬、奇门遁甲、太乙神数、小六壬、术数门类总览（主修/辅修分级）、黄历择日；典籍精读（周易、道德经、庄子、王阳明、阴符经、清静经）与文献源流分级、多源交叉验证。用户说「帮我排个八字」「看看我的命盘」「算一下紫微」「这房子风水怎么样」「起个卦」「今天宜忌」「周易/道德经XX章什么意思」「这个说法靠谱吗/网上说…对不对」「玄空飞星怎么排」「排个大六壬」「起个奇门局」「小六壬怎么算」「术数有哪些」「六爻怎么装卦」时用。
---

# 命理 · 玄学 · 风水知识库

## 目录结构

```
INSTALL.md         安装与依赖说明（新环境先读这个）
scripts/verify.sh  自检：逐项验证依赖与排盘脚本，全过打印 ALL OK
scripts/pack.py    打包技能为可分发 zip（--out 指定路径）
scripts/           可执行排盘工具（已验证可跑）
  xuan.py          统一入口：yun|bazi|ziwei|xuankong|minggua|bazhai|shan|gua|meihua|huangli|find
  core.py          干支/五行/十神/藏干/纳音/八卦/二十四山等常量表
  bazi.py          四柱 + 十神 + 神煞 + 五行占比 + 大运 + 旺衰粗评（lunar_python）
  ziwei.mjs        紫微斗数（iztro，node 运行）
  fengshui.py      玄空飞星、八宅命卦与宅卦、三元九运、度数→山
  gua.py           六爻（八宫/世应/纳甲/六亲/六神）与梅花时间起卦
  huangli.py       黄历（建除/宿/值神/冲煞/彭祖百忌/宜忌）与择日筛选
references/        知识库（每篇含「传统说法→现实解释→可执行建议」）
  bazi.md          八字：四柱、藏干十神、旺衰、格局用神、大运流年、胎元命宫身宫、误区
  ziwei.md         紫微：星曜、四化、三方四正、大限流年、读盘顺序、版本源流
  fengshui.md      风水：形势 vs 理气、阳宅三要、八宅、玄空飞星、罗盘、红线
  divination.md    占筮：大衍/金钱卦、六爻装卦、梅花体用、择日、断卦方法论
  classics.md      典籍精读：周易/道德经/庄子/王阳明/阴符经/清静经（逐条标校对程度）
  sources.md       文献源流与四级可信度、分领域书目、检索入口、网文特征
  crosscheck.md    交叉验证规程：四源法、争议对照表、结论分级、回答模板
  errata.md        审校记录：删改条目与依据
  shushu/index.md  术数 28 门总览：主修八门/辅修/X 不收录，分级与准入
  shushu/main/     主修深度文档：大六壬、小六壬、奇门、太乙、六爻（含京房）、梅花
  shushu/*.md      辅修说明：三式、易占、命理、相法、风水、择日、杂占
  boundaries.md    伦理边界：能说什么、不能说什么
  workflow.md      解盘工作流：提问顺序、推演分工、措辞规范
```

> `scripts/` 里的交付工具：`report.py`（单文件 HTML：八字四柱+五行条+大运+紫微方盘）、
> `build_site.py`（references/*.md → 一个 HTML）、`build_classics.py`（classics.md → 双栏对照本）。
> 三者输出路径均可配置：`--out PATH` 或环境变量 `MINGLI_OUT`（默认 `./mingli-out/`）。

## 环境依赖

```sh
pip install lunar_python markdown                 # 八字/农历/黄历 + HTML 生成
cd scripts && npm install iztro --registry=https://registry.npmmirror.com   # 紫微
```

安装到 DSH：整个目录放进 `~/.dsh/skills/`（本机已在 `/root/.dsh/skills/mingli-xuanxue`），重启会话即被编入技能目录。
其他平台（Claude Code、Cursor、Codex、Gemini、Cline、ChatGPT 等）见 `docs/PLATFORMS.md`，或用 `python3 install.py --platform <平台>` 一键安装。
沙箱重置后先跑 `sh scripts/verify.sh`：报 ModuleNotFoundError 就重装 lunar_python，紫微报错就重装 iztro。

## 可信度与交叉验证（回答前先做）

本技能与其他"算命资料"的区别就在这里：**每条结论都要能说出它在哪一级、依据哪一源、分歧在哪。**

1. **判级**（`sources.md`）：A 一手原典 / B 注本流派著作 / C 现代研究 / D 通俗网络。D 级只当"民间确有此说"，不作推演依据。
2. **四源法**（`crosscheck.md`）：S3 独立实现先复算 → S1/S2 原典注本对照 → S4 现实核验收口。跳过复算直接引经据典，是口诀对、参数错、整盘错。
3. **列分歧**：凡有流派差异（晚子时、藏干权重、庚干四化、五运寄宫、替卦、命卦年界…）至少列两说，说明差在哪一步、后果是什么。
4. **标置信度**：盘面事实（A）／体系内规则（B）／解释性推论（C）／不可检验（D，不输出）。回答里把 A 与 B 分开。
5. **留反例**：给出"什么观察会推翻这个判断"。能推翻的才是分析。

用户拿着网文/短视频说法来问时：先指出它属于哪一级、缺哪道检验，再给该体系内的正确说法与出处。不嘲笑、不附和。

## 排盘流程（八字·示范）

```sh
python3 scripts/xuan.py bazi --date 1990-05-20 --time 10:30 --gender 男 --lon 116.4 --json /tmp/bazi.json
```

输出含：真太阳时校正、四柱、农历、藏干、干/支十神、纳音、星运、空亡、五行占比与旺衰粗评、神煞、大运、流年干支，以及胎元/命宫/身宫/胎息。`--json` 便于做报告或图表。

要点：
- **月柱以「节」为界**，不是农历初一；年柱以立春为界。lunar_python 已处理。
- **真太阳时**必须做（`--lon` 给出生地经度）：经度时差 4 分钟/度，最大可差 ±60 分钟，跨越时辰边界会改变时柱。
- 23:00 后出生有「早子/晚子」两派，脚本默认晚子归次日（`--late-zi` 可查），报告里要说明用哪派。
- 五行占比只是**权重计数**：脚本口径本气 1.0／中气 0.4／余气 0.2、月支 ×1.5；换成 0.5 的中气口径会差 2–5 个百分点。报数字时说明口径，45%–55% 区间不下强弱断语。

## 排盘流程（紫微·示范）

```sh
python3 scripts/xuan.py ziwei --date 1990-05-20 --time 10:30 --gender 男
```

输出十二宫（星曜+亮度+四化）、五行局、命主身主、三方四正。`--json` 出完整结构。
注意：iztro 的时辰索引 0=早子、12=晚子，脚本已做换算，直接传 HH:MM。
**庚年生人必须标四化版本**：通行"阳武同阴"、陆斌兆"阳武阴同"（iztro 用此版）、中州派"阳武府同"，三者科忌落宫不同。

## 风水

```sh
python3 scripts/xuan.py yun                              # 当前九运（2024-2043）
python3 scripts/xuan.py xuankong --period 8 --sitting 子  # 八运子山午向的运/山/向三盘
python3 scripts/xuan.py minggua --year 1990 --gender 男   # 八宅命卦 + 九星方位吉凶
python3 scripts/fengshui.py bazhai --sitting 子 --year 1990 --gender 男  # 宅卦八方 + 宅命相配
python3 scripts/fengshui.py shan --degree 187.5           # 罗盘度数 → 山/卦/元龙/阴阳
```

- 玄空：坐山与朝向必须成对（相差 180°），脚本从坐山推出朝向；输出含每宫「运星 山星 向星」与旺山旺向/上山下水/双星会向/双星会坐判定。
- 三元九运按 1864 起一运（沈氏通行口径）；五运寄宫、替卦、立向分金各派有异，须注明。
- 二十四山阴阳：阳 = 乾坤艮巽 + 寅申巳亥 + 甲庚壬丙；阴 = 子午卯酉 + 辛丁癸 + 辰戌丑未。
- 罗盘度数 → 山：从「子」0° 起，每山 15°，区间左闭右开（187.5° 记「丁」）。测量用大门或最大采光面为向，两法结果可能相反，须记录。

## 占筮

```sh
python3 scripts/xuan.py gua --lines 7,8,9,6,7,8      # 初爻到上爻，6=老阴 7=少阳 8=少阴 9=老阳
python3 scripts/xuan.py meihua --date 2026-11-23 --time 14:20
```

输出六爻装卦（八宫、世应、纳甲、六亲、六神、动爻变卦、互卦）与梅花体用/互卦。脚本只做到**装卦层**，旺衰与用神判断按 `references/divination.md` 人工进行。
源流要分清：纳甲六爻出自《火珠林》一系（清《增删卜易》《卜筮正宗》为代表），《梅花易数》题邵雍而实为明人汇编——都不是《周易》本身的筮法。

## 术数主修（大六壬·小六壬·奇门·太乙·六爻·梅花·紫微·八字）

```sh
python3 scripts/xuan.py daliuren --date 2026-11-27 --time 10:30    # 天地盘、四课、三传、天将
python3 scripts/xuan.py qimen --date 2026-11-27 --time 10:30       # 时家·转盘·拆补：九宫/九星/八门/八神
python3 scripts/xuan.py xiaoliuren --date 2026-11-23 --time 10:30  # 六宫掌诀
python3 scripts/xuan.py gua --lines 8,7,8,7,9,8 --date 2026-03-15   # 六爻装卦
python3 scripts/xuan.py meihua --date 2026-11-23 --time 10:30      # 梅花时间起卦
```

口径（回答必须声明）：
- 大六壬：月将按中气换将；昼夜贵人卯—申/酉—寅；涉害为孟仲季简法；
- 奇门：时家、转盘、拆补法；中五寄坤二（天禽随天芮）；值使门阳顺阴逆飞宫；
- 小六壬：大安起正月、顺数到月，再起初一、起子时；固定掌诀顺数法；
- 太乙：本库**不实现排盘**（积年起算与局数流派分歧），只作结构说明与学习路径。

深度文档：`references/shushu/main/*.md`；总览与准入：`references/shushu/index.md`。
辅修（相法、择日、风水诸派、签诗、数字能量辨析等）见 `references/shushu/` 其余文件，**只作文化说明，不提供占断**。

## 生成可视化报告（推荐交付形态）

```sh
python3 scripts/xuan.py bazi --date 1990-05-20 --time 10:30 --gender 男 --lon 116.4 --json > /tmp/bazi.json
node scripts/ziwei.mjs --date 1990-5-20 --time 10:30 --gender 男 --json > /tmp/ziwei.json
python3 scripts/report.py --bazi /tmp/bazi.json --ziwei /tmp/ziwei.json \
  --out ./mingli-out/report.html --name "某某 · 命理报告" --note "1990-05-20 10:30 男 · 北京"
```

产出单文件 HTML（内联 CSS，无外部依赖）：八字四柱表 + 十神 + 五行占比条 + 神煞 + 大运/流年 + 紫微十二宫方盘 + 三方四正 + 免责声明。
报告只呈现**盘面事实与规则推演**，不做断语；解读文字在对话里补。手机端交付可放到 `/sdcard/Download/DSH-Go/`。

## 黄历择日

```sh
python3 scripts/xuan.py huangli --date 2026-11-23
python3 scripts/xuan.py find --start 2026-12-01 --end 2026-12-31 --yi 嫁娶 --avoid 安葬
```

## 回答用户问题的标准动作

1. **先判级、再跑脚本、最后说话**——涉及具体日期/朝向/卦象，先出盘；涉及"靠不靠谱"，先给出处与分级（`sources.md`）。
2. **三段式解读**：盘面事实（可复算） → 传统体系内的含义（注明流派与版本） → 落到现实的建议（可执行、不渗人）。
3. **诚实标注不确定性**：同一八字不同流派用神可相反；同一房屋不同风水师吉凶可相反；同一庚年四化有三种。这不是水平问题，是体系允许多解。
4. **交叉验证**：两套系统（八字/紫微）同向才提高置信度；冲突时说出冲突，不强行调和。
5. **越界就转**：疾病→医院、法律→律师、投资→不给背书、心理危机→专业援助。见 `references/boundaries.md`。
6. 用户要「详细全面」时，输出结构：①基础盘 ②格局/结构 ③时间轴 ④分项（事业/财/关系/健康/居所）⑤可执行清单 ⑥不确定性与推翻条件。

## 常见坑

- `lunar_python` 的 `getTimeYi()` 不接受时辰参数；不要写 `l.getTimeYi("子")`。
- iztro 时辰索引错一位会让整盘错位（命宫落错宫）。
- 玄空山盘/向盘顺逆只看**坐山/朝向所在山**的元龙阴阳，不是看运星阴阳。
- 24 山度数换算：子 337.5°–352.5°（跨 0°），处理 0° 附近要做环绕。
- 藏干权重两套（1.0/0.5/0.2 与 1.0/0.4/0.2），报数字必须带口径。
- 庚干四化三说，`iztro` 用"阳武阴同"；回答里不许只说一种还称"标准"。
- 子平命宫/身宫与紫微命宫/身宫是两套算法，不可混用。
- `build_site.py`/`build_classics.py` 默认输出到 `./mingli-out/`，旧版写 `/var/minis/shared/` 的路径已改。
- 扫中文文件用 `grep -rn --include='*.md' '关键词' .`（装了 ripgrep 可用 `rg -n`）；不要用 sed 改中文。
