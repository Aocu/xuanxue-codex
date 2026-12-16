# 跨平台安装与使用

本项目有三种用法：**作为 Agent Skill**（有 SKILL.md 的系统）、**作为项目规则**（只读 AGENTS.md/规则的 Agent）、**作为本地 CLI**（任何终端）。

## 0. 总览

| 平台 | 原生 SKILL.md | 能跑脚本 | 推荐方式 |
|---|---|---|---|
| Claude Code | ✅ | ✅ | `install.py --platform claude` |
| Claude.ai / Desktop | ✅ | 视沙箱 | 上传 zip 技能包 |
| DSH (dsh-go) | ✅ | ✅ | `install.py --platform dsh` |
| Cursor | 否（规则） | ✅ | `install.py --platform cursor --project .` |
| Codex CLI | 视版本 | ✅ | `install.py --platform codex --project .`（AGENTS.md） |
| Gemini CLI | 否（GEMINI.md） | ✅ | `install.py --platform gemini --project .` |
| Cline / Roo | 否（规则） | ✅ | `install.py --platform cline --project .` |
| ChatGPT / Custom GPT | 否 | 无代码执行 | 上传文档到 Knowledge + Instructions |
| API / 自建 Agent | 看实现 | 看工具 | 注入 SKILL.md + 给 read/shell 工具 |
| 任意终端 | — | ✅ | `python skills/mingli-xuanxue/scripts/xuan.py …` |

依赖：Python 3.9+（必需）、`pip install lunar_python markdown`；紫微另需 Node 18+ 与 `cd skills/mingli-xuanxue/scripts && npm install iztro`。

---

## 1. Claude Code（原生）

```sh
# 用户级
python3 install.py --platform claude --with-deps
# 或手动
mkdir -p ~/.claude/skills
git clone https://github.com/Aocu/xuanxue-codex.git
cp -r xuanxue-codex/skills/mingli-xuanxue ~/.claude/skills/
cd ~/.claude/skills/mingli-xuanxue/scripts && npm install iztro
sh ~/.claude/skills/mingli-xuanxue/scripts/verify.sh
```

- 项目级：`python3 install.py --platform claude-project --project /你的项目`
- 使用：直接提问，或 `/mingli-xuanxue` 触发；Claude Code 会按需读 `references/`，脚本走 Bash 权限确认。
- 目录名必须是 `mingli-xuanxue`（与 `SKILL.md` 的 `name` 一致）。

## 2. Claude.ai / Desktop（上传 zip）

```sh
python3 skills/mingli-xuanxue/scripts/pack.py --out dist/mingli-xuanxue.zip
```

把 zip 顶层目录命名为 `mingli-xuanxue/`；在 Claude → Customize → Skills → Add → Upload skill 上传。聊天沙箱未必装了 `lunar_python`，脚本可能跑不了，文档规则仍可读。

## 3. DSH（dsh-go）

```sh
python3 install.py --platform dsh --with-deps
```

安装到 `~/.dsh/skills/mingli-xuanxue/`，新开一轮会话生效。`SKILL.md` 中已有 DSH 专用说明。

## 4. Cursor

```sh
python3 install.py --platform cursor --project /你的项目
```

会生成：
- `.xuanxue/mingli-xuanxue/`（完整技能目录）
- `.cursor/rules/mingli-xuanxue.mdc`（规则，指向 SKILL.md）

在 Cursor 里把该规则设为 Agent 可用；脚本用内置终端运行 `python3 .xuanxue/mingli-xuanxue/scripts/xuan.py …`。

## 5. Codex CLI / OpenAI

```sh
python3 install.py --platform codex --project /你的项目
```

生成 `AGENTS.md` 段落 + `.xuanxue/mingli-xuanxue/`。Codex 读 `AGENTS.md` 作为项目上下文。若你的 Codex 版本已支持 SKILL.md 目录，也可直接把技能放进其 skills 根目录。

## 6. Gemini CLI

```sh
python3 install.py --platform gemini --project /你的项目
```

生成 `GEMINI.md` 段落 + `.xuanxue/mingli-xuanxue/`。

## 7. Cline / Roo Code

```sh
python3 install.py --platform cline --project /你的项目
```

生成 `.clinerules/mingli-xuanxue.md` + `.xuanxue/mingli-xuanxue/`。

## 8. ChatGPT / Custom GPT（无代码执行）

1. 新建 GPT；
2. **Instructions** 粘贴 `SKILL.md` 的「标准动作」部分 + 一句"回答涉及命理时先读知识库"；
3. **Knowledge** 上传 `references/` 下的 md（至少 `sources.md`、`crosscheck.md`、`shushu/index.md` 与对应专题）；
4. 无法运行 Python 脚本时，GPT 只能按文档规则人工推演，需说明"未跑盘，仅供文化参考"。

## 9. API / 自建 Agent

1. system prompt 注入 `SKILL.md`；
2. 工具：文件读取（限定项目目录）、shell（可选）、Web（可选）；
3. prompt 中写：涉及盘面先运行 `python3 skills/mingli-xuanxue/scripts/xuan.py …`，解释前读 `references/sources.md` 与 `crosscheck.md`；
4. 返回格式：A 盘面 / B 规则 / C 建议。

## 10. 纯命令行（所有系统）

```sh
python3 skills/mingli-xuanxue/scripts/xuan.py bazi --date 1990-05-20 --time 10:30 --gender 男 --lon 116.4
# Windows
python skills\mingli-xuanxue\scripts\xuan.py bazi --date 1990-05-20 --time 10:30 --gender 男 --lon 116.4
```

也可把 `bin/` 加入 PATH：Linux/macOS 用 `bin/xuanxue`，Windows 用 `bin\xuanxue.cmd`。

---

## 自检

- Linux/macOS：`sh skills/mingli-xuanxue/scripts/verify.sh`
- Windows：`python skills\mingli-xuanxue\scripts\verify.py`（跨平台 `verify.py` 各系统都能用）

## Windows 注意

- 用 `python` 而非 `python3`；路径用反斜杠或正斜杠均可；
- 若中文输出乱码，先 `chcp 65001`；
- `iztro` 安装：`cd skills/mingli-xuanxue/scripts` 后 `npm install iztro --registry=https://registry.npmmirror.com`；
- `install.py` 在 Windows 上同样可用（`python install.py --platform cursor --project .`）。

## 排错

| 现象 | 处理 |
|---|---|
| ModuleNotFoundError: lunar_python | `pip install lunar_python markdown` |
| 紫微报 Cannot find package 'iztro' | `cd skills/mingli-xuanxue/scripts && npm install iztro` |
| 技能没被加载 | 检查目录名是否 `mingli-xuanxue`、`SKILL.md` 是否在目录根、平台是否支持 |
| Claude 不自动触发 | 在 description 里加入你常用的说法（排盘、看命、起卦等） |
| 中文路径问题 | 用 UTF-8 编码保存，避免在路径中混用特殊字符 |
