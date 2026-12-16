# mingli-xuanxue 安装与自检

中国传统命理 / 玄学 / 风水技能包。全部计算在本机完成，不联网、不上传任何数据。

## 一、安装位置

DSH 会话读取 `~/.dsh/skills/` 下的技能目录，**一个技能一个文件夹，里面必须有 `SKILL.md`**：

```sh
# 本机已安装于此
ls ~/.dsh/skills/mingli-xuanxue/SKILL.md

# 从压缩包重装
python3 - <<'EOF'
import zipfile, pathlib
zipfile.ZipFile("mingli-xuanxue-skill.zip").extractall(pathlib.Path.home()/".dsh/skills")
EOF
```

装好后新开一轮会话（或重启 App）才会被编入技能目录。旧的 Minis 环境若仍要使用，可放 `/var/minis/skills/`，脚本本身不依赖路径。

## 二、依赖

| 组件 | 用途 | 安装 |
|---|---|---|
| Python 3.9+ | 全部排盘脚本 | 系统自带 |
| `lunar_python` | 四柱、藏干、十神、纳音、大运、神煞、真太阳时、黄历 | `pip install lunar_python` |
| `markdown` | 知识库单页 HTML（`build_site.py`） | `pip install markdown` |
| Node.js 18+ | 紫微斗数（`ziwei.mjs`、`xuan.py ziwei`） | 系统安装 |
| `iztro` | 紫微十二宫、四化、大限 | `cd scripts && npm install iztro` |

国内网络建议加镜像：

```sh
cd scripts && npm install iztro --registry=https://registry.npmmirror.com
```

`node_modules` 不进压缩包，换机器后重跑一次 `npm install` 即可。

## 三、自检

```sh
sh ~/.dsh/skills/mingli-xuanxue/scripts/verify.sh
```

全过打印 `ALL OK`；失败项会指出缺哪个依赖或哪个脚本报错。

## 四、常用命令

```sh
cd ~/.dsh/skills/mingli-xuanxue

# 八字（--lon 为出生地经度，用于真太阳时校正）
python3 scripts/xuan.py bazi --date 1990-05-20 --time 10:30 --gender 男 --lon 116.4

# 紫微（需 node + iztro）
python3 scripts/xuan.py ziwei --date 1990-5-20 --time 10:30 --gender 男

# 玄空飞星 / 八宅 / 三元九运
python3 scripts/xuan.py xuankong --period 8 --sitting 子
python3 scripts/xuan.py minggua --year 1990 --gender 男
python3 scripts/xuan.py yun

# 六爻装卦（7=少阳 8=少阴 9=老阳 6=老阴）
python3 scripts/xuan.py gua --lines 7,8,9,6,7,8

# 梅花易数时间起卦
python3 scripts/xuan.py meihua --date 2026-11-26 --time 21:32

# 术数主修
python3 scripts/xuan.py daliuren --date 2026-11-27 --time 10:30    # 大六壬
python3 scripts/xuan.py qimen --date 2026-11-27 --time 10:30       # 时家奇门
python3 scripts/xuan.py xiaoliuren --date 2026-11-23 --time 10:30  # 小六壬

# 黄历 / 择日
python3 scripts/xuan.py huangli
python3 scripts/xuan.py find --start 2028-01-01 --end 2028-06-30 --yi 开市 交易

# 命盘 HTML 报告（输出路径可用 --out 或 MINGLI_OUT 指定）
python3 scripts/report.py --bazi bazi.json --ziwei ziwei.json --out ./mingli-out/report.html

# 知识库单页（references/*.md → 一个 HTML，默认 ./mingli-out/index.html）
python3 scripts/build_site.py

# 典籍双栏对照本（默认 ./mingli-out/classics.html）
python3 scripts/build_classics.py

# 打包分发
python3 scripts/pack.py --out ~/mingli-xuanxue-skill.zip
```

## 五、目录内容

```
SKILL.md              触发词、标准动作、可信度规程、常见坑
INSTALL.md            本文件
references/           10 篇知识库 + shushu/ 术数 28 门（主修 8、辅修说明）
  bazi.md             八字：四柱、十神、格局、大运流年、取用、胎元命宫身宫
  ziwei.md            紫微：十二宫、四化（含庚干三说）、三方四正、大限
  fengshui.md         风水：形势、八宅、玄空飞星、罗盘、红线
  divination.md       占筮：大衍/金钱卦、六爻、梅花、择日、断卦方法
  classics.md         六部典籍精读（逐条标校对程度与出处）
  sources.md          文献源流、四级可信度、分领域书目、检索入口
  crosscheck.md       交叉验证规程、争议对照表、结论分级
  errata.md           审校记录：删改条目与依据
  boundaries.md       伦理边界与常见提问处理表
  workflow.md         解盘工作流（含第 0 步判级）
  shushu/index.md     术数 28 门总览：主修八门、辅修、X 不收录
  shushu/main/        大六壬、小六壬、奇门、太乙、六爻、梅花 深度文档
  shushu/*.md         三式/易占/命理/相法/风水/择日/杂占 辅修说明
scripts/              排盘工具（统一入口 xuan.py）
preview/              已生成的 HTML 样例
```

## 六、数据与隐私

- 全部本地计算，无任何网络请求
- 生成文件默认落在当前目录 `./mingli-out/`，可自行删除
- 不存储出生信息到任何外部服务
- 出生时间、住址属个人信息，转发报告前先脱敏

## 七、边界（务必先读 references/boundaries.md）

本技能只做**文本、规则与体系内推演**，不做：

- 疾病诊断、替代医疗
- 投资、法律、婚姻的最终决策
- 灾祸恐吓、「不化解会出事」一类话术
- 收费改运、法器推销
- 断生死、断他人隐私

引用任何一条规则时，同时给出处与流派；查不到出处的，标为「民间说法，不作依据」。
