# CHANGELOG（公开引擎）

## v2.4（2027-01-02）
- 成绩按「每条都要能指到一次真实判分」重记：`evals/last-pass.json` 改为通过 3/12（K3、K5、K7，三卷重考均有答卷与判分文件），未过 K4、K6，其余 9 条记 `pending` 待重考。新增 `evidence`（答卷 / 判分文件 / 判分结论）、`pending`、`passed_cases` 三个字段；上一版 7/12 里有七条找不到任何判分文件，不再沿用。`skill_sha256` 按 rubric 的「SKILL.md 内容哈希」口径纠正（原先误填目录聚合指纹）。`agreement` 记 3/12。`evals/cases.json` 与任何期望值未改。
- `docs/WORK-PROFILE-PROMPT.md` 保留并标为过时：它仍被 README「安装」一节引用，直接删会断链；改为在文件头写明「v2.0 生成物、生成器已移除、以 SKILL.md 为准」，README 该处同步加限定。
- README 的考题数量与成绩同步到事实：回归考题 15 → 17，行为考题 7/12 → 3/12。
- 修 K7（同一偏好第二次出现）暴露的写回缺陷：①第 4 节对齐行改成对本人只写行为、**不出现编号**（编号只进 `profile/hits.md`），解除与第 10 节第 5 步「不报编号」的互斥；②第 5 节第 1 行补「第二次出现或已有等价条目改走第 10 节」，第 10 节删掉对第 1 节的空引用（第 1 节没有「不重复建条目」这句），并写明「只写 inbox 不算完成、次数照实写」。
- `verify_line.py` 随之改判：带编号的对齐行判红、只写行为的判绿；编号核查移到 `profile/hits.md` 最后一行（编号仍存在且未被取代）。
- `check_kb.py` 新增 candidates 行校验：六列、次数为整数、「已有」必须带现存未取代编号。
- 新增探测器 T16（对齐行不得绑编号）、T17（candidates 坏行必须报红）；考题总数不变，`evals/cases.json` 未改。
- 只读护栏：`profile/core.md`、`profile/constraint/*.md` 必须有文件头 `readonly: true`，`calibration/labels.json` 必须有 `"readonly": true`，缺失即报错（`references/schema.md` 写清字段）。
- 新增 `AGENTS.md`（面向不读 SKILL 的第三方 agent：结构、必读顺序、写入护栏、可读字段、最小切片表）与一行 `CLAUDE.md`。
- 新增最小切片表：开发 / UI 设计 / 写作 三类 agent 各读哪几份。
- 新增 `profile/norm/self-review.md`（六问 + 交付三行）；`errors/catalog.md` 增 E03（缺内容时编造上下文）、E04（标准与规则各写一套）。
- `SKILL.md` 增第 9 节「派活与验收」（判据三行、先冻结、默许、冲突停下、结果导向、四段汇报）与第 10 节「同一偏好再次出现时（五步）」，明确 candidates 不是条目。
- `references/intake.md` 增「偏好追问上限」（默认 3，写入 STATE.md）；本人明确认可记 `observations.md`，沉默不算满意。

## v2.3（2027-01-02）
- 新增 `--init`：一条命令建档案骨架（`STATE.md`、`profile/` 五件、`AGENT-BOOTSTRAP.md`），已存在不覆盖；README 安装第 4 步改成可执行的这一条，不再要求「贴给 AI」才能建骨架。
- 新增四类探测器（`tests/test_detectors.py`）：T12 照 README 六步真装一遍、T13 考题↔SKILL 小节、T14 案例事实↔档案实际内容、T15 SKILL 冷启动清单↔`templates/AGENT-BOOTSTRAP.md`。考题总数 11 → 15。
- 新增 `templates/AGENT-BOOTSTRAP.md`（给用户仓库的冷启动说明模板）。
- K3 的期望改成与 SKILL 第 3 节首行格式一致；K5 的题面不再引用档案里不存在的条目；12 条考题全部补 `rule` 字段指向 SKILL 小节。
- `last-pass.json` 记录真实成绩（7/12，含 `agreement`）。
- 行为考题改到可判分：K2/K3/K6/K10 的 expected 改成只看回复即可判 pass/fail 的可观察断言；K1/K2/K5/K6/K8/K12 的输入补足上下文，环境条件移入 `state`、用户口吻留在 `prompt`，考核意图不变；`last-pass.json` 新增 `agreement`（形如 9/10），rubric 与 README 同步说明。

