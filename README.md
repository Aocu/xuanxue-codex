# 玄学法典 · Xuanxue Codex

中国传统术数**知识库 + 可复算排盘工具**，同时是一个 Agent Skill（SKILL.md 规范）与独立命令行项目。

收录 28 门术数：**主修八门**（大六壬、小六壬、奇门遁甲、太乙神数、六爻/京房、梅花易数、紫微斗数、子平八字），辅修 20 门（七政四余、河洛理数、铁板神数、皇极经世、称骨、灵棋经、面相、手相、体相、测字、姓名学、形势/三合/玄空大卦/金锁玉关风水、建除/神煞/董公/乌兔择日、签诗、解梦等），并明确列出**不收录**项（数字能量、灵摆、扶乩、AI 算命）。

---

## 这不是“AI 算命”

本项目刻意避开 AI 术数产品的通病：

| 通病 | 本项目的做法 |
|---|---|
| 无预测力却装作能预测 | 分 A/B/C 级：A 盘面可复算事实、B 体系内规则、C 解释建议；不写“必然”“注定”，不承诺准确率 |
| 同一问题反复算结果不同 | 规则写成公式/表，同一输入必得同一输出；脚本与手算互相校验 |
| 巴纳姆效应话术 | 不输出“你外冷内热”式普适描述，只给结构与条件句 |
| 流派混杂、网传当古籍 | 每门标版本与流派；托名书写“题某某”；出处分级（原典/注本/现代研究/网络） |
| 长链推理累积误差 | 排盘层程序化，`verify.sh` 12 项自检 |
| 收集隐私、恐吓营销 | 全部本地计算，不索要照片/手机号；不做“灾祸预警→收费化解”闭环 |

> **定位**：术数是文化体系与符号系统，不是因果机制。本项目做的是“把规则算对、把出处讲清、把边界说明白”。

---

## 主修八门

| 门类 | 文档 | 脚本 | 可复算层 |
|---|---|---|---|
| 大六壬 | `references/shushu/main/daliuren.md` | `xuan.py daliuren` | 天地盘、四课、三传（九宗门）、十二天将、旬空、驿马 |
| 小六壬 | `references/shushu/main/xiaoliuren.md` | `xuan.py xiaoliuren` | 六宫掌诀，三步顺数 |
| 奇门遁甲 | `references/shushu/main/qimen.md` | `xuan.py qimen` | 时家·转盘·拆补：定局、三奇六仪、九星、八门、八神 |
| 太乙神数 | `references/shushu/main/taiyi.md` | — | 结构文档（积年流派分歧，不实现排盘） |
| 六爻（含京房） | `references/shushu/main/liuyao.md` | `xuan.py gua` | 八宫世应、纳甲、六亲、六神、动变、互卦 |
| 梅花易数 | `references/shushu/main/meihua.md` | `xuan.py meihua` | 时间/数字起卦、体用互变 |
| 紫微斗数 | `references/ziwei.md` | `xuan.py ziwei` | 十二宫、四化、大限（依赖 iztro） |
| 子平八字 | `references/bazi.md` | `xuan.py bazi` | 四柱、十神、藏干、大运、流年 |

---

## 跨平台安装（通用）

仓库提供 `install.py`，一条命令装到不同平台：

```sh
python3 install.py --platform claude               # ~/.claude/skills/mingli-xuanxue
python3 install.py --platform claude --with-deps   # 顺带 pip 安装依赖
python3 install.py --platform dsh --with-deps      # ~/.dsh/skills/mingli-xuanxue
python3 install.py --platform cursor --project .   # .cursor/rules + .xuanxue/
python3 install.py --platform codex --project .    # AGENTS.md + .xuanxue/
python3 install.py --platform gemini --project .   # GEMINI.md + .xuanxue/
python3 install.py --platform cline --project .    # .clinerules + .xuanxue/
python3 install.py --platform generic --dest /path/to/skills
```

各平台详细步骤（含 Claude.ai 上传 zip、ChatGPT GPT、API 自建、Windows 注意事项）见 [`docs/PLATFORMS.md`](docs/PLATFORMS.md)。

自检：Linux/macOS `sh scripts/verify.sh`；Windows 或任意系统 `python scripts/verify.py`。
命令行入口：`bin/xuanxue`（Unix）/ `bin/xuanxue.cmd`（Windows），或直接 `python scripts/xuan.py …`。

## 快速开始

### 作为 DSH / Agent Skill 安装

```sh
mkdir -p ~/.dsh/skills
cp -r xuanxue-codex ~/.dsh/skills/mingli-xuanxue
pip install lunar_python markdown
cd ~/.dsh/skills/mingli-xuanxue/scripts && npm install iztro --registry=https://registry.npmmirror.com
sh ~/.dsh/skills/mingli-xuanxue/scripts/verify.sh   # 输出 ALL OK
```

技能名是 `mingli-xuanxue`（`SKILL.md` 的 name 字段），目录名需与 name 一致。

### 直接使用命令行

