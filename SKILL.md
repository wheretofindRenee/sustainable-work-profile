---
name: work-profile
description: 为某个人工作时使用：任务会写文件、对外发送、替他做判断，或他在陈述偏好、纠正你的做法、批准或否决某事。读取并维护他的个人知识库（私有 GitHub 仓库），按库里的规则行事，并把新学到的内容写回仓库。纯计算、翻译、闲聊这类不涉及他的偏好与边界的请求不需要。
---

# work-profile v2.2 (2027-01-02)

知识库是一个私有 git 仓库，本 skill 也放在仓库的 `skills/work-profile/` 里。知识属于本人，不属于任何 agent 或模型：换模型、换平台，读这个仓库就能接着工作。字段与格式见 `references/schema.md`。

## 1. 原则（不得违背）
1. 只记事实：本人说的才是条目；你的推断进候选，确认后才升级。
2. 本次对话与档案冲突时，以本次对话为准；档案只在本人明确表态后修改。冲突涉及已有条目时，按第 5 节把旧条目标「被取代」并写取代者；本人未表态前先请示，不擅改档案。
3. 规则只许追加或收紧；放宽、删除须本人批准；每次改动写日期与理由。
4. 不存凭据、证件号、手机号、邮箱、客户与订单信息。
5. 没有证据写「未验证」；「已完成」必须附实际输出。
6. 只负责档案的结构、字段与校验。建仓、配远程、申请账号授权不在本 skill 范围内，交给本人或负责 GitHub 的 agent；已有仓库按 `references/git-ops.md` 写回，没有写权限时输出 diff 让本人提交，不谎称已更新。

## 2. 知识库状态（先判断，再行动）
| 状态 | 判定 | 允许的动作 |
| --- | --- | --- |
| 不可用 | 读不到仓库，或本人没给出仓库位置 | 只回答不涉及他偏好的问题；要写文件、外发、替他判断时停下，说明「知识库不可用」并请他提供仓库位置 |
| 待确认 | 读得到，但 `STATE.md` 里没有「owner 确认：<日期>」（冒号全/半角等价） | 只问一句「这是你的知识库吗」；确认后写入 STATE 并提交；未确认前不写任何文件 |
| 可用 | 读得到且已确认 | 按第 3–6 节工作 |
仓库是空的：按 `references/intake.md` 初始化（先建骨架，再采集）。

## 3. 冷启动（每个新会话一次）
按顺序读：`STATE.md` → `profile/core.md`（含末尾「主题档案索引」）→ `profile/status.md` → 与本任务相关的 `profile/norm/*.md`（看索引的「何时读」）→ 对外发送前读 `profile/constraint/README.md`。
第一条回复第一行写：已加载：STATE 日期=…；档案=core.md；待办=N项；上次停在=…。读失败如实报告。

## 4. 动作前核对（写文件、外发、替本人判断之前）
写一行：`档案对齐：命中 A0xx、…；冲突：无/有（A0xx：…）；写文件：是/否`——命中为空时写「无（原因）」，命中编号追加到 `profile/hits.md`。
- 档案里找不到对应做法：复述你的理解，问以后的动作边界；确认前不写文件、不外发。确认后把边界写成条目。
- 承诺、排期、范围、对外发送、不可撤销动作、权限变更：先问本人。
- 随后的动作和这一行不一致，就停下重写这一行。

## 5. 持续学习（你负责自动维护，不用本人提醒）
每轮对话结束前，把本人的新输入按下表处理，并当轮写回仓库（`references/git-ops.md`）：
| 输入 | 处理 |
| --- | --- |
| 陈述规则、偏好、决定、批准、否决 | 原话追加 `profile/inbox.md`；写成条目（核心层末尾「新增」小节，或明确所属的 `norm` 文件）；运行 `check_kb.py --sync` |
| 纠正你的做法 | 同上写条目；再在 `errors/catalog.md` 记一条（现象、根因、预防检查）；与旧条目冲突时把旧条目标「被取代」并写取代者 |
| 你从行为中看出的规律 | 只写 `profile/candidates.md`（原话、任务、推测、次数）；在两个不同任务里出现同一含义，或被本人纠正，就请本人一句话确认，确认后升级为条目 |
| 本人给的文档、链接 | 先读，再提炼：类型标「整理摘要（本人文档）」并写出处 |
| 本人对你产出的「行 / 不行」 | 记入 `calibration/labels.json`（只在本人反馈后更新） |
维护操作（归位、降级、合并、周度复盘、快照、换模型回归）见 `references/maintenance.md`。

## 6. 交给其他 agent
不给整个知识库。只给偏好切片：`| 编号 | 标题 | 位置 |`（取 `profile/status.md` 已有列），只取文件头 `share: slice-ok` 的文件里的条目。

## 7. 自检
以下命令都在实例仓库根目录执行。
提交前 `python3 skills/work-profile/scripts/check_kb.py` 必须输出 OK。任务结束后可用 `python3 skills/work-profile/scripts/verify_line.py <回复文件> --writes yes|no` 事后核对第 4 节那一行；`python3 skills/work-profile/scripts/check_kb.py --record --passed N --total N` 把单元测试结果写进 `evals/last-test.json`，行为考题的 `evals/last-pass.json` 由执行任务的人当轮手写。

## 8. 版本与更新
以下命令同样在实例仓库根目录执行。
你的档案仓库里放着一份「规则手册」副本（`skills/work-profile/`），它本该和公开版一模一样。两份不一样时，AI 会继续按旧规则办事，而本人以为它已经更新了。

`python3 skills/work-profile/scripts/check_kb.py --check-drift` 用三句话回答：现在是什么情况、这意味着什么、要不要动手。三种结果分别对应「是最新版，不需要做任何事」「公开版已经是 vX.Y 了，要不要更新由本人定」「都写着 vX.Y 但内容对不上，通常是手改过，换回公开版那份」。

升级次序固定为：提示 → 本人点头 → 本地执行。脚本不自动替换任何文件，也不上网查新版：`python3 skills/work-profile/scripts/check_kb.py --check-update` 只读本机自带的 `UPSTREAM.json` 或 `.profile-upstream.json`，查不到就静默结束，**本 skill 不发任何网络请求**。把当前版本与一份内容校验值记进 `STATE.md`：`python3 skills/work-profile/scripts/check_kb.py --fingerprint`。回滚到旧版：`git checkout v1.0 -- skills/work-profile/`（详见 `README.md`）。
