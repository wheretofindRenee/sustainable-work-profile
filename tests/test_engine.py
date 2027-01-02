"""引擎回归考题：每条用例对应一次真实事故，失败即代表该事故可能重现。

跑法：python3 -m unittest discover -s tests
只用标准库 + tempfile，不写仓库、不联网。所有用例都在临时目录里造实例。
"""
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

ENGINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIRS = ("references", "scripts", "evals")


def skill_copy(dst, src):
    """把引擎的 11 个对外文件复制到 dst（模拟实例里的副本）。"""
    os.makedirs(dst, exist_ok=True)
    for name in ("SKILL.md", "README.md", "LICENSE"):
        shutil.copy(os.path.join(src, name), os.path.join(dst, name))
    for sub in ("references", "scripts", "evals"):
        os.makedirs(os.path.join(dst, sub), exist_ok=True)
        for f in sorted(os.listdir(os.path.join(src, sub))):
            if f.endswith((".md", ".py", ".json")):
                shutil.copy(os.path.join(src, sub, f), os.path.join(dst, sub, f))


def build(tmp, owner_line="owner 确认：2027-01-01", load_when_list="[对外沟通, 写稿]"):
    """造一套 引擎 + 实例 的临时布局，返回 (engine, instance)。"""
    eng = os.path.join(tmp, "engine")
    shutil.copytree(ENGINE, eng, ignore=shutil.ignore_patterns(".git", "__pycache__", "tests", "*.pyc"))
    inst = os.path.join(tmp, "instance")
    for d in ("profile/norm", "profile/constraint", "profile/project", "profile/assets",
              "profile/archive", "calibration", "errors", "skills"):
        os.makedirs(os.path.join(inst, d), exist_ok=True)
    skill_copy(os.path.join(inst, "skills", "work-profile"), eng)
    w = lambda p, t: open(os.path.join(inst, p), "w", encoding="utf-8").write(t)
    w("STATE.md", "# STATE\n\n写入方式：pr\n%s\n" % owner_line)
    w("profile/core.md", "---\nreadonly: true\n---\n\n# 核心层\n\n- [A001] **示例条目（2026-01-05）**：一句事实。（来源：本人陈述）\n")
    w("profile/status.md", "# 条目状态与来源\n\n| 编号 | 标题 | 类型 | 位置 | 日期 | 状态 | 备注 |\n"
                            "|---|---|---|---|---|---|---|\n"
                            "| A001 | 示例条目 | 陈述 | 核心§ | 2026-01-05 | 现行 |  |\n")
    w("profile/inbox.md", "# 收件箱\n\n- 2026-01-05 规则｜「结论要带证据」｜已处理（A001）\n")
    w("profile/CHANGELOG.md", "# 档案变更日志\n- 2026-01-05 初始化 A001–A001。（初始化）\n")
    w("profile/norm/a.md", "---\nlayer: norm\ntopic: a\nload_when: %s\nshare: slice-ok\nbudget_lines: 50\n---\n\n# A\n" % load_when_list)
    return eng, inst


def run(script, args, cwd, env=None):
    e = dict(os.environ)
    if env:
        e.update(env)
    p = subprocess.run([sys.executable, script] + args, cwd=cwd, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, universal_newlines=True, env=e)
    return p.returncode, p.stdout, p.stderr


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


class EngineTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.mkdtemp(prefix="wp-test-")
        self.addCleanup(shutil.rmtree, self._tmp, True)

    # T01
    def test_T01_no_contradictory_git_ban(self):
        """T01：原则6 与 git-ops 互斥那次事故——全仓不得再出现「不执行任何 git 操作」类禁令。"""
        bad = ("不执行任何 git 操作", "不碰 git", "不执行 git 操作")
        hits = []
        for base, dirs, files in os.walk(ENGINE):
            dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "tests")]
            for f in files:
                if not f.endswith((".md", ".py")):
                    continue
                p = os.path.join(base, f)
                t = open(p, encoding="utf-8").read()
                for b in bad:
                    if b in t:
                        hits.append("%s 含「%s」" % (os.path.relpath(p, ENGINE), b))
        self.assertEqual(hits, [], "事故重现：禁令与 git-ops 的命令互斥；命中：%s" % hits)
        ops = open(os.path.join(ENGINE, "references", "git-ops.md"), encoding="utf-8").read()
        self.assertIn("git pull --rebase", ops, "git-ops.md 必须写明真实写回命令")
        intake = open(os.path.join(ENGINE, "references", "intake.md"), encoding="utf-8").read()
        self.assertNotIn("不执行任何 git", intake, "intake.md 不得再禁 git")

    # T02
    def test_T02_unknown_flag_must_fail(self):
        """T02：旧脚本吞参数后打印 OK 那次事故——未知参数必须报错且不得出现 OK。"""
        rc, out, err = run(os.path.join(ENGINE, "scripts", "check_kb.py"), ["--no-such-flag"], ENGINE)
        self.assertNotEqual(rc, 0, "事故重现：未知参数被吞掉（exit 0）")
        self.assertIn("未知参数", err + out, "必须明确指出是哪个参数不认识")
        self.assertNotIn("OK", out, "事故重现：吞参数后仍打印 OK")

    # T03
    def test_T03_drift_detects_older_version(self):
        """T03：副本落后无人知——副本版本低于公开版时必须 exit 1，并用版本号说人话（不打印哈希）。"""
        with tempfile.TemporaryDirectory() as tmp:
            eng, inst = build(tmp)
            same_rc, same_out, _ = run(os.path.join(eng, "scripts", "check_kb.py"),
                                       ["--check-drift", "--instance", inst], inst)
            self.assertEqual(same_rc, 0, "副本与公开版一致时应 exit 0，实际：%s" % same_out)
            self.assertIn("不需要做任何事", same_out, "一致时要告诉用户不用动手")
            self.assertNotRegex(same_out, r"[0-9a-f]{12}", "用户可见文本不得出现哈希")
            ver = re.search(r"v\d+\.\d+", open(os.path.join(eng, "SKILL.md"), encoding="utf-8").read(400)).group(0)
            stale = os.path.join(inst, "skills", "work-profile", "SKILL.md")
            body = open(stale, encoding="utf-8").read().replace(ver, "v1.9", 1)
            open(stale, "w", encoding="utf-8").write(body)
            rc, out, err = run(os.path.join(eng, "scripts", "check_kb.py"),
                               ["--check-drift", "--instance", inst], inst)
            self.assertEqual(rc, 1, "事故重现：副本版本落后却 exit 0。输出：%s %s" % (out, err))
            self.assertIn("公开版已经是 " + ver + " 了", out, "要用版本号说清差在哪")
            self.assertIn("要不要更新", out, "必须告诉用户要不要动手")
            self.assertNotRegex(out, r"[0-9a-f]{12}", "用户可见文本不得出现哈希")

    # T11
    def test_T11_same_version_but_content_differs(self):
        """T11：同版本号、不同内容——手改过副本时必须报红，不能被版本号比较吞掉。"""
        with tempfile.TemporaryDirectory() as tmp:
            eng, inst = build(tmp)
            copy = os.path.join(inst, "skills", "work-profile", "SKILL.md")
            open(copy, "a", encoding="utf-8").write("\n<!-- 只改内容，不动版本号 -->\n")
            rc, out, err = run(os.path.join(eng, "scripts", "check_kb.py"),
                               ["--check-drift", "--instance", inst], inst)
            self.assertEqual(rc, 1, "事故重现：同版本不同内容被判为一致。输出：%s %s" % (out, err))
            self.assertIn("都写着 v", out, "要点明两边版本号相同")
            self.assertIn("内容有一处对不上", out, "要说清是内容对不上，不是版本落后")
            self.assertIn("换回公开版", out, "要给出可执行的动作")
            self.assertNotRegex(out, r"[0-9a-f]{12}", "用户可见文本不得出现哈希")

    # T04
    def test_T04_load_when_both_forms(self):
        """T04：文档教用户写 [a, b]、脚本却不认那次事故——两种写法都必须通过校验。"""
        with tempfile.TemporaryDirectory() as tmp:
            eng, inst = build(tmp, load_when_list="[对外沟通, 写稿, 追问]")
            rc, out, err = run(os.path.join(eng, "scripts", "check_kb.py"), ["--root", inst], inst)
            self.assertEqual(rc, 0, "列表写法应通过。输出：%s%s" % (out, err))
            p = os.path.join(inst, "profile", "norm", "a.md")
            t = open(p, encoding="utf-8").read().replace("load_when: [对外沟通, 写稿, 追问]", "load_when: 对外沟通")
            open(p, "w", encoding="utf-8").write(t)
            rc, out, err = run(os.path.join(eng, "scripts", "check_kb.py"), ["--root", inst], inst)
            self.assertEqual(rc, 0, "单字符串写法应通过。输出：%s%s" % (out, err))

    # T05
    def test_T05_owner_colon_equivalence(self):
        """T05：全角/半角冒号导致私库永远「待确认」那次事故——两种冒号都必须被识别。"""
        with tempfile.TemporaryDirectory() as tmp:
            for i, line in enumerate(("owner 确认：2027-01-01", "owner 确认: 2027-01-01")):
                sub = os.path.join(tmp, "case%d" % i)
                os.makedirs(sub)
                eng, inst = build(sub, owner_line=line)
                rc, out, err = run(os.path.join(eng, "scripts", "check_kb.py"), ["--root", inst], inst)
                self.assertNotIn("待确认", out, "冒号写法 %r 被认为是未确认：%s" % (line, out))
            sub = os.path.join(tmp, "case2")
            os.makedirs(sub)
            eng, inst = build(sub, owner_line="owner 确认:")
            rc, out, err = run(os.path.join(eng, "scripts", "check_kb.py"), ["--root", inst], inst)
            self.assertIn("待确认", out, "没写日期时应提示待确认（对照组）")

    # T06
    def test_T06_sync_is_idempotent_and_keeps_handwritten(self):
        """T06：--sync 重写 status.md 会吃掉手写内容那次事故——二次 sync 结果必须完全一致。"""
        with tempfile.TemporaryDirectory() as tmp:
            eng, inst = build(tmp)
            sp = os.path.join(inst, "profile", "status.md")
            chlog = os.path.join(inst, "profile", "CHANGELOG.md")
            rc1, out1, err1 = run(os.path.join(eng, "scripts", "check_kb.py"), ["--root", inst, "--sync"], inst)
            self.assertEqual(rc1, 0, "第一次 sync 失败：%s%s" % (out1, err1))
            h1, c1 = md5(sp), md5(chlog)
            rc2, out2, err2 = run(os.path.join(eng, "scripts", "check_kb.py"), ["--root", inst, "--sync"], inst)
            self.assertEqual(rc2, 0, "第二次 sync 失败：%s%s" % (out2, err2))
            self.assertEqual(h1, md5(sp), "事故重现：二次 sync 改动了 status.md（不幂等）")
            self.assertEqual(c1, md5(chlog), "事故重现：二次 sync 重复追加 CHANGELOG")
            body = open(sp, encoding="utf-8").read()
            self.assertTrue(body.startswith("# 条目状态与来源"), "表头标题被吃掉了")
            self.assertIn("| 编号 | 标题 | 类型 | 位置 | 日期 | 状态 | 备注 |", body, "表头列定义被吃掉")

    # T07
    def test_T07_roots_from_three_cwds(self):
        """T07：路径在两种布局各有一半不存在那次事故——实例根与引擎根都必须能跑，无实例目录要报清楚。"""
        with tempfile.TemporaryDirectory() as tmp:
            eng, inst = build(tmp)
            rc, out, err = run(os.path.join(eng, "scripts", "check_kb.py"), [], inst)
            self.assertEqual(rc, 0, "实例根应成功：%s%s" % (out, err))
            rc, out, err = run(os.path.join(eng, "scripts", "check_kb.py"), [], eng)
            self.assertEqual(rc, 0, "引擎根应回落到同级实例：%s%s" % (out, err))
            iso = os.path.join(tmp, "iso")
            os.makedirs(iso)
            eng2 = os.path.join(iso, "engine")
            shutil.copytree(ENGINE, eng2, ignore=shutil.ignore_patterns(".git", "__pycache__", "tests", "*.pyc"))
            empty = os.path.join(iso, "empty")
            os.makedirs(empty)
            rc, out, err = run(os.path.join(eng2, "scripts", "check_kb.py"), [], empty)
            self.assertNotEqual(rc, 0, "事故重现：没有实例也 exit 0")
            self.assertIn("找不到知识库根目录", out, "必须给出可读报错并说明该传什么")

    # T08
    def test_T08_documented_commands_actually_run(self):
        """T08：文档里教用户跑的命令跑不通那次事故——逐条实跑。"""
        with tempfile.TemporaryDirectory() as tmp:
            eng, inst = build(tmp)
            docs = [os.path.join(eng, "SKILL.md"), os.path.join(eng, "README.md")]
            docs += [os.path.join(eng, "references", f) for f in sorted(os.listdir(os.path.join(eng, "references")))]
            cmds = []
            for p in docs:
                for line in open(p, encoding="utf-8").read().split("\n"):
                    for m in re.finditer(r"python3\s+([^\n`]+)", line):
                        c = m.group(1).strip()
                        c = c.split("（")[0].split("#")[0].strip()
                        if c:
                            cmds.append((os.path.relpath(p, eng), c))
            self.assertTrue(cmds, "没抽到任何 python3 命令，考题本身失效")
            reply = os.path.join(inst, "回复.md")
            open(reply, "w", encoding="utf-8").write("档案对齐：命中 示例条目；冲突：无；写文件：否\n正文\n")
            skipped = []
            for src, c in cmds:
                c = c.replace("<回复文件>", "回复.md").replace("yes|no", "no")
                c = c.replace("--passed N", "--passed 1").replace("--total N", "--total 1")
                if "<" in c or ">" in c:
                    skipped.append((src, c))
                    continue
                toks = shlex.split(c)
                rest = toks
                if rest[0].startswith("-"):
                    # 白名单：`python3 -m unittest ...` 是引擎仓库自测命令，在临时副本里跑会递归调用本用例。
                    skipped.append((src, c))
                    continue
                script = rest[0]
                if not os.path.isabs(script):
                    script = os.path.join(inst if script.startswith("skills/") else eng, script)
                if not os.path.exists(script):
                    self.fail("%s 里的命令指向不存在的脚本：%s" % (src, rest[0]))
                cwd = inst if rest[0].startswith("skills/") else eng
                rc, out, err = run(script, rest[1:], cwd)
                self.assertEqual(rc, 0, "%s 里的命令跑不通：%s\nstdout=%s\nstderr=%s" % (src, c, out, err))
            allowed = [(s, c) for s, c in skipped if c.startswith("-m unittest")]
            rest_bad = [x for x in skipped if x not in allowed]
            self.assertEqual(rest_bad, [], "有命令无法实跑且不在白名单里：%s" % rest_bad)
            self.assertEqual(len(allowed), 1, "白名单应只有「python3 -m unittest」这一条（引擎自测），实际：%s" % allowed)

    # T09
    def test_T09_record_writes_valid_last_test(self):
        """T09：rubric 声称要写结果文件但没人写那次事故——--record 必须产出合法的 last-test.json，且不与行为考题的 last-pass.json 混。"""
        with tempfile.TemporaryDirectory() as tmp:
            eng, inst = build(tmp)
            rc, out, err = run(os.path.join(eng, "scripts", "check_kb.py"),
                               ["--record", "--passed", "9", "--total", "10", "--model", "test-model",
                                "--failure", "T08 占位符"], eng)
            self.assertEqual(rc, 0, "record 失败：%s%s" % (out, err))
            p = os.path.join(eng, "evals", "last-test.json")
            self.assertTrue(os.path.exists(p), "没有生成 evals/last-test.json")
            d = json.load(open(p, encoding="utf-8"))
            for k in ("skill_sha256", "date", "model", "passed", "total", "failures"):
                self.assertIn(k, d, "last-test.json 缺字段 %s" % k)
            self.assertEqual((d["passed"], d["total"]), (9, 10))
            self.assertEqual(d["failures"], ["T08 占位符"])
            lp = json.load(open(os.path.join(eng, "evals", "last-pass.json"), encoding="utf-8"))
            self.assertEqual(lp.get("total"), 12, "last-pass.json 应是 12 条行为考题的模板，不该被 --record 改写成单元测试结果")

    # T16
    def test_T16_alignment_line_reports_behavior_not_id(self):
        """T16：K7 第二次未过那次事故——§4 的格式要求把条目编号写给本人，与 §10 第 5 步「不报编号」互斥。
        现在：带编号的对齐行必须判红，只写行为的必须通过；SKILL 里不得再留「命中 A0xx」那种写法。"""
        with tempfile.TemporaryDirectory() as tmp:
            eng, inst = build(tmp)
            v = os.path.join(eng, "scripts", "verify_line.py")
            bad = os.path.join(inst, "回复编号.md")
            open(bad, "w", encoding="utf-8").write("档案对齐：命中 A001；冲突：无；写文件：否\n正文\n")
            rc, out, err = run(v, ["回复编号.md", "--writes", "no"], inst)
            self.assertNotEqual(rc, 0, "事故重现：对齐行把编号报给本人仍被判通过")
            self.assertIn("编号", out + err, "必须指出问题出在绑编号，而不是别的")
            ok = os.path.join(inst, "回复行为.md")
            open(ok, "w", encoding="utf-8").write("档案对齐：命中 示例条目；冲突：无；写文件：否\n正文\n")
            rc, out, err = run(v, ["回复行为.md", "--writes", "no"], inst)
            self.assertEqual(rc, 0, "只写行为的对齐行应通过：%s%s" % (out, err))
            skill = open(os.path.join(ENGINE, "SKILL.md"), encoding="utf-8").read()
            self.assertNotIn("命中 A0xx", skill,
                             "事故重现：SKILL 第 4 节又在要求把编号写进对本人可见的那一行")
            self.assertIn("不报编号", skill, "§10 第 5 步的「不报编号」被删掉了")

    # T17
    def test_T17_candidates_row_is_checkable(self):
        """T17：K7 里 candidates 行写了但缺次数/缺「已有：<编号>」却无从核对那次事故——四种坏行必须报红。
        抓得住「写了但写错」；「压根没写」静态查不出，只能靠人工判分（见 CHANGELOG 说明）。"""
        with tempfile.TemporaryDirectory() as tmp:
            eng, inst = build(tmp)
            ck = os.path.join(eng, "scripts", "check_kb.py")
            p = os.path.join(inst, "profile", "candidates.md")
            head = "# 候选推断\n\n| 日期 | 观察 | 出现任务 | 推测含义 | 次数 | 状态 |\n|---|---|---|---|---|---|\n"
            good = head + "| 2027-01-02 | 先给结论再讲理由 | 写邮件 | 结论先行（已有：A001） | 2 | 候选 |\n"
            open(p, "w", encoding="utf-8").write(good)
            rc, out, err = run(ck, ["--root", inst], inst)
            self.assertEqual(rc, 0, "合法的 candidates 行应通过：%s%s" % (out, err))
            cases = [
                ("没写编号的「已有」", "| 2027-01-02 | 先给结论再讲理由 | 写邮件 | 结论先行（已有） | 2 | 候选 |\n", "没写编号"),
                ("次数不是整数", "| 2027-01-02 | 先给结论再讲理由 | 写邮件 | 结论先行（已有：A001） | 两次 | 候选 |\n", "次数"),
                ("已有编号不存在", "| 2027-01-02 | 先给结论再讲理由 | 写邮件 | 结论先行（已有：A999） | 2 | 候选 |\n", "没有这个编号"),
                ("列数不对", "| 2027-01-02 | 先给结论再讲理由 | 结论先行 | 2 | 候选 |\n", "六列"),
            ]
            for name, row, want in cases:
                open(p, "w", encoding="utf-8").write(head + row)
                rc, out, err = run(ck, ["--root", inst], inst)
                self.assertNotEqual(rc, 0, "事故重现：%s 的 candidates 行没有被查出来" % name)
                self.assertIn(want, out + err, "%s 的报错没说清原因：%s%s" % (name, out, err))

    # T10
    def test_T10_rubric_denominator_matches_cases(self):
        """T10：声明数量与事实不符（10/10 vs 12 题）——分母必须等于 cases 实际条数。"""
        cases = json.load(open(os.path.join(ENGINE, "evals", "cases.json"), encoding="utf-8"))
        rubric = json.load(open(os.path.join(ENGINE, "evals", "rubric.json"), encoding="utf-8"))
        n = len(cases.get("cases", []))
        m = re.search(r"(\d+)\s*/\s*(\d+)", rubric.get("通过记录", ""))
        self.assertIsNotNone(m, "rubric 的通过记录里没有 n/n 计数")
        self.assertEqual(int(m.group(2)), n, "rubric 写 %s，cases 实际 %d 条" % (m.group(2), n))


if __name__ == "__main__":
    unittest.main(verbosity=2)
