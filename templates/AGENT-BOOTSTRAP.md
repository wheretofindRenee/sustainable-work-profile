# 给任何 agent：开场先读这里

1. 读 `skills/work-profile/SKILL.md`，从第 2 节「知识库状态」开始照做。
2. 冷启动按顺序读：`STATE.md` → `profile/core.md` → `profile/status.md` → 与本任务相关的 `profile/norm/` → 对外发送前读 `profile/constraint/README.md`。
3. 写回方式见 `skills/work-profile/references/git-ops.md`，写入方式（direct / pr）以 STATE.md 为准。
4. 只读护栏：`profile/core.md`、`profile/constraint/*.md`（文件头 `readonly: true`）与 `calibration/`（`labels.json` 的 `"readonly": true`）不许写；缺失字段会被 `check_kb.py` 报错。
5. 同一偏好最多追问 `STATE.md` 的「偏好追问上限」（默认 3）次；到上限只累加 `profile/hits.md`，不再追问。
6. 冷启动时跑一次 `python3 skills/work-profile/scripts/check_kb.py --check-update`：只读本仓库的 `UPSTREAM.json` / `.profile-upstream.json`，不发网络请求；有新版只复述给本人，等本人点头。
7. 版本自检：`python3 skills/work-profile/scripts/check_kb.py --version` 与 STATE.md 的 `skill_version`、`skill_fingerprint` 对比，不一致就停下报告。
8. 副本一致性：`python3 skills/work-profile/scripts/check_kb.py --check-drift`；不一致只告诉本人，不自动覆盖。
