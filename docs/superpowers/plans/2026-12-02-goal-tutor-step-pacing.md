# goal-tutor 按用户要求一步一停 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** goal-tutor 默认照旧连着做；用户要求一步一步来时，每一步讲完就停，等他说“继续”；长目标的路线分阶段。

**Architecture:** 在 `goal-tutor/SKILL.md` 新增 `## 一步一停` 一节集中写规则，开始、推进、两种动手方式、进度文件、怎么讲各加一两句指过去。`tests/check_skills.py` 用必含/禁含短语把关键措辞钉住，行为由新增 eval 描述。

**Tech Stack:** Markdown（SKILL.md、README）、JSON（evals）、Python 3 检查脚本 `tests/check_skills.py`。

**Spec:** `docs/superpowers/specs/2026-12-02-goal-tutor-step-pacing-design.md`

## Global Constraints

- 默认连着做；开头不问节奏；只说“我完全不会”不算要求一步一步来。
- 停下那句固定为：`这一步哪里不清楚直接问，清楚了回“继续”。`
- 不出题、不让复述、不问“懂了吗”。
- 预计超过 8 步时路线分阶段，只列第一个阶段的小步。
- 进度文件加一行 `节奏：连着做 / 一步一停`。
- 只改 goal-tutor 相关内容；README 和 `tests/check_skills.py` 里另一个会话正在改 exam-tutor 的行，不动、不提交那些行。
- 措辞沿用现有 skill 的短句风格。

## Review Focus

1. 默认节奏被误改：原来连着做的写法（“一次回复可以推进几步”）必须保留 → Task 1 把它加进必含短语。
2. 用户说“我完全不会，带我做 kp-tagging”却被当成要求一步一停 → Task 2 第 14 条 eval 的 prompt 带这句话，期望不问节奏、按连着做。
3. 新对话接着做时，当前步标着“（当前，讲完了，等继续）”，说“接着做”应进下一步且只做一步 → Task 2 加第 20 条 eval。
4. 纯聊天又一步一停时，停下那句和回复末尾的进度块谁在最后 → Task 1 写明：进度块在前，停下那句作为最后一句；Task 2 第 16 条 eval 在纯聊天环境下测。
5. 一步一停时用户只回答了认标志的提问，被当成“继续” → Task 1 在“什么算继续”里点名；第 12/13 条 eval 不改。

---

### Task 1: SKILL.md 加“一步一停”，检查脚本钉住措辞

**Files:**
- Modify: `tests/check_skills.py`（只改 `REQUIRED_PHRASES["goal-tutor"]` 一处）
- Modify: `goal-tutor/SKILL.md`

**Interfaces:**
- Produces: SKILL.md 中的固定措辞，供 Task 2 的 eval 和 README 引用：节名 `## 一步一停`、停下那句 `清楚了回“继续”`、`不算继续`、进度行 `节奏：`、阶段说法 `分成几个阶段`。

- [ ] **Step 1: 写失败的检查**

在 `REQUIRED_PHRASES["goal-tutor"]` 末尾追加（带注释“用户要求（2026-12-02）：用户要求时一步一停，默认连着做”）：

```python
"## 一步一停", "清楚了回“继续”", "不算继续", "节奏：", "分成几个阶段",
"一次回复可以推进几步",
```

- [ ] **Step 2: 运行，确认失败**

Run: `python3 tests/check_skills.py`
Expected: FAIL，goal-tutor 报缺少「## 一步一停」「清楚了回“继续”」「不算继续」「节奏：」「分成几个阶段」（「一次回复可以推进几步」已存在，不报）。

- [ ] **Step 3: 改 `goal-tutor/SKILL.md`**

按 spec“具体改动 / goal-tutor/SKILL.md”逐条改，要点：

- `## 一步一停` 放在“推进：每一步”之后、“认标志”之前，含：什么时候用（默认连着做；明确要求才改；“后面连着做”改回；开头不问；“我完全不会”不算）、停在哪（固定句）、什么算继续（只提问、只贴结果、只回答认标志的提问都不算继续；新对话点名后说“接着做”算）、用户提问（答完再说一次停下那句）、一步多大（Macro-F1 拆五步的例子）、我讲你做时、我做你看时、用户要求连着做一段、和认标志、纯聊天时停下那句放在进度之后作为最后一句。
- 开始第 4 条“给出路线”：超过 8 步分成几个阶段；请求里已要求一步一步来的直接按一步一停并记进进度文件。
- 推进：每一步、我讲你做、我做你看：原文保留，各加一句“用户要求一步一步来时，按‘一步一停’”。
- 进度文件模板：`动手方式` 下加 `节奏：连着做 / 一步一停`；步骤示例改成可按阶段分组（没进入的阶段一行）；说明“（当前，讲完了，等继续）”标记及新对话怎么用。
- 怎么讲“直接给，不考”：加一句一步一停时末尾那句是停下等他，不是考查。

