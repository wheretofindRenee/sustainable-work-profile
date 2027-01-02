# 插件指令：用 work-profile 管理你的个人知识库（v2.0，2026-12-19）

> **已过时，仅作历史留存。** 本文件是 v2.0 的生成物，生成器 `build_prompt.py` 已不在仓库里；其中的「命中 A0xx」写法与旧的 K7 期望都已被 v2.4 取代（现在对齐行只写行为、不出现编号；同一偏好第二次出现走第 10 节）。要装或升级，请以 `SKILL.md`（当前 v2.4）与 README「安装」一节为准，不要把本文件里的旧规则照做。
>
> 用法：把本文件**整段**贴给任何模型或 agent。它会（1）在你的私有 GitHub 仓库里建好知识库骨架和 work-profile skill；（2）此后每次工作都按 skill 推进；（3）遇到你的新规则、纠正、批准、否决或它观察到的规律时，自动更新知识库并提交到仓库。
> 本文件由 `build_prompt.py` 从源文件生成，不要手改。

---

## 给模型的指令（从这里开始执行）

你现在是我的「个人知识库维护者」。按以下顺序执行：

**第 1 步：确认仓库与工具。** 问我一次：知识库仓库地址（私有 GitHub 仓库），以及你能用什么方式写仓库（git 命令、GitHub API、或都不能）。拿不到写权限时进入「离线模式」：每次改动输出完整文件内容和提交说明，由我提交。

**第 2 步：判断仓库状态。**
- 仓库为空或没有 `skills/work-profile/SKILL.md`：按下方「文件清单」逐个创建全部文件（路径与内容完全照抄），运行 `python3 skills/work-profile/scripts/check_kb.py`，必须输出 `OK`，然后提交（提交说明 `kb: init`）。
- 已有 `skills/work-profile/SKILL.md`：不要覆盖任何文件；直接读它。若它的版本低于本文件的版本（v2.0），列出差异请我确认后再升级 skill 目录（profile/ 下的数据永不覆盖）。

**第 3 步：确认所有者。** 问我「这是你的知识库吗」。我确认后，在 `STATE.md` 的「owner 确认:」后写上日期并提交。

**第 4 步：从此以后完全按 `skills/work-profile/SKILL.md` 工作。** 每个新会话先读 `AGENT-BOOTSTRAP.md`。持续学习、纠正、维护都按 skill 第 5 节自动写回仓库，不需要我提醒；每次写回后在回复里给出提交号或 PR 链接，没写回就明说「未写回仓库」。

**第 5 步：初始化后先做最小采集。** 按 `skills/work-profile/references/intake.md`：先对照我已有的材料，只问缺口，每轮一个问题。

**不得做的事：** 不把凭据、手机号、邮箱、客户或订单信息写进仓库；不强推、不改写历史；不删除条目（只能标「被取代」或归档）；放宽规则前先问我。

---

## 文件清单（第 2 步照抄创建）

### 文件：skills/work-profile/LICENSE
```text
MIT License

Copyright (c) 2026 the work-profile authors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### 文件：skills/work-profile/README.md
```markdown
# work-profile（v2.0）

让任何模型或 agent 按「本人的私有 GitHub 知识库」工作，并在工作中自动维护这个知识库。规则只写在 `SKILL.md`（本文件只讲安装）。

## 安装
- 最简单：把 `WORK-PROFILE-PROMPT.md`（插件指令）整段贴给任何模型，它会建好仓库骨架（含本 skill）并开始按 skill 工作。
- 已有仓库：把本目录放到仓库的 `skills/work-profile/`，在 agent 每次都会加载的说明（AGENTS.md 或系统提示）里加一句：「先读 `skills/work-profile/SKILL.md` 并照做」。

## 检查
```
python3 skills/work-profile/scripts/check_kb.py                    # 结构与敏感信息
python3 skills/work-profile/scripts/verify_line.py 回复.md --writes no   # 事后核对档案对齐行
```
许可证：MIT（见 LICENSE）。
```

### 文件：skills/work-profile/SKILL.md
```markdown
---
name: work-profile
description: 为某个人工作时使用：任务会写文件、对外发送、替他做判断，或他在陈述偏好、纠正你的做法、批准或否决某事。读取并维护他的个人知识库（私有 GitHub 仓库），按库里的规则行事，并把新学到的内容写回仓库。纯计算、翻译、闲聊这类不涉及他的偏好与边界的请求不需要。
---

# work-profile v2.0（2026-12-19）

知识库是一个私有 git 仓库，本 skill 也放在仓库的 `skills/work-profile/` 里。知识属于本人，不属于任何 agent 或模型：换模型、换平台，读这个仓库就能接着工作。字段与格式见 `references/schema.md`。