```sh
pip install lunar_python markdown
cd scripts && npm install iztro      # 仅紫微需要

python3 scripts/xuan.py bazi --date 1990-05-20 --time 10:30 --gender 男 --lon 116.4
python3 scripts/xuan.py ziwei --date 1990-05-20 --time 10:30 --gender 男
python3 scripts/xuan.py daliuren --date 2026-11-27 --time 10:30
python3 scripts/xuan.py qimen --date 2026-11-27 --time 10:30
python3 scripts/xuan.py xiaoliuren --date 2026-11-23 --time 10:30
python3 scripts/xuan.py gua --lines 8,7,8,7,9,8 --date 2026-03-15
python3 scripts/xuan.py meihua --date 2026-11-23 --time 10:30
python3 scripts/xuan.py xuankong --period 8 --sitting 子
python3 scripts/xuan.py minggua --year 1990 --gender 男
python3 scripts/xuan.py huangli --date 2026-11-23
```

---

## 设计原则

1. **可复算优先**：能写成公式/表的就写死；`--json` 输出便于二次校验。
2. **出处分级**：`references/sources.md` 定义 A 原典 / B 注本 / C 现代研究 / D 网络；D 级不作推演依据。
3. **交叉验证**：`references/crosscheck.md` 四源法（独立实现复算 → 原典注本 → 现实核验），争议表列 26 项。
4. **分歧并列**：晚子时、藏干权重、庚干四化三说、奇门拆补/置闰、大六壬昼夜贵人等，回答必须声明口径。
5. **边界清晰**：`references/boundaries.md`：不预测生死灾祸、不推断隐私、不替代医疗法律投资、不做收费化解。

---

## 目录结构

```
SKILL.md                 技能主文档（触发词、标准动作、常见坑）
INSTALL.md               安装与自检
README.md                本文件
references/
  bazi.md                八字：四柱、十神、旺衰、格局用神、大运流年、胎元命宫身宫
  ziwei.md               紫微：星曜、四化、三方四正、大限、版本源流
  fengshui.md            风水：形势 vs 理气、八宅、玄空飞星、罗盘、红线
  divination.md          占筮：大衍/金钱卦、六爻装卦、梅花、择日、断卦方法论
  classics.md            典籍精读：周易/道德经/庄子/王阳明/阴符经/清静经
  sources.md             文献源流与可信度分级、分领域书目
  crosscheck.md          交叉验证规程、争议对照表、结论分级
  errata.md              审校记录：删改条目与依据
  boundaries.md          边界：能说什么、不能说什么
  workflow.md            解盘工作流
  shushu/                术数 28 门总览与主修/辅修文档
    index.md             总览：E1/E2/E3/X 分级、主修八门、准入标准
    main/*.md            大六壬、小六壬、奇门、太乙、六爻（含京房）、梅花
    *.md                 三式、易占、命理、相法、风水、择日、杂占
scripts/
  xuan.py                统一入口：bazi|ziwei|daliuren|qimen|xiaoliuren|gua|meihua|
                         xuankong|minggua|bazhai|shan|huangli|find|yun
  core.py                干支/五行/十神/藏干/八卦/二十四山常量
  bazi.py                八字排盘（lunar_python）
  ziwei.mjs              紫微排盘（iztro）
  daliuren.py            大六壬排盘
  qimen.py               时家奇门（转盘·拆补）
  xiaoliuren.py          小六壬掌诀
  gua.py                 六爻装卦 / 梅花起卦
  fengshui.py            玄空、八宅、三元九运
  huangli.py             黄历 / 择日
  report.py              单文件 HTML 命盘报告
  build_site.py          知识库单页
  build_classics.py      典籍双栏对照本
  verify.sh              自检脚本（Linux/macOS）
  verify.py              自检脚本（跨平台）
  pack.py                打包分发 zip
install.py               跨平台安装器（claude/dsh/cursor/codex/gemini/cline/generic）
bin/                     命令行 wrapper（xuanxue / xuanxue.cmd）
docs/PLATFORMS.md        各平台安装与使用说明
AGENTS.md                通用项目规则入口
preview/                 已生成的 HTML 样例
```

---

## 自检

```sh
sh scripts/verify.sh
```

当前 12 项：Python 依赖、Node/iztro、八字、玄空、八宅、六爻、梅花、黄历、紫微、知识库文件、构建路径、术数主修（大六壬/奇门/小六壬）。全部通过打印 `ALL OK`。

`pack.py` 可打包为 zip：`python3 scripts/pack.py --out dist/xuanxue-codex.zip`。

---

## 口径声明（节选）

- 大六壬：月将按中气换将；昼夜贵人卯—申/酉—寅；涉害为孟仲季简法。
- 奇门：时家、转盘、拆补法；中五寄坤二（天禽随天芮）；值使门阳顺阴逆飞宫。
- 小六壬：大安起正月、顺数到月，再起初一、起子时；固定掌诀顺数法。
- 太乙：不实现排盘（积年起算与局数流派分歧），只作结构说明与学习路径。
- 八字：藏干权重 1.0/0.4/0.2（脚本口径），另注 1.0/0.5/0.2 口径差异。
- 紫微：庚干四化三说（阳武同阴/阳武阴同/阳武府同），iztro 用“阳武阴同”。

---

## 参与

- 新增术数门类前先读 `references/shushu/index.md` 的准入清单；
- 新增规则须过 `references/sources.md` 的五道检验；
- 修改常量表后重跑 `sh scripts/verify.sh`，并在 `references/errata.md` 登记。

---

## 许可

MIT License（代码与文档）。引用古籍原文请注意原书版本；本书文档中的现代解读为作者整理，不构成预测或专业意见。
