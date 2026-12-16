# xuanxue-codex（玄学法典）

本仓库是 Agent Skill：入口 `skills/mingli-xuanxue/SKILL.md`（name: `mingli-xuanxue`），含 28 门术数知识库与可复算排盘脚本。

## 使用时

当任务涉及中国传统命理/术数/风水/占筮（八字、紫微斗数、大六壬、小六壬、奇门遁甲、太乙神数、六爻、梅花易数、择日、风水、典籍解读等）时：

1. 先读取 `skills/mingli-xuanxue/SKILL.md`，严格按其「标准动作」执行；
2. 先判可信度，再跑排盘（`python3 skills/mingli-xuanxue/scripts/xuan.py …`），最后解释；
3. 输出分三层：A 盘面事实 / B 体系内规则 / C 解释建议；不写「必然」「注定」；
4. 不预测生死灾祸、不推断他人隐私、不替代医疗/法律/投资意见。

## 常用命令

```sh
python3 skills/mingli-xuanxue/scripts/xuan.py bazi --date 1990-05-20 --time 10:30 --gender 男 --lon 116.4
python3 skills/mingli-xuanxue/scripts/xuan.py ziwei --date 1990-05-20 --time 10:30 --gender 男
python3 skills/mingli-xuanxue/scripts/xuan.py daliuren --date 2026-11-27 --time 10:30
python3 skills/mingli-xuanxue/scripts/xuan.py qimen --date 2026-11-27 --time 10:30
python3 skills/mingli-xuanxue/scripts/xuan.py xiaoliuren --date 2026-11-23 --time 10:30
python skills/mingli-xuanxue/scripts/verify.py   # 自检
```