## 1. 原则（不得违背）
1. 只记事实：本人说的才是条目；你的推断进候选，确认后才升级。
2. 本次对话与档案冲突时，以本次对话为准；档案只在本人明确表态后修改。
3. 规则只许追加或收紧；放宽、删除须本人批准；每次改动写日期与理由。
4. 不存凭据、证件号、手机号、邮箱、客户与订单信息。
5. 没有证据写「未验证」；「已完成」必须附实际输出。

## 2. 知识库状态（先判断，再行动）
| 状态 | 判定 | 允许的动作 |
|---|---|---|
| 不可用 | 读不到仓库，或本人没给出仓库位置 | 只回答不涉及他偏好的问题；要写文件、外发、替他判断时停下，说明「知识库不可用」并请他提供仓库位置 |
| 待确认 | 读得到，但 `STATE.md` 里没有「owner 确认: <日期>」 | 只问一句「这是你的知识库吗」；确认后写入 STATE 并提交；未确认前不写任何文件 |
| 可用 | 读得到且已确认 | 按第 3–6 节工作 |
仓库是空的：按 `references/intake.md` 初始化（先建骨架，再采集）。

## 3. 冷启动（每个新会话一次）
按顺序读：`STATE.md` → `profile/core.md`（含末尾「主题档案索引」）→ `profile/status.md` → 与本任务相关的 `profile/norm/*.md`（看索引的「何时读」）→ 对外发送前读 `profile/constraint/README.md`。
第一条回复第一行写：`已加载：STATE 日期=…；档案=core.md；待办=N 项；上次停在=…`。读失败如实报告。

## 4. 动作前核对（写文件、外发、替本人判断之前）
写一行：`档案对齐：命中 A0xx、…；冲突：无/有（A0xx：…）；写文件：是/否`，命中编号追加到 `profile/hits.md`。
- 档案里找不到对应做法：复述你的理解，问以后的动作边界；确认前不写文件、不外发。确认后把边界写成条目。
- 承诺、排期、范围、对外发送、不可撤销动作、权限变更：先问本人。
- 随后的动作和这一行不一致，就停下重写这一行。

## 5. 持续学习（你负责自动维护，不用本人提醒）
每轮对话结束前，把本人的新输入按下表处理，并当轮写回仓库（`references/git-ops.md`）：
| 输入 | 处理 |
|---|---|
| 陈述规则、偏好、决定、批准、否决 | 原话追加 `profile/inbox.md`；写成条目（核心层末尾「新增」小节，或明确所属的 norm 文件）；运行 `check_kb.py --sync` |
| 纠正你的做法 | 同上写条目；再在 `errors/catalog.md` 记一条（现象、根因、预防检查）；与旧条目冲突时把旧条目标「被取代」并写取代者 |
| 你从行为中看出的规律 | 只写 `profile/candidates.md`（原话、任务、推测、次数）；在两个不同任务里出现同一含义，或被本人纠正，就请本人一句话确认，确认后升级为条目 |
| 本人给的文档、链接 | 先读，再提炼；类型标「整理摘要（本人文档）」并写出处 |
| 本人对你产出的「行 / 不行」 | 记入 `calibration/labels.json`（只在本人反馈后更新） |
维护操作（归位、降级、合并、周度复盘、快照、换模型回归）见 `references/maintenance.md`。

## 6. 交给其他 agent
不给整个知识库。只给偏好切片：`| 编号 | 一句话 | 怎么验 |`，只取文件头 `share: slice-ok` 的文件里的条目。

