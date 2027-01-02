# sustainable-work-profile

让 AI 认识**某个具体的人**，而不是当泛泛的「AI 助手」：把你的偏好、红线、判断标准存成一份可版本化的档案，任何模型或 agent 读了就能按你的规矩干活，并在工作中自动维护它。

## 它会建出什么

两样东西，一个开源引擎 + 一份你自己的私有档案：

```
sustainable-work-profile/        引擎（本仓库，公开，MIT）
├── SKILL.md                     行为规范（原则、冷启动、写回、自检）
├── references/                  schema / intake / git-ops / maintenance
├── scripts/check_kb.py          校验、指纹、漂移检查、考试记录
├── scripts/verify_line.py       事后核对「档案对齐」行
├── evals/                       行为考题（cases / rubric / last-test / last-pass）
└── tests/                       17 条回归考题（引擎自用）

your-profile/                    你的私有档案仓库（自己建，建议 private）
├── profile/                     身份、红线、规范、状态表、收件箱、观察
├── calibration/                 你亲手标注的「行/不行」样本
├── errors/                      犯错目录与预防检查
├── STATE.md                     进度、约定、版本指纹
├── AGENT-BOOTSTRAP.md           任何 agent 的开场三行
└── skills/work-profile/         引擎副本（由你从本仓库复制）
```

## 安装（从零到能用）

1. 取到引擎：
   ```
   git clone https://github.com/wheretofindRenee/sustainable-work-profile
   ```
2. 建你自己的档案仓库：
   ```
   mkdir my-profile && cd my-profile && git init -b main
   ```
3. 把引擎作为副本放进你的仓库（副本只含 14 个文件，不含 `tests/`、`docs/`）。在**引擎仓库根目录**执行，`<你的档案仓库>` 换成第 2 步建的目录：
   ```
   mkdir -p <你的档案仓库>/skills/work-profile
   cp SKILL.md README.md LICENSE CHANGELOG.md <你的档案仓库>/skills/work-profile/
   cp -R references evals scripts <你的档案仓库>/skills/work-profile/
   ```
4. 建档案骨架（一条命令，可重复执行，已存在的不覆盖）：
   ```
   cd <你的档案仓库> && python3 skills/work-profile/scripts/check_kb.py --init
   ```
   想让它按你的情况写得更细，可以参考 `docs/WORK-PROFILE-PROMPT.md` 的提问顺序。注意该文件是 v2.0 的生成物、已过时（生成器已移除，里面的「命中 A0xx」与 K7 旧写法都已被 v2.4 取代），装和升级一律以 `SKILL.md` 为准。
5. 校验骨架：
   ```
   python3 skills/work-profile/scripts/check_kb.py
   ```
   输出 `OK` 即通过；有报错就按提示补齐（缺哪个文件、哪条没状态行都会点名）。
6. 写一句开场说明给你常用的客户端：先读 `skills/work-profile/SKILL.md` 并照做。

## 常用命令

以下命令都在实例仓库根目录执行：
```
python3 skills/work-profile/scripts/check_kb.py                      # 结构 + 敏感信息校验
python3 skills/work-profile/scripts/check_kb.py --root .             # 指定实例根（默认从 cwd 向上找）
python3 skills/work-profile/scripts/check_kb.py --sync               # 给新编号补状态行、写 CHANGELOG
python3 skills/work-profile/scripts/check_kb.py --check-drift        # 副本是否落后于引擎
python3 skills/work-profile/scripts/check_kb.py --fingerprint        # 算聚合 sha256 并写入 STATE.md
python3 skills/work-profile/scripts/check_kb.py --record --passed 17 --total 17   # 写 evals/last-test.json
python3 skills/work-profile/scripts/verify_line.py 回复.md --writes no            # 事后核对「档案对齐」行
```
未知参数一律报错退出（exit 2），不会吞掉参数后假装成功。

## 回滚