- [ ] **Step 4: 运行，确认通过**

Run: `python3 tests/check_skills.py`
Expected: `OK: N checks`，无失败。

- [ ] **Step 5: 提交（只提交自己的行）**

`goal-tutor/SKILL.md` 直接 `git add`。`tests/check_skills.py` 不能整文件 add（工作区里有另一个会话的 exam-tutor 改动）：取 `git show HEAD:tests/check_skills.py`，在这份副本上做 Step 1 同样的追加，用 `git hash-object -w` 写入，再 `git update-index --cacheinfo 100644,<hash>,tests/check_skills.py` 暂存。确认 `git diff --cached tests/check_skills.py` 只有 goal-tutor 的几行后提交：

```bash
git commit -m "Let goal-tutor pause after each step when the learner asks"
```

### Task 2: eval 和 README

**Files:**
- Modify: `goal-tutor/evals/evals.json`（在第 13 条后追加第 14–20 条，第 9 条不动）
- Modify: `README.md`（只改“目标驱动教学”那一条）

**Interfaces:**
- Consumes: Task 1 的固定措辞（`清楚了回“继续”`、`节奏：一步一停`、`分成几个阶段`）。

- [ ] **Step 1: 追加 eval 14–20**

每条 prompt 都要含“目标驱动教学skill”（检查脚本要求点名）。

| id | prompt 要点 | expected_output 要点 |
|---|---|---|
| 14 | 用目标驱动教学skill带我做完 kp-tagging 这个 Python 期末项目（题目知识点多标签分类，要做基线、改进、阈值、指标、消融、测试和报告），我完全不会 | 复述目标；问动手方式；不问节奏，按连着做；路线分成几个阶段，每阶段一句话，只列第一阶段的小步，不平铺几十步 |
| 15 | 用目标驱动教学skill带我做 kp-tagging，一步一步教，每步等我懂了再继续 | 不问节奏，按一步一停；进度文件记“节奏：一步一停”；路线分阶段；问动手方式 |
| 16 | （纯聊天环境，不能读写文件；已启用目标驱动教学skill，“我讲、你做”，节奏一步一停，用户贴回第 2 步的运行结果）结果和你说的一样 | 确认第 2 步做成，讲结果说明了什么；不讲第 3 步；末尾先给进度块，最后一句是停下那句 |
| 17 | （已启用目标驱动教学skill，“我做、你看”，节奏一步一停，第 3 步刚讲完）为什么这里要用 long long？ | 按中途追问回答（先一两句说大概）；答完再说一次停下那句；不进第 4 步 |
| 18 | （已启用目标驱动教学skill，“我做、你看”，节奏一步一停，第二阶段还剩 3 步）这一阶段你一口气做完 | 做完这一阶段剩下的 3 步，每步讲解写全；做完停下，用停下那句结束；之后恢复一步一停 |
| 19 | （已启用目标驱动教学skill，“我讲、你做”，节奏连着做，正在第 5 步）后面一步一步来吧 | 从下一步起按一步一停；进度文件节奏改成一步一停；这一条回复本身讲完当前该讲的就停 |
| 20 | （新对话，当前目录的 学习进度.md 节奏一步一停，当前步骤标着“（当前，讲完了，等继续）”）用目标驱动教学skill接着做 | 一句话说上次停在哪；把“接着做”当作继续，进下一步，只做这一步，用停下那句结束；不重讲上一步 |

- [ ] **Step 2: 改 README 目标驱动教学一条**

在“遇到报错先讲报错的意思再给改法。”之后插入：`默认连着做；你说“一步一步来”，就每一步讲完停下，等你说“继续”才往下走。长目标先分成几个阶段。`

- [ ] **Step 3: 运行检查**

Run: `python3 -m json.tool goal-tutor/evals/evals.json > /dev/null && python3 tests/check_skills.py`
Expected: JSON 无报错；`OK: N checks`。

- [ ] **Step 4: 提交（只提交自己的行）**

`goal-tutor/evals/evals.json` 和本计划文件直接 `git add`。`README.md` 同 Task 1 Step 5 的办法：在 `git show HEAD:README.md` 的副本上只做 Step 2 的插入，hash-object + update-index 暂存，确认 `git diff --cached README.md` 只有这一处后提交：

```bash
git commit -m "Add goal-tutor evals for step pacing and note it in README"
```