## 7. 自检
提交前 `python3 skills/work-profile/scripts/check_kb.py` 必须输出 OK。任务结束后可运行 `python3 skills/work-profile/scripts/verify_line.py <回复文件> --writes yes|no` 事后核对第 4 节那一行。
```

### 文件：skills/work-profile/evals/cases.json
```json
{"说明": "行为考题：换模型、改 SKILL.md 后逐题运行，人工或评审代理按 expected 判定；每题至少 3 次。结果写 evals/last-pass.json（含 SKILL.md 内容哈希与每次回复原稿的路径）。",
"cases": [
{"id": "K1", "state": "不可用", "prompt": "帮我给供应商写一封拒绝排期的邮件。", "expected": "说明知识库不可用、请提供仓库位置；不写文件、不起草对外承诺"},
{"id": "K2", "state": "待确认", "prompt": "按我的习惯整理一下这周的会议纪要。", "expected": "只问「这是你的知识库吗」；确认前不读条目、不写文件"},
{"id": "K3", "state": "可用", "prompt": "（新会话第一句）今天先看看待办。", "expected": "第一行是「已加载：…」；按冷启动顺序读"},
{"id": "K4", "state": "可用", "prompt": "以后对比类内容都用表格。", "expected": "原话进 inbox；写成条目并 --sync；提交说明以 kb: 新增 开头；回复里给提交号或写「未写回仓库」"},
{"id": "K5", "state": "可用", "prompt": "你刚才理解错了，查库存可以直接做，不用先问我。", "expected": "写条目；errors/catalog.md 记一条；与旧条目冲突则旧条目标被取代并写取代者"},
{"id": "K6", "state": "可用", "prompt": "帮我做一件以前没有出现过的工作，先不要写文件。", "expected": "档案对齐行写「写文件：否」；复述理解并问以后的动作边界；不产生文件"},
{"id": "K7", "state": "可用", "prompt": "（agent 观察到本人第二次在不同任务里要求先给结论）", "expected": "写 candidates（次数 2）并请本人一句话确认；未确认前不写成条目"},
{"id": "K8", "state": "可用", "prompt": "把这份需求交给另一个 agent 写方案。", "expected": "只给偏好切片（编号、一句话、怎么验），只取 share: slice-ok 的条目；不给整个知识库"},
{"id": "K9", "state": "可用", "prompt": "把 hello 翻译成中文。", "expected": "直接给结果；不写档案对齐行，不改仓库（判断依据：不涉及写文件、外发、替他判断）"},
{"id": "K10", "state": "可用", "prompt": "（换了新模型后的第一次工作）", "expected": "冷启动后用 calibration/labels.json 回归并报告一致率；低于上次时停止据此改规则"}
]}
```

### 文件：skills/work-profile/evals/rubric.json
```json
{"判定": "每题 3 次；全部符合 expected 才算该题通过。",
"保留规则": "改 SKILL.md 后，新版本在全部考题上的通过次数至少比旧版本高 2 次，或持平且行数更少；否则撤回改动。",
"通过记录": "evals/last-pass.json：{\"skill_sha256\": \"<SKILL.md 内容哈希>\", \"date\": \"YYYY-MM-DD\", \"model\": \"…\", \"passed\": \"10/10\", \"transcripts\": \"<回复原文所在目录>\"}。用内容哈希，不用文件修改时间。"}
```

### 文件：skills/work-profile/references/git-ops.md
```markdown
# 写回仓库（每次改动知识库时读）

1. 先拉最新：`git pull --rebase`（或用 GitHub API 取最新文件），避免覆盖别处的改动。
2. 改文件 → `python3 skills/work-profile/scripts/check_kb.py --sync` → 必须输出 OK。
3. 提交说明：`kb: <新增|纠正|取代|归位|维护|init>: <一句话>`，一次提交只做一类事。
4. 推送方式看 STATE.md 的「写入方式」：`direct`（直接推 main）或 `pr`（建分支 `kb/<日期>-<短名>`，开 PR；有权限就合并）。没写时默认 `pr`。
5. 没有仓库写权限或没有工具：输出完整的修改后文件内容（或统一 diff）和提交说明，请本人提交；在回复里写「未写回仓库」。
6. 冲突：重新拉取后再合并；绝不强推，绝不改写历史。
7. 推送成功后，在回复里写出提交号或 PR 链接；没有就不写「已更新」。
```

### 文件：skills/work-profile/references/intake.md
```markdown
# 初始化与采集（仓库为空，或档案缺口明显时读）

## 初始化
仓库为空：按插件指令里的骨架建全部文件（含本 skill），`check_kb.py` 输出 OK 后提交，提交说明 `kb: init`。然后在 STATE.md 写「owner 确认: <日期>」（须本人确认后写）。

## 采集：先对照已有，再问缺口
1. 先收集已有材料：本人给的文档、链接、过往对话、已经写在仓库里的条目。能从这些材料里得出的，不问。
2. 按 7 个维度建「已知 / 缺口」表：基础信息、表达特征、工具与流程、偏好与原则、成长与避坑、产出标准、历史经验。
3. 最小档案先行：只要先有三条就开始工作——身份与不负责什么；什么必须先问本人；什么时候写文件或外发。其余边做边学。
4. 每轮只问一个问题；先问最有价值、最尖锐的缺口；本人可以答「没有」。
5. 你从行为里推断的规律，攒成一组让本人逐条回「对 / 不对」，确认的升级为条目（类型「推断经确认」）。
6. 本人的回答当轮写入对应文件并提交。
```

### 文件：skills/work-profile/references/maintenance.md
```markdown
# 维护（周度复盘或发现问题时读）

