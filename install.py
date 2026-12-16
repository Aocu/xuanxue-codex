#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""跨平台安装脚本：把本仓库安装为任意 Agent 的技能或项目规则。

用法示例：
  python install.py --platform claude                 # ~/.claude/skills/mingli-xuanxue
  python install.py --platform claude-project --project .
  python install.py --platform dsh                    # ~/.dsh/skills/mingli-xuanxue
  python install.py --platform cursor --project .     # .cursor/rules + .xuanxue/
  python install.py --platform codex --project .      # AGENTS.md + .xuanxue/
  python install.py --platform gemini --project .     # GEMINI.md + .xuanxue/
  python install.py --platform cline --project .      # .clinerules + .xuanxue/
  python install.py --platform generic --dest /path/to/skills
  python install.py --platform claude --with-deps     # 顺手 pip install 依赖
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILL_NAME = "mingli-xuanxue"
SKILL_SRC = ROOT / "skills" / SKILL_NAME
if not SKILL_SRC.exists():
    SKILL_SRC = ROOT
IGNORE = shutil.ignore_patterns(".git", "node_modules", "__pycache__", "*.pyc", "dist", ".venv", "preview")

RULE_TITLE = "# mingli-xuanxue（玄学法典）"
RULE_BODY = """当用户请求涉及中国传统命理/术数/风水/占筮（八字、紫微斗数、大六壬、小六壬、奇门遁甲、太乙神数、六爻、梅花易数、择日、风水、典籍解读等）时：

1. 先读取本目录下的技能入口文件 {entry}，严格按其中「标准动作」执行；
2. 先判可信度，再跑排盘脚本，最后解释；
3. 盘面事实（A 级）、体系内规则（B 级）、解释建议（C 级）分开说，不写「必然」「注定」；
4. 不预测生死灾祸、不推断他人隐私、不替代医疗/法律/投资意见。
"""


def copy_skill(dest: Path, force: bool) -> bool:
    if dest.exists():
        if not force:
            print("[skip] 已存在：%s（加 --force 覆盖）" % dest)
            return False
        shutil.rmtree(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SKILL_SRC, dest, ignore=IGNORE)
    print("[ok] 技能已复制到：%s" % dest)
    return True


def append_rule(path: Path, entry: str):
    text = RULE_TITLE + "\n\n" + RULE_BODY.format(entry=entry)
    marker = "<!-- xuanxue-codex -->"
    block = marker + "\n" + text + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    if marker in old:
        print("[skip] 规则已存在：%s" % path)
        return
    path.write_text(old + ("\n" if old and not old.endswith("\n") else "") + block, encoding="utf-8")
    print("[ok] 规则已写入：%s" % path)


def install_deps(with_ziwei: bool):
    print("[deps] pip install lunar_python markdown")
    subprocess.call([sys.executable, "-m", "pip", "install", "lunar_python", "markdown"])
    if with_ziwei:
        npm = shutil.which("npm")
        if npm:
            print("[deps] npm install iztro")
            subprocess.call([npm, "install", "iztro", "--registry=https://registry.npmmirror.com"],
                            cwd=str(SKILL_SRC / "scripts"))
        else:
            print("[deps] 未找到 npm，跳过 iztro（紫微功能需要）")


def main():
    ap = argparse.ArgumentParser(description="xuanxue-codex 跨平台安装")
    ap.add_argument("--platform", default="auto",
                    choices=["auto", "claude", "claude-project", "dsh", "cursor", "codex", "gemini", "cline", "generic"])
    ap.add_argument("--project", default=".", help="项目目录（cursor/codex/gemini/cline/claude-project 用）")
    ap.add_argument("--dest", help="generic 平台的目标目录（技能目录）")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--with-deps", action="store_true", help="运行 pip install 依赖")
    ap.add_argument("--with-ziwei", action="store_true", help="同时 npm install iztro")
    a = ap.parse_args()

    home = Path.home()
    project = Path(a.project).resolve()
    platform = a.platform
    if platform == "auto":
        if (home / ".claude" / "skills").exists():
            platform = "claude"
        elif (home / ".dsh" / "skills").exists():
            platform = "dsh"
        else:
            platform = "generic"

    if platform == "claude":
        copy_skill(home / ".claude" / "skills" / SKILL_NAME, a.force)
    elif platform == "claude-project":
        copy_skill(project / ".claude" / "skills" / SKILL_NAME, a.force)
    elif platform == "dsh":
        copy_skill(home / ".dsh" / "skills" / SKILL_NAME, a.force)
    elif platform == "generic":
        if not a.dest:
            raise SystemExit("generic 平台需要 --dest <目标技能目录>")
        copy_skill(Path(a.dest).resolve(), a.force)
    else:
        dest = project / ".xuanxue" / SKILL_NAME
        copy_skill(dest, a.force)
        entry = ".xuanxue/%s/SKILL.md" % SKILL_NAME
        if platform in ("cursor",):
            append_rule(project / ".cursor" / "rules" / "mingli-xuanxue.mdc", entry)
        elif platform in ("codex",):
            append_rule(project / "AGENTS.md", entry)
        elif platform == "gemini":
            append_rule(project / "GEMINI.md", entry)
        elif platform == "cline":
            append_rule(project / ".clinerules" / "mingli-xuanxue.md", entry)

    if a.with_deps:
        install_deps(a.with_ziwei)

    print("\n下一步：")
    print("  1) 安装依赖：pip install lunar_python markdown")
    print("  2) 紫微功能：cd scripts && npm install iztro")
    print("  3) 自检：python scripts/verify.py（Windows）/ sh scripts/verify.sh（macOS/Linux）")
    print("  4) CLI：python scripts/xuan.py --help")


if __name__ == "__main__":
    main()
