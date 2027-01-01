# 写回仓库（每次改动知识库时读）

1. 先拉最新：`git pull --rebase`（或用 GitHub API 取最新文件），避免覆盖别处的改动。
2. 改文件：`python3 skills/work-profile/scripts/check_kb.py --sync` 必须输出 OK。
3. 提交说明：`kb: <新增|纠正|取代|归位|维护|init>: <一句话>`，一次提交只做一类事。
4. 推送方式看 STATE.md 的「写入方式」：`direct`（直接推 main）或 `pr`（建分支 `kb/<日期>-<短名>`，开 PR；有权限就合并）。没写时默认 `pr`。
5. 没有仓库写权限或没有工具：输出完整的修改后文件内容（或统一 diff）和提交说明，请本人提交；在回复里写「未写回仓库」。
6. 冲突：重新拉取后再合并；绝不强推，绝不改写历史。
7. 推送成功后，在回复里写出提交号或 PR 链接；没有就不写「已更新」。
8. 回滚引擎副本：`git checkout v1.0 -- skills/work-profile/`，再跑一次 `python3 skills/work-profile/scripts/check_kb.py`；只动副本目录，不动 `profile/` 数据。