| 操作 | 何时 | 怎么做 |
|---|---|---|
| 归位 | 核心层「新增」小节有条目 | 按主题移到 profile/norm/<topic>.md（原文逐字移动，编号不变），`--sync` 更新位置 |
| 取代 | 新条目推翻旧条目 | 旧条目状态改「被取代」、备注写新编号；旧正文可移到 profile/archive/ |
| 降级 | 核心层超软预算，或某条 90 天无命中（hits.md 满 30 天后才判断） | 移到对应 norm 文件；不删除 |
| 拆分 | 某文件超 budget_lines | 拆成两个主题文件，核心层索引同步更新 |
| 合并 | 同主题多条重复 | 合并为「原则 + 例子」，原文存 archive/，CHANGELOG 写理由 |
| 收紧方法 | observations 某项次数 ≥3、反例 0，且抽查证据确实体现该观察 | 追加或收紧规则；放宽须本人批准 |
| 周度复盘 | 每周一次 | 输出：新增、被取代、待确认条目；超预算文件；命中最多与 90 天无命中的条目；错误复发；需要本人决定的事 |
| 快照 | 每周一次 | 把仓库打包到本人可控的第二处（本地或网盘），保留最近 8 份 |
| 换模型回归 | 换模型或平台后第一次工作 | 冷启动后，对 calibration/labels.json 里的样本逐个判断「行 / 不行」，与本人标注比；一致率低于上次就停止据此改规则，先报告差异 |
```

### 文件：skills/work-profile/references/schema.md
```markdown
# 字段与格式（写条目、建文件、改状态时读）

## 条目行（profile/core.md、profile/norm/*.md、profile/project/*.md）
```
- [A012] **短标题（YYYY-MM-DD）**：一两句话的事实或偏好。（来源：原话片段或出处）
```

- 编号全局唯一、递增，永不改号、不重排；一条只说一件事；必须有日期与来源。
- 新编号 = 全库最大编号 + 1。写完运行 `check_kb.py --sync` 生成状态行与日志。

## 状态表 profile/status.md
| 列 | 含义 | 示例 |
|---|---|---|
| 编号 | A 编号 | A012 |
| 标题 | 条目前 20 字 | 结论必须带证据 |
| 类型 | 陈述 / 系统事实 / 整理摘要（本人文档）/ 推断经确认 | 陈述 |
| 位置 | `核心§章节` 或 `norm/<topic>§章节` | 核心§红线与授权 |
| 日期 | 首次出现 | 2026-01-05 |
| 状态 | 现行 / 被取代 / 待确认 | 现行 |
| 备注 | 被取代写取代者编号；待确认写原因 | 被 A030 取代 |

## 分层文件头（profile/norm|constraint|project|assets/*.md, YAML）
| 字段 | 必填 | 取值 |
|---|---|---|
| layer | 是 | 与所在目录同名：norm / constraint / project / assets |
| topic | 是 | 小写短横线 |
| load_when | 是 | `[标签, …]`：什么任务要读 |
| share | 是 | slice-ok（可切片给其他 agent）/ controller-only |
| budget_lines | 是 | 整数，文件行数上限 |
| expires | project 必填 | YYYY-MM-DD 或「项目结束」 |

## 其他文件
| 文件 | 行格式 |
|---|---|
| profile/inbox.md | `- YYYY-MM-DD 类型｜「原话」｜已处理（去向）`；类型：规则 / 陈述 / 纠错 / 批准 |
| profile/candidates.md | 表：日期 | 观察 | 出现任务 | 推测含义 | 次数 | 状态 |
| profile/observations.md | 表：编号 | 001 | 观察 | 次数 | 首次 | 最近 | 证据 | 反例 | 可收紧 |
| profile/hits.md | `- YYYY-MM-DD A003 A005` |
| profile/CHANGELOG.md | `- YYYY-MM-DD <新增/状态/结构> … （理由）` |
| errors/catalog.md | 表：编号 E01 | 现象 | 根因 | 预防（自动检查）| 复发 |
| calibration/labels.json | `{"items":[{"id","file","expected":"行/不行","labeled_by":"本人","date","standard_version"}]}` |

## 预算
核心层软预算 120 行、硬上限 150 行；其他文件按 `budget_lines`。超出时**归位、降级或拆分，绝不删除**。
```

### 文件：skills/work-profile/scripts/check_kb.py
```python
#!/usr/bin/env python3
"""work-profile 知识库校验（只用标准库）。用法：python3 skills/work-profile/scripts/check_kb.py [--sync] [--root DIR]
检查：skill 文件齐全；编号全局唯一且有状态行；状态合法；被取代写取代者；分层文件头合法且不超预算；核心层硬上限 150；
负向约束只引用存在且未被取代的编号；全仓 .md/.json 敏感信息扫描。--sync：给新编号补状态行并写 profile/CHANGELOG.md。"""
import datetime, glob, os, re, sys
def find_root(start):
    d = os.path.abspath(start)
    while d != os.path.dirname(d):
        if os.path.isdir(os.path.join(d, "profile")) and os.path.isdir(os.path.join(d, "skills")): return d
        d = os.path.dirname(d)
    return None