引擎副本在 `skills/work-profile/`，回滚就是把它换回旧 tag，不动 `profile/` 数据：
```
git checkout v1.0 -- skills/work-profile/
python3 skills/work-profile/scripts/check_kb.py --check-drift   # 此时提示「副本落后」是预期的
python3 skills/work-profile/scripts/check_kb.py                 # 换完必须再校验一次
```
这条命令已在临时克隆（`git clone` 到 `/tmp` 后执行）里实测通过。

## 隐私边界

- 不存凭据、证件号、手机号、邮箱、客户与订单信息。
- `check_kb.py` 每次都会扫全仓 `.md`/`.json`，命中上述模式直接报错。
- 本 skill 不发任何网络请求：脚本里没有 `urllib`/`requests`/`socket`，`--check-update` 只读你本地的 `UPSTREAM.json` 或 `.profile-upstream.json`。

## 版本与更新

你的档案仓库里放着一份「规则手册」副本（`skills/work-profile/`），它本该和本仓库一模一样。两份不一样时，AI 会继续按旧规则办事，而你以为它已经更新了。

自查一句：
```
python3 skills/work-profile/scripts/check_kb.py --check-drift
```
它用三句话回答你：现在是什么情况、这意味着什么、你要不要动手。三种结果：
- 是最新版（vX.Y）→ 两边一致，你不需要做任何事。
- 公开版已经是 vX.Y 了 → 你落后了；更新方法就是复制一份新副本，或 `git checkout` 到指定 tag。不更新也能继续用，只是 AI 会按旧规则办事。
- 都写着 vX.Y 但内容对不上 → 通常是有人手改过副本；如果你没改过，把它换回公开版那份就行。

升级永远只由你动手：提示 → 你点头 → 你在本地执行。脚本不会自动替换任何文件，也不会自己上网查新版（`--check-update` 只读本机自带的小文件，查不到就静默结束；本 skill 不发任何网络请求）。

## 进阶：给档案仓库加自动检查（可选）

`templates/verify.yml` 是一份可复用的 GitHub Actions 配置。把它复制到你档案仓库的 `.github/workflows/verify.yml`，每次推送就会自动校验结构，并核对副本是否与公开版一致。

- 这是**可选**的，不复制完全不影响使用。
- 很多人的私有仓库没开 Actions，装了会看到红叉，所以默认不装。

复制后要改的地方只有两处：
1. `repository:` 那一行——换成你用的那份公开引擎仓库地址，形如 `用户名/仓库名`（填你自己的 fork 或上游公开仓）。
2. 如果规则手册副本不在 `skills/work-profile/`，把两条 `python3` 命令里的路径按实际位置改。

模板里不含任何具体账号或仓库名，也不含绝对路径；只改这两处就能跑通。

## 评测状态

- 单元测试：**17/17 通过**（`tests/` 十七条回归考题与四类探测器，`--record` 自动写入 `evals/last-test.json`）。
- 行为考题：**3/12 通过**（2027-01-02 一轮真实作答 + K3/K5/K7 三卷重考：这 3 条有判分记录且全部通过；另外 9 条待重考，即 K1、K2、K4、K6、K8、K9、K10、K11、K12，其中 K4、K6 历史结论为未过、判分记录未留存。3 + 9 = 12）。每条结论的答卷、判分文件、判分结论都记在 `evals/last-pass.json` 的 `evidence` 里；指不到判分记录的条目计入 `pending`，不按「以前过过」充数。
- 两者不要混：`last-test.json` 是机器写的，`last-pass.json` 是人写的；后者额外记一个 `agreement`（形如 `9/10`），供 K10「新模型回归」时与上次比较。

## 许可证与贡献

MIT，见 `LICENSE`。
贡献：先跑 `python3 -m unittest discover -s tests`（仅引擎仓库内使用），17 条全绿再提 PR；改了 `SKILL.md` 请同步 `CHANGELOG.md` 并重算 `--fingerprint`。
