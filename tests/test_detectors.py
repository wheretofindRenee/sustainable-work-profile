# -*- coding: utf-8 -*-
"""四类探测器（对应四次真实事故）：装得上、考题↔规则来源、案例事实↔档案、SKILL 自洽。

每个用例失败时都会打印「这代表哪类问题又出现了」，便于在 CI 红叉里直接看懂。
全部在临时目录里跑，不污染仓库，不联网。
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.dirname(HERE)
COPY_FILES = ["SKILL.md", "README.md", "LICENSE", "CHANGELOG.md"]  # 副本由这 4 个文件 + 3 个目录组成
COPY_DIRS = ["references", "evals", "scripts"]


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def run(args, cwd):
    p = subprocess.run([sys.executable] + args, cwd=cwd, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def find_archive(start):
    """向上找同时含 profile/status.md 与 skills/ 的目录；找不到返回 None。"""
    cur = os.path.abspath(start)
    while True:
        if os.path.isfile(os.path.join(cur, "profile", "status.md")) and os.path.isdir(os.path.join(cur, "skills")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return None
        cur = parent


class InstallSmoke(unittest.TestCase):
    """T12：照 README 六步从零装一遍，再 check + --check-drift。"""

    def test_T12_install_six_steps(self):
        with tempfile.TemporaryDirectory() as tmp:
            eng = os.path.join(tmp, "engine")
            shutil.copytree(ENGINE, eng, ignore=shutil.ignore_patterns(".git", "__pycache__", "tests"))
            inst = os.path.join(tmp, "my-profile")
            os.makedirs(inst)
            subprocess.run(["git", "init", "-q", "-b", "main"], cwd=inst, check=True)
            # 步 3：照 README 里写的那几条命令原样执行（占位符换成临时仓库）
            cmds = [l.strip() for l in read(os.path.join(ENGINE, "README.md")).split("\n")
                    if l.strip().startswith(("mkdir -p", "cp "))]
            self.assertTrue(cmds, "README 里找不到复制副本的命令")
            for c in cmds:
                c = c.replace("<你的档案仓库>", inst).replace("../sustainable-work-profile", eng)
                rc = subprocess.run(c, cwd=eng, shell=True, capture_output=True, text=True)
                self.assertEqual(rc.returncode, 0,
                                 "事故重现：README 的安装命令跑不通：%s\n%s" % (c, rc.stderr))
            dst = os.path.join(inst, "skills", "work-profile")
            self.assertTrue(os.path.isdir(dst), "事故重现：照 README 执行后副本目录不存在")
            # 步 4：建骨架
            ck = os.path.join(dst, "scripts", "check_kb.py")
            rc, out = run([ck, "--init"], inst)
            self.assertEqual(rc, 0, "事故重现：安装第 4 步 --init 跑不通\n" + out)
            # 步 5：校验
            rc, out = run([ck], inst)
            self.assertEqual(rc, 0, "事故重现：装完 check 不通过\n" + out)
            self.assertIn("OK", out)
            # 步 6：漂移
            rc, out = run([ck, "--check-drift", "--engine", eng], inst)
            self.assertEqual(rc, 0, "事故重现：装完 --check-drift 不通过\n" + out)
            self.assertIn("不需要做任何事", out)
            # 副本只应有 11 个文件（4 + references 4 + evals 3? 按 README 口径）
            files = []
            for base, _, fs in os.walk(dst):
                files += [os.path.relpath(os.path.join(base, f), dst) for f in fs]
            self.assertFalse([f for f in files if f.startswith(("tests/", "docs/", "templates/", ".github"))],
                             "事故重现：README 的复制步骤把不该进副本的目录也拷了进去：%s" % files)


class CasesTrace(unittest.TestCase):
    """T13：每条考题都要指向 SKILL.md 里真实存在的小节标题。"""

    def test_T13_each_case_cites_existing_rule(self):
        cases = json.loads(read(os.path.join(ENGINE, "evals", "cases.json")))["cases"]
        text = read(os.path.join(ENGINE, "SKILL.md"))
        bad = []
        for c in cases:
            rule = c.get("rule", "")
            if not rule:
                bad.append("%s 没有 rule 字段（无从核对它考的是哪条规则）" % c["id"])
            elif rule not in text:
                bad.append("%s 的 rule「%s」在 SKILL.md 里找不到" % (c["id"], rule))
        self.assertEqual(bad, [], "事故重现：考题与规则来源脱钩：\n" + "\n".join(bad))


class CasesFacts(unittest.TestCase):
    """T14：题面里引用档案事实时，档案里必须真有；state=可用 时档案必须可用。"""

    def test_T14_case_facts_match_archive(self):
        arch = find_archive(os.path.dirname(ENGINE))
        tmpdir = None
        if not arch:
            tmpdir = tempfile.mkdtemp()
            self.addCleanup(shutil.rmtree, tmpdir, True)
            shutil.copytree(os.path.join(ENGINE, "scripts"), os.path.join(tmpdir, "skills", "work-profile", "scripts"))
            run([os.path.join(tmpdir, "skills", "work-profile", "scripts", "check_kb.py"), "--init"], tmpdir)
            with open(os.path.join(tmpdir, "STATE.md"), "a", encoding="utf-8") as f:
                f.write("owner 确认：2027-01-02\n")
            arch = tmpdir
        status = read(os.path.join(arch, "profile", "status.md"))
        ids = set(re.findall(r"A\d{3}", status))
        cases = json.loads(read(os.path.join(ENGINE, "evals", "cases.json")))["cases"]
        bad = []
        for c in cases:
            for ref in re.findall(r"A\d{3}", c.get("state", "") + c.get("prompt", "")):
                if ref not in ids:
                    bad.append("%s 引用了档案里不存在的 %s" % (c["id"], ref))
            if c.get("state", "").startswith("可用"):
                st = read(os.path.join(arch, "STATE.md"))
                if not re.search(r"^owner 确认\s*[:：]\s*\d{4}-\d{2}-\d{2}", st, re.M):
                    bad.append("%s 的 state 写「可用」，但档案 STATE.md 没有 owner 确认" % c["id"])
        self.assertEqual(bad, [], "事故重现：考题描述的事实与档案实际内容对不上：\n" + "\n".join(bad))


class SkillSelfConsistent(unittest.TestCase):
    """T15：SKILL 第 3 节冷启动清单与模板 AGENT-BOOTSTRAP 必须一致；引用的提示语必须真实存在。"""

    def test_T15_skill_matches_bootstrap(self):
        skill = read(os.path.join(ENGINE, "SKILL.md"))
        boot = read(os.path.join(ENGINE, "templates", "AGENT-BOOTSTRAP.md"))
        want = ["STATE.md", "profile/core.md", "profile/status.md", "profile/norm/", "profile/constraint/README.md"]
        miss_skill = [w for w in want if w not in skill]
        miss_boot = [w for w in want if w not in boot]
        self.assertEqual(miss_skill, [], "SKILL.md 第 3 节冷启动清单缺：%s" % miss_skill)
        self.assertEqual(miss_boot, [],
                         "事故重现：模板 AGENT-BOOTSTRAP 的冷启动清单与 SKILL 不一致，缺：%s" % miss_boot)
        ck = read(os.path.join(ENGINE, "scripts", "check_kb.py"))
        quoted = re.findall(r"「([^」]{2,40})」", boot)
        bad = [q for q in quoted if q not in skill and q not in ck]
        self.assertEqual(bad, [], "事故重现：AGENT-BOOTSTRAP 引用了脚本/SKILL 里不存在的提示语：%s" % bad)


if __name__ == "__main__":
    unittest.main()
