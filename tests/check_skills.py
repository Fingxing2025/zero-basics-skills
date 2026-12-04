#!/usr/bin/env python3
"""Structure check for the three tutor skills in this repository.

Usage:
  python3 tests/check_skills.py              # all three skills + cross-skill + README
  python3 tests/check_skills.py exam-tutor   # only the listed skills

Prints "OK: <n> checks" and exits 0 when everything passes; otherwise prints
one "FAIL <target>: <reason>" line per failure and exits 1. Standard library only.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SKILLS = {
    "exam-tutor":    {"call": "考试教学 skill",     "display": "考试教学"},
    "goal-tutor":    {"call": "目标驱动教学 skill", "display": "目标驱动教学"},
    "concept-tutor": {"call": "概念教学 skill",     "display": "概念教学"},
}
REQUIRED_PHRASES = {
    "exam-tutor":    ["讲题", "按课件做学习文档", "讲到能看懂这一处就停",
                      # 用户要求（2026-12-01）：细讲一个东西前，先说它大概是什么
                      "先说大概是什么", "先用一两句日常话说它大概是什么",
                      # 试讲发现（2026-12-01）：题目直接贴在聊天里时文件放哪
                      "没有资料目录时",
                      # 用户要求（2026-12-02）：多章时先列清单，一章一个子 agent 同时写，不停下等
                      "章节清单", "子 agent", "不停下等用户", "以章号开头",
                      # 用户要求（2026-12-02）：课件按讲/按周分、课件是 PPT
                      "按讲或按周分", "--convert-to pdf",
                      # 试跑第五章发现（2026-12-02）：演示版课件、公式被打乱、考题藏在课件里
                      "页码写成范围", "公式多的页也转成图片看", "考题选讲",
                      # 用户要求（2026-12-02）：第二部分也要讲详细，不只列一句话
                      "两部分都讲透", "同样讲清楚", "为什么成立", "和本章的关系",
                      # 用户要求（2026-12-02）：推导写散，一步一段，式子单独一行
                      "推导和计算写散", "单独放一行", "aligned"],
    "goal-tutor":    ["学习进度.md", "我讲、你做", "我做、你看", "报错", "已完成",
                      # 审查 I1：未完成的进度和用户说的新目标不同
                      "和用户这次说的目标不同",
                      # 审查 I2：进度文件放哪和去哪找要一致
                      "打开对话的目录",
                      # 审查 I3：不能读写文件时的进度
                      "不能读写文件时",
                      # 用户要求（2026-12-01）：细讲一个东西前，先说它大概是什么
                      "先说大概是什么", "先用一两句日常话说它大概是什么",
                      # 用户要求（2026-12-01）：教会认出过程中的标志，同一类再出现时先让他认
                      "## 认标志", "认过的标志", "看到了什么", "所以怎么做", "先让他认",
                      # 用户要求（2026-12-02）：用户要求时一步一停，默认连着做
                      "## 一步一停", "清楚了回“继续”", "不算继续", "节奏：", "分成几个阶段",
                      "一次回复可以推进几步",
                      # 试讲发现（2026-12-03）：CF2288E 讲解默认了竞赛基础、一步塞太多、没有自检
                      "问工具基础", "基础：", "陌生的东西就地讲", "先举例，再给一般式",
                      "只用前面讲过的", "数字有来源", "延伸阅读", "## 写成文档", "写给谁",
                      "交付前自检", "不管连着做还是一步一停",
                      # 子 agent 试讲（2026-12-03）：DP 名字被藏起来、聊天里重列收尾、没选动手方式、一步太重
                      "正式名称不算超纲", "没选动手方式", "收尾写在文档末尾", "工具和命令的用法也算",
                      # 第二次子 agent 试讲（2026-12-03）：准备一节提前讲完、同一个记号指两样东西
                      "不提前放进准备", "只指一样东西"],
    "concept-tutor": ["依赖图", "这层我会", "-讲解.md",
                      # 用户要求（2026-12-01）：概念教学不配图，依赖图写成文字树
                      "文字树", "不生成图片",
                      # 审查 I3：不能写文件时
                      "不能写文件时",
                      # 审查 I4：聊天里可以分几条回复
                      "分几条回复",
                      # 审查 M7（上调）：整门学科的请求
                      "一整门学科"],
}
FORBIDDEN_PHRASES = {
    # 用户要求（2026-12-02）：多章不再一章写完才写下一章
    # 用户要求（2026-12-02）：第二部分不再只写思路和结果
    "exam-tutor": ["问题阶梯", "写完一章再写下一章", "查得到就行", "只写思路和结果"],
    # 审查 I2：不再放在“项目目录”
    # 试讲发现（2026-12-03）：“这件事”被理解成“这道题”；改为只问工具基础
    "goal-tutor": ["在项目目录放", "在这件事上没有基础", "不问用户已经会什么，也不问节奏",
                   # 子 agent 试讲（2026-12-03）：正式名称不再一律放进延伸阅读
                   "正式名称、更一般的理论，这一步用不到的",
                   # 第二次子 agent 试讲（2026-12-03）：准备一节不再按“要补的基础”个数决定
                   "要补的基础超过两三样时"],
    # 审查 I4：层数不再作为写文件的条件
    # 用户要求（2026-12-01）：概念教学不配图
    "concept-tutor": ["依赖图超过三层", "Graphviz", "matplotlib", "gen_image",
                      "图片/", "三张以上的图"],
}
# 审查 M2（上调）：README 安装命令要可照做
README_REQUIRED = ["mkdir -p", "绝对路径"]
RETIRED_NAMES = ["零基础教学 skill", "零基础教学skill"]
SHARED_SCRIPTS = ["scripts/gen_image.py", "scripts/set_key.sh", "scripts/run_plot.sh"]
# 用户要求（2026-12-01）：概念教学不配图，只有这两个 skill 画图、带 scripts/
PLOTTING_SKILLS = ["exam-tutor", "goal-tutor"]
# 试讲发现（2026-12-01）：没有 uv / 中文字体 / Graphviz 时也能画图，画图的 skill 都要有
PLOT_REQUIRED = ["scripts/run_plot.sh", "PingFang SC", "没有 `dot` 时"]
# 只写一种字体时，macOS 上找不到，图上中文显示成方框
PLOT_FORBIDDEN = ['["Noto Sans CJK SC"]', "uv run --with matplotlib python 脚本.py"]
OLD_ROOT_ITEMS = ["SKILL.md", "agents", "evals", "scripts"]


class Checker:
    def __init__(self):
        self.count = 0
        self.failures = []

    def check(self, ok, target, reason):
        self.count += 1
        if not ok:
            self.failures.append(f"FAIL {target}: {reason}")
        return ok


def frontmatter(text):
    """Return the lines between the first two '---' lines, or None."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return lines[1:i]
    return None


