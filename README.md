# work-profile (v2.0)

让任何模型或 agent 按「本人的私有 GitHub 知识库」工作，并在工作中自动维护这个知识库。规则只写在 `SKILL.md`（本文件只讲安装）。

## 安装
- 最简单：把 `WORK-PROFILE-PROMPT.md`（插件指令）整段贴给任何模型，它会建好仓库骨架（含本 skill）并开始按 skill 工作。
- 已有仓库：把本目录放到仓库的 `skills/work-profile/`，在 agent 每次都会加载的说明（AGENTS.md 或系统提示）里加一句：「先读 `skills/work-profile/SKILL.md` 并照做」。

## 检查
```
python3 skills/work-profile/scripts/check_kb.py         # 结构与敏感信息
python3 skills/work-profile/scripts/verify_line.py 回复.md --writes no  # 事后核对档案对齐行
```

## 回滚到旧版引擎
仓库里的 `skills/work-profile/` 是引擎副本，回滚就是把它换回旧 tag（不动 `profile/` 数据）：
```
git checkout v1.0 -- skills/work-profile/
python3 skills/work-profile/scripts/check_kb.py --check-drift   # 期望提示「副本落后」，这是预期的
python3 skills/work-profile/scripts/check_kb.py                 # 换完必须再校验一次
```
许可证：MIT（见 LICENSE）。