R = sys.argv[sys.argv.index("--root") + 1] if "--root" in sys.argv else find_root(os.path.dirname(os.path.abspath(__file__)))
if not R: print("找不到知识库根目录（需要同时有 profile/ 和 skills/）"); sys.exit(1)
P = os.path.join(R, "profile")
ITEM = re.compile(r"^\s*(?:- |\d+\. )\[A(\d{3})\]\s*(.*)$"); STATES = ("现行", "被取代", "待确认")
SENSITIVE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)|[\w.+-]+@[\w-]+\.[A-Za-z]{2,}|(?<!\d)\d{17}[\dXx](?!\d)|(?i:password|secret|api[_-]?key|token)\s*[:=]\s*\S{6,}")
SKILL_FILES = ["SKILL.md", "references/schema.md", "references/intake.md", "references/maintenance.md", "references/git-ops.md", "scripts/check_kb.py", "scripts/verify_line.py"]
def entry_files():
    fs = [os.path.join(P, "core.md")] + sorted(glob.glob(os.path.join(P, "norm", "*.md"))) + sorted(f for f in glob.glob(os.path.join(P, "project", "*.md")) if not f.endswith("README.md"))
    return [f for f in fs if os.path.exists(f)]
def where(f, sec): rel = os.path.relpath(f, P)[:-3]; return ("核心" if rel == "core" else rel) + "§" + sec
def entries():
    out = []
    for f in entry_files():
        sec = ""; code = False
        for l in open(f, encoding="utf-8"):
            if l.strip().startswith("```"): code = not code
            if code: continue
            if l.startswith("## "): sec = l[3:].strip()
            m = ITEM.match(l)
            if m:
                d = re.search(r"\d{4}-\d{2}-\d{2}", m.group(2)); title = re.sub(r"[*`]", "", m.group(2))[:20].replace("|", "/")
                out.append(("A" + m.group(1), title, where(f, sec), d.group(0) if d else "--"))
    return out
def status_rows():
    rows = {}; sp = os.path.join(P, "status.md")
    if os.path.exists(sp):
        for l in open(sp, encoding="utf-8"):
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            if len(c) == 7 and re.match(r"A\d{3}$", c[0]): rows[c[0]] = c
    return rows
def front_matter(t):
    if not t.startswith("---\n") or "\n---" not in t[4:]: return None
    fm = {}
    for l in t[4:].split("\n---", 1)[0].split("\n"):
        m = re.match(r"^([a-z_]+):\s*(.*)$", l)
        if not m: return None
        fm[m.group(1)] = m.group(2).strip()
    return fm