def check_skill(c, skill):
    info = SKILLS[skill]
    base = ROOT / skill
    skill_md = base / "SKILL.md"
    if not c.check(skill_md.is_file(), skill, "SKILL.md 不存在"):
        return
    text = skill_md.read_text(encoding="utf-8")

    fm = frontmatter(text)
    if c.check(fm is not None, skill, "SKILL.md 没有 frontmatter"):
        c.check(f"name: {skill}" in fm, skill, f"frontmatter 缺少 name: {skill}")
        desc = next((l for l in fm if l.startswith("description:")), "")
        for needle in (info["call"], skill, "从零教我"):
            c.check(needle in desc, skill, f"description 缺少「{needle}」")

    plots = skill in PLOTTING_SKILLS
    for phrase in REQUIRED_PHRASES[skill] + (PLOT_REQUIRED if plots else []):
        c.check(phrase in text, skill, f"SKILL.md 缺少「{phrase}」")
    for phrase in FORBIDDEN_PHRASES[skill] + PLOT_FORBIDDEN + RETIRED_NAMES:
        c.check(phrase not in text, skill, f"SKILL.md 不应出现「{phrase}」")
    for other in SKILLS:
        if other != skill:
            c.check(other not in text, skill, f"SKILL.md 不应引用 {other}")

    yaml_path = base / "agents" / "openai.yaml"
    if c.check(yaml_path.is_file(), skill, "agents/openai.yaml 不存在"):
        y = yaml_path.read_text(encoding="utf-8")
        c.check(f'display_name: "{info["display"]}"' in y, skill,
                f'openai.yaml 缺少 display_name: "{info["display"]}"')
        c.check(f"${skill}" in y, skill, f"openai.yaml 缺少 ${skill}")

    evals_path = base / "evals" / "evals.json"
    if c.check(evals_path.is_file(), skill, "evals/evals.json 不存在"):
        try:
            data = json.loads(evals_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            c.check(False, skill, f"evals.json 解析失败：{e}")
            data = None
        if data is not None:
            evals = data.get("evals", [])
            c.check(data.get("skill_name") == skill, skill, f"evals.json 的 skill_name 不是 {skill}")
            c.check(len(evals) >= 4, skill, f"evals 只有 {len(evals)} 条，至少要 4 条")
            ids = [e.get("id") for e in evals]
            c.check(len(ids) == len(set(ids)), skill, "evals 的 id 有重复")
            call_nospace = info["call"].replace(" ", "")
            non_trigger = [e for e in evals if "不触发" in e.get("expected_output", "")]
            c.check(len(non_trigger) >= 1, skill, "evals 缺少「不触发」用例")
            for e in evals:
                if e in non_trigger:
                    continue
                c.check(call_nospace in e.get("prompt", ""), skill,
                        f"eval {e.get('id')} 的 prompt 没有点名「{call_nospace}」")

    if plots:
        for rel in SHARED_SCRIPTS:
            c.check((base / rel).is_file(), skill, f"{rel} 不存在")
    else:
        c.check(not (base / "scripts").exists(), skill, "不画图，不应有 scripts/")


def check_cross(c):
    ref = ROOT / "exam-tutor"
    for skill in PLOTTING_SKILLS:
        if skill == "exam-tutor":
            continue
        for rel in SHARED_SCRIPTS:
            a, b = ref / rel, ROOT / skill / rel
            same = a.is_file() and b.is_file() and a.read_bytes() == b.read_bytes()
            c.check(same, skill, f"{rel} 与 exam-tutor 的不一致")
    for item in OLD_ROOT_ITEMS:
        c.check(not (ROOT / item).exists(), "root", f"根目录不应再有 {item}")

    readme = ROOT / "README.md"
    if c.check(readme.is_file(), "README.md", "不存在"):
        text = readme.read_text(encoding="utf-8")
        for info in SKILLS.values():
            c.check(info["call"] in text, "README.md", f"缺少「{info['call']}」")
        c.check("零基础教学 skill" in text, "README.md", "缺少「零基础教学 skill」已拆分的说明")
        for phrase in README_REQUIRED:
            c.check(phrase in text, "README.md", f"安装说明缺少「{phrase}」")
        c.check("~/.claude/skills/zero-basics-tutor" not in text, "README.md",
                "仍有旧安装路径 ~/.claude/skills/zero-basics-tutor")


def main(argv):
    targets = argv or list(SKILLS)
    unknown = [t for t in targets if t not in SKILLS]
    if unknown:
        print(f"未知的 skill：{', '.join(unknown)}；可选：{', '.join(SKILLS)}", file=sys.stderr)
        return 2
    c = Checker()
    for skill in targets:
        check_skill(c, skill)
    if not argv:
        check_cross(c)
    if c.failures:
        print("\n".join(c.failures))
        return 1
    print(f"OK: {c.count} checks")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