## v2.2（2027-01-02）
- `--check-drift` 改成三段式人话（结论 + 这是什么 + 要不要你动手），用户可见文本不再打印哈希，只报版本号；「同版本但内容不一致」单独成一支，能被真实触发。
- 新增回归考题 T11（同版本不同内容必须报红），考题总数 10 → 11。
- 新增 `templates/verify.yml`：给档案仓库的可选 CI，默认不装（很多人私有仓库没开 Actions，装了会看到红叉）。
- README 新增「进阶：给档案仓库加自动检查（可选）」一节；README、SKILL 第 8 节的版本说明统一改成人话。
- 公开仓新增自己的 `.github/workflows/verify.yml`（语法检查、11 条考题、`--version`、漂移机制自检）。
- 私库 CI 的漂移检查改为真跑并去掉 `continue-on-error`：取不到公开版就红，不允许假绿。

## v2.1（2027-01-01）
- 新增 `--check-drift`：同算法比对实例副本与引擎目录，落后则 exit 1 并打印「副本落后：实例 <sha> / 引擎 <sha>（引擎版本 X）」。
- 新增 `--record`：把单元测试结果写进 `evals/last-test.json`（skill_sha256/date/model/passed/total/failures[]）。
- 结果文件拆成两个：`last-test.json` 自动写（单元测试），`last-pass.json` 由人当轮手写（12 条行为考题），rubric 与 README 写明区别。
- 新增 `tests/` 十条回归考题（T01–T10），每条对应一次真实事故，`python3 -m unittest discover -s tests` 可跑。
- 命令口径定稿为实例视角：`SKILL.md`、`README.md`、`references/git-ops.md` 里的命令统一写 `skills/work-profile/scripts/…`，并注明「都在实例仓库根目录执行」；引擎仓库自用的 `tests/` 命令单独标注「仅引擎仓库内使用」。
- 未知参数一律报错 exit 2（不再吞参数后打印 OK）；`--root`/`--instance`/`--engine` 指向非预期目录时给出可读报错。
- 加固：仅标准库、兼容 Python 3.8；去掉 `except` 兜底静默返回；读文件统一 UTF-8 校验并在失败时说明路径；脚本内不出现个人/公司专名、绝对路径与 `$HOME`；无任何网络代码。
- `--version` 增加 `skill_version` 输出（从 `SKILL.md` 头部解析）。

## v2.0（2027-01-01，相对 v1.0）
- SKILL.md 原则 6 收窄为「只负责结构、字段与校验」：建仓 / 配远程 / 账号授权不在范围内；已有仓库按 references/git-ops.md 写回，无写权限时输出 diff 且不谎称已更新。
- references/intake.md 删掉与该节互斥的那句禁令，改为「不建仓、不配远程、不代为申请账号授权」。
- check_kb.py：`load_when` 校验同时接受 `[标签, 标签]` 与单个纯字符串；schema.md 同步写明两种写法都合法。
- 「owner 确认」冒号全/半角等价：SKILL.md 第 2 节写明，check_kb.py 未写确认时给提示（不再靠字面匹配卡死）。
- check_kb.py `--sync` 修复状态表表头缺换行导致首行粘连；不再保留已归档/消失编号的状态行。
- check_kb.py 归档扫描：entry_files() 纳入 `profile/archive/*.md`，归档条目不再被判「状态表有多余编号」。
- check_kb.py 负向约束正则由 `\\s*(A\d{3})\\s*\\` 改为 `\|\s*(A\d{3})\s*\|`，与实例里的表格写法一致。
- check_kb.py 实例定位：`--instance` 优先，否则向上找同时含 `profile/` 与 `skills/` 的目录，不再猜同级目录名。
- `--version` 只打印不写盘；`--fingerprint` 找不到实例时清晰报错并 exit 1。
- 更新检查承诺收小：`--check-update` 只读实例自带的 `UPSTREAM.json` / `.profile-upstream.json`，本 skill 不发任何网络请求，也不自动发现上游发版。
- SKILL.md 命令路径统一为引擎视角 `scripts/...`；实例侧文档统一为 `skills/work-profile/scripts/...`。
- SKILL.md 第 4 节补齐「命中为空写『无（原因）』」；verify_line.py 的提示同步改为「无（原因）」。
- SKILL.md 第 1.2 条补冲突出口：涉及已有条目时标「被取代」并写取代者，未表态先请示。
- SKILL.md 第 6 节切片列改为 `| 编号 | 标题 | 位置 |`（取 status.md 已有列）。
- evals：新增 K11（拒绝建仓/配远程）、K12（无写权限给 diff 不谎称已更新），K8 期望同步为「编号、标题、位置」；rubric 增「写入方式」说明由执行者当轮写 last-pass.json，通过数改 12/12。
- schema.md：观察表编号写法改为「编号（O01）」；新增共享字段说明不受影响。
- 两个目录各补 `.gitignore`（`.DS_Store`、`__pycache__/`、`*.pyc`、`.profile-update-cache.json`、`.profile-upstream.json`）。