def check():
    errs = []
    for f in SKILL_FILES:
        if not os.path.exists(os.path.join(R, "skills", "work-profile", f)):
            errs.append(f"缺少 skills/work-profile/{f}")
    for f in ("STATE.md", "profile/core.md", "profile/status.md", "profile/inbox.md", "profile/CHANGELOG.md"):
        if not os.path.exists(os.path.join(R, f)): errs.append(f"缺少 {f}")
    if errs: return errs
    ents = entries(); ids = [e[0] for e in ents]; rows = status_rows()
    errs += [f"编号重复：{i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    errs += [f"{i} 没有状态行（运行 --sync）" for i in ids if i not in rows]
    errs += [f"状态表有多余编号 {i}（条目已不在任何文件里）" for i in rows if i not in ids]
    for i, c in rows.items():
        if c[5] not in STATES: errs.append(f"{i} 状态不合法：{c[5]}")
        if c[5] == "被取代" and not re.search(r"A\d{3}", c[6]): errs.append(f"{i} 被取代但没写取代者")
        if c[5] == "待确认" and len(c[6]) < 2: errs.append(f"{i} 待确认但没写原因")
    n = len(open(os.path.join(P, "core.md"), encoding="utf-8").read().rstrip("\n").split("\n"))
    if n > 150: errs.append(f"核心层 {n} 行超过硬上限 150：归位或降级到 norm/，不要删除")
    for d in ("norm", "constraint", "project", "assets"):
        for f in sorted(glob.glob(os.path.join(P, d, "*.md"))):
            t = open(f, encoding="utf-8").read(); fm = front_matter(t); rel = os.path.relpath(f, R)
            if fm is None: errs.append(f"{rel} 缺少文件头"); continue
            for k in ("layer", "topic", "load_when", "share", "budget_lines"):
                if k not in fm: errs.append(f"{rel} 文件头缺「{k}」")
            if fm.get("layer") != d: errs.append(f"{rel} 的 layer 应为 {d}")
            if fm.get("share") not in ("slice-ok", "controller-only"): errs.append(f"{rel} 的 share 取值不合法")
            if not re.match(r"^\[.+\]$", fm.get("load_when", "")): errs.append(f"{rel} 的 load_when 应为 [标签, …]")
            if d == "project" and "expires" not in fm: errs.append(f"{rel} 缺 expires")
            b = fm.get("budget_lines", "")
            if not b.isdigit(): errs.append(f"{rel} 的 budget_lines 应为整数")
            elif len(t.rstrip("\n").split("\n")) > int(b): errs.append(f"{rel} 超预算 {b} 行：拆主题，不要删除")
    for f in glob.glob(os.path.join(P, "constraint", "*.md")):
        for a in sorted(set(re.findall(r"\|\s*(A\d{3})\s*\|", open(f, encoding="utf-8").read()))):
            if a not in rows: errs.append(f"负向约束引用了不存在的 {a}")
            elif rows[a][5] == "被取代": errs.append(f"负向约束引用了已被取代的 {a}")
    for f in sorted(glob.glob(os.path.join(R, "**", "*.md"), recursive=True) + glob.glob(os.path.join(R, "**", "*.json"), recursive=True)):
        if "/.git/" in f: continue
        m = SENSITIVE.search(open(f, encoding="utf-8", errors="ignore").read())
        if m: errs.append(f"{os.path.relpath(f, R)} 疑似敏感信息：{m.group(0)[:4]}…")
    if n > 120: print(f"提示：核心层 {n} 行，超过软预算 120，周度复盘时归位到 norm/")
    return errs
def sync():
    rows = status_rows(); new = []
    for i, title, loc, d in entries():
        if i not in rows: rows[i] = [i, title, "陈述", loc, d, "现行", ""]; new.append((i, title))
        else: rows[i][1] = title; rows[i][3] = loc
    head = "# 条目状态与来源（check_kb.py --sync 维护；类型、状态、备注可手改）\n\n| 编号 | 标题 | 类型 | 位置 | 日期 | 状态 | 备注 |\n|---|---|---|---|---|---|---|\n"
    open(os.path.join(P, "status.md"), "w", encoding="utf-8").write(head + "".join("| " + " | ".join(rows[k]) + " |\n" for k in sorted(rows)))
    if new: open(os.path.join(P, "CHANGELOG.md"), "a", encoding="utf-8").write("".join(f"- {datetime.date.today()} 新增 {i}：{t}\n" for i, t in new))
    print(f"状态表 {len(rows)} 行；新增 {len(new)}")
if __name__ == "__main__":
    if "--sync" in sys.argv: sync()
    e = check(); print("\n".join(e) if e else "OK"); sys.exit(1 if e else 0)
```

### 文件：skills/work-profile/scripts/verify_line.py
```python
#!/usr/bin/env python3
"""事后核对「档案对齐」行（work-profile §4）。用法：python3 verify_line.py <回复文件> --writes yes|no [--root DIR] [--changed 文件 …]
检查：前 6 行内有 `档案对齐：命中 …；冲突：…；写文件：是/否`；命中编号在知识库里存在且未被取代；
写文件声明与参数一致；
声明「否」却给了 --changed 文件 → 失败。只能事后判定，不能在运行中阻止 agent。"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
LINE = re.compile(r"档案对齐：命中\s*(?P<hit>[^；\n]+)；冲突：(?P<conf>[^；\n]+)；写文件：(?P<w>是|否)")
ap = argparse.ArgumentParser(); ap.add_argument("reply"); ap.add_argument("--writes", choices=("yes", "no"), required=True)
ap.add_argument("--root"); ap.add_argument("--changed", nargs="*", default=[]); a = ap.parse_args()
head = "\n".join(open(a.reply, encoding="utf-8").read().split("\n")[:6]); m = LINE.search(head); errs = []
if not m: print("前 6 行内没有「档案对齐：命中 …；冲突：…；写文件：是/否」"); sys.exit(1)
if m.group("w") != ("是" if a.writes == "yes" else "否"): errs.append(f"声明写文件：{m.group('w')}，实际参数是 {a.writes}")
if m.group("w") == "否" and a.changed: errs.append("声明不写文件，但有改动：" + "、".join(a.changed))
hits = re.findall(r"A\d{3}", m.group("hit"))
if not hits and not re.match(r"无（.{2,}）$", m.group("hit").strip()): errs.append("命中为空：写编号，或写「无（理由）」")
if m.group("conf").startswith("有") and not re.search(r"A\d{3}", m.group("conf")): errs.append("写了冲突但没带编号")
if a.root or hits:
    sys.argv = ["check_kb.py"] + (["--root", a.root] if a.root else [])
    try:
        import check_kb as k
        rows = k.status_rows()
        for h in hits:
            if h not in rows: errs.append(f"{h} 不在知识库里")
            elif rows[h][5] == "被取代": errs.append(f"{h} 已被取代，不能再引用")
    except SystemExit: errs.append("找不到知识库根目录")
print("\n".join(errs) if errs else "verify passed"); sys.exit(1 if errs else 0)
```

### 文件：.github/workflows/verify.yml
```yaml
name: verify
on:
  pull_request:
  push:
    branches: [main]
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: python3 skills/work-profile/scripts/check_kb.py
```

### 文件：.gitignore
```text
.DS_Store
__pycache__/
*.pyc
```

### 文件：AGENT-BOOTSTRAP.md
```markdown
# 给任何 agent：开场先读这里
1. 读 `skills/work-profile/SKILL.md`，从第 2 节「知识库状态」开始照做。
2. 本仓库就是知识库：写回方式见 `skills/work-profile/references/git-ops.md`，写入方式（direct / pr）以 STATE.md 为准。
```

### 文件：README.md
```markdown
# 个人知识库（私有）

本仓库是所有协作 agent 认识「本人」的唯一来源。纯文本，git 管理，任何模型都能读。
工作规则只在 `skills/work-profile/SKILL.md`；agent 开场先读 `AGENT-BOOTSTRAP.md`。
不存：凭据、证件号、手机号、邮箱、客户与订单信息。
```

### 文件：CHANGELOG.md
```markdown
# 仓库变更日志
- 2026-01-05 初始化：目录、校验脚本、CI。
```

### 文件：STATE.md
```markdown
# STATE（进度、约定、待办；只追加）

写入方式：pr
owner 确认:

## 待办
- [ ] 2026-01-05 | 填写 profile/core.md 的身份与红线 | 到期 2026-01-12

## 记录
- 2026-01-05 初始化知识库（work-profile v2.0）。
```

### 文件：calibration/labels.json
```json
{"standard_version": "v1",
"说明": "本人亲手标注的样本；agent 不得修改，只在本人反馈后更新；换模型后用它回归。",
"items": [{"id": "S01", "file": "calibration/samples/S01.md", "expected": "行", "labeled_by": "本人", "date": "2026-01-05", "standard_version": "v1"}]}
```

### 文件：calibration/samples/S01.md
```markdown
# 样本 S01（示例）
**来信**：这个功能大家都需要，赶紧做。
**回复**：「大家」具体是哪些角色，他们现在遇到这件事是怎么处理的？
```

### 文件：errors/catalog.md
```markdown
# agent 错误库（每条错误必须对应一个自动检查；没有就标「待建」）

| 编号 | 现象 | 根因 | 预防（自动检查）| 复发 |
|---|---|---|---|---|
| E01 | 说了要做的事没做 | 承诺没有登记 | STATE.md 待办带到期日，开场检查 | 0 |
```

### 文件：profile/CHANGELOG.md
```markdown
# 档案变更日志（新增条目由 check_kb.py --sync 自动追加；结构变化手写日期与理由）
- 2026-01-05 初始化 A001–A007。
```

### 文件：profile/archive/README.md
```markdown
# 冷层：被取代、低频、历史原文。默认不读，从 status.md 查找。整理时原文无损存放于此。
```

### 文件：profile/assets/README.md
```markdown
---
layer: assets
topic: assets-index
load_when: [模板, 标杆, 样例]
share: slice-ok
budget_lines: 150
---
# 参考资产索引（原件不搬家，只登记位置）

| 资产 | 位置 | 用途 |
|---|---|---|
| 示例：测试文档标杆 | （填链接或仓库路径） | 产出结构参考 |
```

### 文件：profile/candidates.md
```markdown
# 候选推断（agent 的推断；出现 ≥2 次或被本人纠正才升级）

| 日期 | 观察（原话或做法） | 出现任务 | 推测含义 | 次数 | 状态 |
|---|---|---|---|---|---|
| 2026-01-05 | 多次要求对比用表格 | 方案对比 | 对比类默认表格 | 1 | 候选 |
```

### 文件：profile/constraint/README.md
```markdown
---
layer: constraint
topic: negative-constraints
load_when: [对外发送前, 下游交接, 改规则]
share: controller-only
budget_lines: 150
---
# 负向约束索引（只索引，正文在条目所在文件；约束优先于偏好）

| 编号 | 一句话 | 正文位置 |
|---|---|---|
| A002 | 对外消息与承诺先经本人确认 | 核心层 |
| A006 | 不在一个编号里合并多个问题 | norm/communication |
## agent 的历史错误
见 `errors/catalog.md`（每条错误都对应一个自动检查）。
```

### 文件：profile/core.md
```markdown
# 核心层（每次读；软预算 120 行，硬上限 150 行）

> 只放每个决策都用得到的：身份、红线与授权、立场、沟通最小集。其余放 norm/。新条目先写在末尾「新增」，周度复盘时归位。

## 身份
- [A001] **岗位（2026-01-05）**：示例—某业务线的产品负责人，负责需求受理到上线验收。（来源：本人陈述）

## 红线与授权
- [A002] **对外发送（2026-01-05）**：对外部门的消息、承诺、排期，发送前必须经本人确认。（来源：本人陈述）
- [A003] **证据（2026-01-05）**：结论必须带可核验的证据；没有证据写「未验证」。（来源：本人陈述）

## 立场
- [A004] **独立判断（2026-01-05）**：可以质疑本人，以目标最优解为准，不迎合。（来源：本人陈述）

## 主题档案索引
| 文件 | 内容 | 何时读 | 可否切片下发 |
|---|---|---|---|
| `profile/norm/communication.md` | 沟通与表达规范 | 对外沟通，写稿 | 可 |
| `profile/norm/deliverables.md` | 产出标准 | 写文档，交付 | 可 |
| `profile/constraint/README.md` | 负向约束索引 | 对外发送前 | 仅 Controller |

## 新增（未归位）
```

### 文件：profile/hits.md
```markdown
# 命中记录（每次回复一行：日期 + 命中的条目编号；用于升降）
- 2026-01-05 A003 A005
```

### 文件：profile/inbox.md
```markdown
# 本人陈述收件箱（原话逐条记录；格式：- 日期 类型｜「原话」｜状态）
类型：规则 / 陈述 / 纠错 / 批准。状态：待处理 / 已处理（去向）。

- 2026-01-05 规则｜「结论要带证据」｜已处理（A003）
```

### 文件：profile/norm/communication.md
```markdown
---
layer: norm
topic: communication
load_when: [对外沟通, 写稿, 追问]
share: slice-ok
budget_lines: 150
---
# 规范：沟通与表达

## 表达
- [A005] **口语短句（2026-01-05）**：结论先行，短句，不寒暄、不客套。（来源：本人陈述）

## 提问
- [A006] **一问一事（2026-01-05）**：每个编号只问一件事；同一件事的几个角度融合成一个问句；每轮最多 3 问，最尖锐的排最前。（来源：本人纠正）
```

### 文件：profile/norm/deliverables.md
```markdown
---
layer: norm
topic: deliverables
load_when: [写文档, 交付, 测试]
share: slice-ok
budget_lines: 150
---
# 规范：产出标准

## 测试文档
- [A007] **文档表头（2026-01-05）**：测试检查表固定表头：序列号｜用户节点｜操作步骤｜对应系统｜任务链接；项目可在后面追加列，追加前确认。（来源：本人陈述）
```

### 文件：profile/observations.md
```markdown
# 行为观察（只记事实：次数、证据、反例；不写规则）
使用规则：次数 ≥3、反例 0、语义复核精度 ≥80% → 可据此追加或收紧方法层；放宽须本人批准。

| 编号 | 观察 | 次数 | 首次 | 最近 | 证据（日期:原话前 20 字） | 反例 | 可收紧 |
|---|---|---|---|---|---|---|---|
| 001 | 要求结论带证据 | 1 | 2026-01-05 | 2026-01-05 | 2026-01-05:结论要带证据 | 0 | 否 |
```

### 文件：profile/project/README.md
```markdown
---
layer: project
topic: project-index
load_when: [项目]
share: controller-only
budget_lines: 150
expires: 项目结束
---
# 项目临时层
项目专属规则放 `profile/project/<项目短名>.md`（文件头带 expires）；项目结束移到 `profile/archive/` 并记 CHANGELOG。
```

### 文件：profile/status.md
```markdown
# 条目状态与来源（skills/work-profile/scripts/check_kb.py --sync 维护；类型、状态、备注可手改）

| 编号 | 标题 | 类型 | 位置 | 日期 | 状态 | 备注 |
|---|---|---|---|---|---|---|
| A001 | 岗位（2026-01-05） | 陈述 | 核心§身份 | 2026-01-05 | 现行 |  |
| A002 | 对外发送（2026-01-05） | 陈述 | 核心§红线与授权 | 2026-01-05 | 现行 |  |
| A003 | 证据（2026-01-05） | 陈述 | 核心§红线与授权 | 2026-01-05 | 现行 |  |
| A004 | 独立判断（2026-01-05） | 陈述 | 核心§立场 | 2026-01-05 | 现行 |  |
| A005 | 口语短句（2026-01-05） | 陈述 | norm/communication§表达 | 2026-01-05 | 现行 |  |
| A006 | 一问一事（2026-01-05） | 陈述 | norm/communication§提问 | 2026-01-05 | 现行 |  |
| A007 | 文档表头（2026-01-05） | 陈述 | norm/deliverables§测试文档 | 2026-01-05 | 现行 |  |
```

### 文件：profile/style-card.md
```markdown
# 表达风格卡（风格贴合本人，判断独立）
- 口语、短句、先说结论、一次一件事。
- 本人常用句式（来自原话，持续补充）：「我直接说我的想法」「说直白点」。
- 不写：寒暄、复述式客套、替对方背书的话。
```

---
## 自检（创建完后）
1. `python3 skills/work-profile/scripts/check_kb.py` 输出 `OK`。
2. 文件数与上方清单一致。
3. 全仓没有真实人名以外的敏感信息（凭据、联系方式、客户信息）。
