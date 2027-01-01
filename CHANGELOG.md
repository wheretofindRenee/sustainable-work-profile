# CHANGELOG（公开引擎）

## v2.0（2027-01-01，相对 v1.0）
- SKILL.md 原则 6 收窄为「只负责结构、字段与校验」：建仓 / 配远程 / 账号授权不在范围内；已有仓库按 references/git-ops.md 写回，无写权限时输出 diff 且不谎称已更新。
- references/intake.md 删除「不执行任何 git 操作」这条残留禁令，改为「不建仓、不配远程、不代为申请账号授权」。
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
