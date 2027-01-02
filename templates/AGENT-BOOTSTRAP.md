# 给任何 agent：开场先读这里

1. 读 `skills/work-profile/SKILL.md`，从第 2 节「知识库状态」开始照做。
2. 冷启动按顺序读：`STATE.md` → `profile/core.md` → `profile/status.md` → 与本任务相关的 `profile/norm/` → 对外发送前读 `profile/constraint/README.md`。
3. 写回方式见 `skills/work-profile/references/git-ops.md`，写入方式（direct / pr）以 STATE.md 为准。
4. 冷启动时跑一次 `python3 skills/work-profile/scripts/check_kb.py --check-update`：它只读本仓库的 `UPSTREAM.json` / `.profile-upstream.json`，不发网络请求；有新版只复述给本人，等本人点头再更新，不得自动替换任何文件。
5. 版本自检：`python3 skills/work-profile/scripts/check_kb.py --version` 与 STATE.md 的 `skill_version`、`skill_fingerprint` 对比，不一致就停下报告。
6. 副本一致性：`python3 skills/work-profile/scripts/check_kb.py --check-drift`；不一致时只告诉本人，不自动覆盖。
