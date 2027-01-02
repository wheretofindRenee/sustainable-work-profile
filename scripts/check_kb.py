#!/usr/bin/env python3
"""work-profile 知识库校验（只用 Python 标准库，兼容 3.8）。

用法：python3 scripts/check_kb.py [--root DIR] [--sync]
      python3 scripts/check_kb.py --fingerprint [--instance DIR]  # 写实例 STATE.md 的 skill_fingerprint
      python3 scripts/check_kb.py --version                       # 只打印，不写盘
      python3 scripts/check_kb.py --check-update [--instance DIR] # 只读本地文件，不发网络请求
      python3 scripts/check_kb.py --check-drift [--instance DIR] [--engine DIR]
      python3 scripts/check_kb.py --record --passed N --total N [--model X] [--failure 描述 ...]  # 写 evals/last-test.json
      python3 scripts/check_kb.py --init [--root DIR]            # 在空仓库里建档案骨架（已存在的不覆盖）

检查：skill 文件齐全；编号全局唯一且有状态行；状态合法；被取代写取代者；分层文件头合法且不超预算；
核心层硬上限 150；负向约束只引用存在且未被取代的编号；candidates 行六列、次数为整数、「已有：<编号>」指向现存未取代条目；
全仓 .md/.json 敏感信息扫描。
除 --sync / --fingerprint / --record 外，本脚本不写任何文件；未知参数一律报错退出。
"""
import datetime
import glob
import hashlib
import json
import os
import re
import sys

USAGE = __doc__.strip().split("\n")[0]
FLAGS = {"--sync", "--fingerprint", "--version", "--check-update", "--check-drift", "--record", "--init", "--help"}
VALUED = {"--root", "--instance", "--engine", "--model", "--passed", "--total", "--failure"}


def die(msg, code=2):
    sys.stderr.write(str(msg).rstrip() + "\n")
    sys.exit(code)


def parse_args(argv):
    flags, vals, failures = set(), {}, []
    i = 0
    while i < len(argv):
        t = argv[i]
        if t in ("-h", "--help"):
            print(USAGE)
            print("可用参数：" + " ".join(sorted(FLAGS | VALUED | {"-h"})))
            sys.exit(0)
        if t in FLAGS:
            flags.add(t)
            i += 1
        elif t in VALUED:
            if i + 1 >= len(argv):
                die("参数 %s 缺少取值" % t)
            if t == "--failure":
                failures.append(argv[i + 1])
            else:
                if t in vals:
                    die("参数 %s 重复出现" % t)
                vals[t] = argv[i + 1]
            i += 2
        else:
            die("未知参数：%s\n可用参数：%s" % (t, " ".join(sorted(FLAGS | VALUED | {"-h"}))))
    return flags, vals, failures


FLAGSET, ARGV, FAILURES = parse_args(sys.argv[1:])

# ---------- 路径解析 ----------
SD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 本 skill 目录


def _isroot(d):
    return os.path.isdir(os.path.join(d, "profile")) and os.path.isdir(os.path.join(d, "skills"))


def _isengine(d):
    return os.path.isfile(os.path.join(d, "SKILL.md")) and os.path.isfile(os.path.join(d, "scripts", "check_kb.py"))


def _up(start, pred):
    d = os.path.abspath(start)
    while True:
        if pred(d):
            return d
        if d == os.path.dirname(d):
            return None
        d = os.path.dirname(d)


def _find_under(start):
    if not start or not os.path.isdir(start):
        return None
    hits = []
    for n in sorted(os.listdir(start)):
        p = os.path.join(start, n)
        if os.path.isdir(p) and _isroot(p):
            hits.append(p)
    return hits[0] if len(hits) == 1 else None


def resolve_instance():
    if "--instance" in ARGV:
        d = os.path.abspath(ARGV["--instance"])
        if not _isroot(d):
            die("--instance 指向的目录不是实例仓库（需同时含 profile/ 与 skills/）：%s" % d)
        return d
    return _find_instance_auto()


def _find_instance_auto():
    for start in (SD, os.getcwd()):
        hit = _up(start, _isroot)
        if hit:
            return hit
    return _find_under(os.path.dirname(SD))


INSTANCE = resolve_instance()


def skill_files(d):
    fs = [os.path.join(d, "SKILL.md")]
    for sub, pat in (("references", "*.md"), ("scripts", "*.py")):
        fs += sorted(glob.glob(os.path.join(d, sub, pat)))
    return [f for f in fs if os.path.exists(f)]


def fingerprint(d):
    if not _isengine(d):
        die("不是引擎目录（需含 SKILL.md 与 scripts/check_kb.py）：%s" % d)
    h = hashlib.sha256()
    for f in skill_files(d):
        h.update(os.path.relpath(f, d).replace(os.sep, "/").encode("utf-8"))
        h.update(b"\0")
        try:
            h.update(open(f, "rb").read())
        except OSError as e:
            die("读取失败：%s（%s）" % (f, e))
        h.update(b"\0")
    return h.hexdigest()


def engine_version(d):
    p = os.path.join(d, "SKILL.md")
    try:
        head = open(p, encoding="utf-8").read(400)
    except OSError as e:
        die("读取失败：%s（%s）" % (p, e))
    m = re.search(r"v\d+\.\d+", head)
    return m.group(0) if m else "unknown"


def resolve_engine():
    if "--engine" in ARGV:
        d = os.path.abspath(ARGV["--engine"])
        if not _isengine(d):
            die("--engine 指向的目录不是引擎（需含 SKILL.md 与 scripts/check_kb.py）：%s" % d)
        return d
    inst = INSTANCE
    if _isengine(SD) and not (inst and os.path.abspath(SD).startswith(os.path.abspath(inst) + os.sep)):
        return os.path.abspath(SD)
    bases = []
    if inst:
        bases.append(os.path.dirname(os.path.abspath(inst)))
    bases.append(os.path.dirname(os.path.abspath(SD)))
    for b in bases:
        if not os.path.isdir(b):
            continue
        for n in sorted(os.listdir(b)):
            p = os.path.join(b, n)
            if _isengine(p) and os.path.abspath(p) != os.path.abspath(SD):
                return os.path.abspath(p)
    hit = _up(inst or SD, _isengine)
    if hit:
        return hit
    return None


# ---------- 版本指纹 / 更新检查 / 漂移 ----------
def write_state_fp(fp):
    if not INSTANCE:
        die("未找到实例仓库：请加 --instance <实例目录>（需含 profile/ 与 skills/）", 1)
    p = os.path.join(INSTANCE, "STATE.md")
    try:
        t = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
    except OSError as e:
        die("读取失败：%s（%s）" % (p, e))
    line = "skill_fingerprint: " + fp
    if re.search(r"^skill_fingerprint:.*$", t, re.M):
        t = re.sub(r"^skill_fingerprint:.*$", line, t, count=1, flags=re.M)
    else:
        t = t.rstrip("\n") + "\n\n## 版本\n" + line + "\n"
    try:
        open(p, "w", encoding="utf-8").write(t)
    except OSError as e:
        die("写入失败：%s（%s）" % (p, e))
    return p


def _load_json(p):
    try:
        return json.load(open(p, encoding="utf-8"))
    except ValueError as e:
        die("不是合法 JSON：%s（%s）" % (p, e))
    except OSError as e:
        die("读取失败：%s（%s）" % (p, e))


def cache_path():
    return os.path.join(INSTANCE or SD, ".profile-update-cache.json")


def upstream_fp():
    for p in (os.path.join(INSTANCE or SD, ".profile-upstream.json"), os.path.join(SD, "UPSTREAM.json")):
        if os.path.exists(p):
            d = _load_json(p)
            if not isinstance(d, dict) or "fingerprint" not in d:
                die("%s 缺少 fingerprint 字段" % p)
            return d["fingerprint"]
    return None


def check_update():
    today = datetime.date.today().isoformat()
    cache = cache_path()
    c = None
    if os.path.exists(cache):
        c = _load_json(cache)
    if not isinstance(c, dict) or c.get("checked_at") != today:
        up = upstream_fp()
        if not up:
            return 0
        c = {"checked_at": today, "upstream": up}
        try:
            open(cache, "w", encoding="utf-8").write(json.dumps(c, ensure_ascii=False, indent=1))
        except OSError as e:
            die("写入缓存失败：%s（%s）" % (cache, e))
    local = fingerprint(SD)
    if c.get("upstream") and c["upstream"] != local:
        print("本地 UPSTREAM 记录与当前引擎不同：本地 %s / 记录 %s；只提示，等本人确认后再更新，本脚本不替换任何文件。"
              % (local[:12], str(c["upstream"])[:12]))
    return 0


def check_drift():
    if not INSTANCE:
        print("这次没核对成：本机没找到你的档案仓库（缺 profile/ 与 skills/），所以不知道你的是不是最新。"
              "在你的档案仓库根目录执行即可，或加 --instance <目录>。")
        return 2
    copy = os.path.join(INSTANCE, "skills", "work-profile")
    if not os.path.isdir(copy):
        print("这次没核对成：你的档案仓库里没有 skills/work-profile/ 这份规则手册，所以没法比。"
              "按 README 安装第 3 步重新放一份就行。")
        return 2
    eng = resolve_engine()
    if not eng:
        print("这次没核对成：本机没有公开版那份可以比，所以不知道你的是不是最新。"
              "你不需要做什么，这不是出错，只是这次没查成。")
        return 2
    cv, ev = engine_version(copy), engine_version(eng)
    if fingerprint(copy) == fingerprint(eng):
        print("你档案里的规则手册是最新版（%s），和公开版完全一致，你不需要做任何事。" % ev)
        return 0
    if cv != ev:
        print("你档案里的规则手册是 %s，公开版已经是 %s 了，所以这条检查没通过。"
              "需要你决定要不要更新：更新方法在 README 的「版本与更新」一节，"
              "不更新也能继续用，只是 AI 会按旧规则办事。" % (cv, ev))
        return 1
    print("你档案里的规则手册和公开版都写着 %s，但内容有一处对不上，所以这条检查没通过。"
          "这通常是有人手改过副本；如果你没改过，把它换回公开版那份就行。" % ev)
    return 1


def record():
    for k in ("--passed", "--total"):
        if k not in ARGV:
            die("--record 需要 %s <整数>" % k)
    try:
        passed, total = int(ARGV["--passed"]), int(ARGV["--total"])
    except ValueError:
        die("--passed / --total 必须是整数")
    if passed < 0 or total <= 0 or passed > total:
        die("--passed 必须 0..--total，且 --total > 0（收到 %d/%d）" % (passed, total))
    d = os.path.join(SD, "evals")
    if not os.path.isdir(d):
        die("找不到 evals/ 目录：%s" % d, 1)
    p = os.path.join(d, "last-test.json")
    data = {"skill_sha256": fingerprint(SD), "date": datetime.date.today().isoformat(),
            "model": ARGV.get("--model", ""), "passed": passed, "total": total,
            "failures": list(FAILURES)}
    try:
        open(p, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    except OSError as e:
        die("写入失败：%s（%s）" % (p, e))
    print("已写入 %s：%d/%d，失败 %d 条" % (p, passed, total, len(FAILURES)))
    return 0


# ---------- 建档骨架 ----------
SKELETON = {
    "STATE.md": "# 状态\n\n写入方式：pr\nowner 确认：\nskill_version: （跑 --version 查看当前值）\n"
                "skill_fingerprint: （跑 --fingerprint 写入）\n上次停在：\n\n## 待办\n- 无\n",
    "profile/core.md": "---\nreadonly: true\n---\n\n# 核心层\n\n每次必读。身份、红线与授权、立场写在这里；条目用 A0xx 编号。"
                       "软预算 120 行、硬上限 150 行。\n\n## 条目\n",
    "profile/status.md": "| 编号 | 标题 | 类型 | 位置 | 日期 | 状态 | 备注 |\n"
                         "| --- | --- | --- | --- | --- | --- | --- |\n",
    "profile/inbox.md": "# 收件箱\n\n格式：`- 日期 类型｜「原话」｜状态`\n",
    "profile/CHANGELOG.md": "# 档案变更日志\n\n由 `--sync` 自动追加新增条目。\n",
    "AGENT-BOOTSTRAP.md": "# 给任何 agent：开场先读这里\n\n"
                         "1. 读 `skills/work-profile/SKILL.md`，从第 2 节「知识库状态」开始照做。\n"
                         "2. 本仓库就是知识库：写回方式见 `skills/work-profile/references/git-ops.md`，"
                         "写入方式（direct / pr）以 STATE.md 为准。\n"
                         "3. 冷启动时跑一次 `python3 skills/work-profile/scripts/check_kb.py --check-update`："
                         "它只读本仓库的 `UPSTREAM.json` / `.profile-upstream.json`，不发网络请求；"
                         "提示有新版本只复述给本人，等本人点头再更新，不得自动替换任何文件。\n"
                         "4. 本次用的是哪版，看 STATE.md 的 `skill_version` 与 `skill_fingerprint`；"
                         "与 `python3 skills/work-profile/scripts/check_kb.py --version` 现算值不一致就先停下报告。\n"
                         "5. 副本与公开版是否一致：`python3 skills/work-profile/scripts/check_kb.py --check-drift`；"
                         "不一致时只告诉本人、不自动覆盖。\n",
}


def cmd_init():
    base = os.path.abspath(ARGV.get("--root") or os.getcwd())
    if not os.path.isdir(os.path.join(base, "skills", "work-profile")):
        die("这里没有 skills/work-profile/：先把引擎副本放进来（README 安装第 3 步），再跑 --init。", 1)
    made, kept = [], []
    for rel, body in sorted(SKELETON.items()):
        path = os.path.join(base, rel)
        if os.path.exists(path):
            kept.append(rel)
            continue
        d = os.path.dirname(path)
        if d and not os.path.isdir(d):
            os.makedirs(d)
        open(path, "w", encoding="utf-8").write(body)
        made.append(rel)
    print("已建：%s" % ("、".join(made) if made else "无（都已存在）"))
    if kept:
        print("已存在、未覆盖：%s" % "、".join(kept))
    print("下一步：补齐 STATE.md 的 owner 确认，再跑 python3 skills/work-profile/scripts/check_kb.py")
    return 0


if "--version" in FLAGSET:
    print("skill_version: " + engine_version(SD))
    print("skill_fingerprint: " + fingerprint(SD))
    print("skill_dir: " + SD)
    sys.exit(0)
if "--fingerprint" in FLAGSET:
    fp = fingerprint(SD)
    print("skill_fingerprint: " + fp)
    print("已写入 " + write_state_fp(fp))
    sys.exit(0)
if "--check-update" in FLAGSET:
    sys.exit(check_update())
if "--check-drift" in FLAGSET:
    sys.exit(check_drift())
if "--record" in FLAGSET:
    sys.exit(record())
if "--init" in FLAGSET:
    sys.exit(cmd_init())


# ---------- 校验主体 ----------
def find_root(start):
    hit = _up(start, _isroot)
    if hit:
        return hit
    return _find_under(start)


R = None
if "--root" in ARGV:
    R = os.path.abspath(ARGV["--root"])
    if not _isroot(R):
        die("--root 指向的目录不是实例仓库（需同时含 profile/ 与 skills/）：%s" % R, 1)
else:
    R = find_root(os.getcwd()) or INSTANCE
if not R or not _isroot(R):
    print("找不到知识库根目录：当前目录（%s）及其上级、下级都没有同时含 profile/ 与 skills/ 的目录。" % os.getcwd())
    print("请在实例仓库内运行，或加 --root <实例仓库路径>（该目录下应有 profile/ 与 skills/）。")
    sys.exit(1)

P = os.path.join(R, "profile")
ITEM = re.compile(r"^\s*(?:- |\d+\. )\[A(\d{3})\]\s*(.*)$")
STATES = ("现行", "被取代", "待确认")
SENSITIVE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)|[\w.+-]+@[\w-]+\.[A-Za-z]{2,}|(?<!\d)\d{17}[\dXx](?!\d)|(?i:password|secret|api[_-]?key|token)\s*[:=]\s*\S{6,}")
SKILL_FILES = ["SKILL.md", "references/schema.md", "references/intake.md", "references/maintenance.md",
               "references/git-ops.md", "scripts/check_kb.py", "scripts/verify_line.py"]


def read_text(p):
    try:
        return open(p, encoding="utf-8").read()
    except UnicodeDecodeError as e:
        die("文件不是 UTF-8 编码：%s（%s）" % (p, e))
    except OSError as e:
        die("读取失败：%s（%s）" % (p, e))


def entry_files():
    fs = [os.path.join(P, "core.md")]
    fs += sorted(glob.glob(os.path.join(P, "norm", "*.md")))
    fs += sorted(f for f in glob.glob(os.path.join(P, "project", "*.md")) if not f.endswith("README.md"))
    fs += sorted(f for f in glob.glob(os.path.join(P, "archive", "*.md")) if not f.endswith("README.md"))
    return [f for f in fs if os.path.exists(f)]


def where(f, sec):
    rel = os.path.relpath(f, P)[:-3]
    return ("核心" if rel == "core" else rel) + "§" + sec


def entries():
    out = []
    for f in entry_files():
        sec = ""
        code = False
        for l in read_text(f).split("\n"):
            if l.strip().startswith("```"):
                code = not code
            if code:
                continue
            if l.startswith("## "):
                sec = l[3:].strip()
            m = ITEM.match(l)
            if m:
                d = re.search(r"\d{4}-\d{2}-\d{2}", m.group(2))
                title = re.sub(r"[*`]", "", m.group(2))[:20].replace("|", "/")
                out.append(("A" + m.group(1), title, where(f, sec), d.group(0) if d else ""))
    return out


def status_rows():
    rows = {}
    sp = os.path.join(P, "status.md")
    if os.path.exists(sp):
        for l in read_text(sp).split("\n"):
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            if len(c) == 7 and re.match(r"A\d{3}$", c[0]):
                rows[c[0]] = c
    return rows


def candidates_rows(rows):
    """profile/candidates.md 的行必须可核对：六列、次数是整数、写「已有」就得带现存编号。"""
    errs = []
    p = os.path.join(P, "candidates.md")
    if not os.path.exists(p):
        return errs
    for n, l in enumerate(read_text(p).split("\n"), 1):
        s = l.strip()
        if not s.startswith("|") or not s.strip("|-: "):
            continue
        c = [x.strip() for x in s.strip("|").split("|")]
        if c[0] == "日期":
            continue
        if len(c) != 6:
            errs.append("profile/candidates.md 第 %d 行应是六列（日期|观察|出现任务|推测含义|次数|状态），实际 %d 列" % (n, len(c)))
            continue
        if not c[4].isdigit():
            errs.append("profile/candidates.md 第 %d 行的次数不是整数：%r" % (n, c[4]))
        for a in [m.group(1) for m in re.finditer(r"已有：\s*(A\d{3})", s)] or \
                 ([""] if "已有" in s else []):
            if not a:
                errs.append("profile/candidates.md 第 %d 行写了「已有」但没写编号（应为「已有：A012」）" % n)
            elif a not in rows:
                errs.append("profile/candidates.md 第 %d 行写「已有：%s」，但知识库里没有这个编号" % (n, a))
            elif rows[a][5] == "被取代":
                errs.append("profile/candidates.md 第 %d 行写「已有：%s」，但这条已被取代" % (n, a))
    return errs


def front_matter(t):
    if not t.startswith("---\n") or "\n---" not in t[4:]:
        return None
    fm = {}
    for l in t[4:].split("\n---", 1)[0].split("\n"):
        m = re.match(r"^([a-z_]+):\s*(.*)$", l)
        if not m:
            return None
        fm[m.group(1)] = m.group(2).strip()
    return fm


def check():
    errs = []
    for f in SKILL_FILES:
        if not os.path.exists(os.path.join(R, "skills", "work-profile", f)):
            errs.append("缺少 skills/work-profile/%s" % f)
    for f in ("STATE.md", "profile/core.md", "profile/status.md", "profile/inbox.md", "profile/CHANGELOG.md"):
        if not os.path.exists(os.path.join(R, f)):
            errs.append("缺少 %s" % f)
    if errs:
        return errs
    st = os.path.join(R, "STATE.md")
    if not re.search(r"^owner 确认\s*[:：]\s*\d{4}-\d{2}-\d{2}", read_text(st), re.M):
        print("提示：STATE.md 未写「owner 确认：<YYYY-MM-DD>」，agent 会判为「待确认」（冒号全/半角等价）。")
    ents = entries()
    ids = [e[0] for e in ents]
    rows = status_rows()
    errs += candidates_rows(rows)
    errs += ["编号重复：%s" % i for i in sorted({i for i in ids if ids.count(i) > 1})]
    errs += ["%s 没有状态行（运行 --sync）" % i for i in ids if i not in rows]
    errs += ["状态表有多余编号 %s（条目已不在任何文件里）" % i for i in rows if i not in ids]
    for i, c in rows.items():
        if c[5] not in STATES:
            errs.append("%s 状态不合法：%s" % (i, c[5]))
        if c[5] == "被取代" and not re.search(r"A\d{3}", c[6]):
            errs.append("%s 被取代但没写取代者" % i)
        if c[5] == "待确认" and len(c[6]) < 2:
            errs.append("%s 待确认但没写原因" % i)
    n = len(read_text(os.path.join(P, "core.md")).rstrip("\n").split("\n"))
    if n > 150:
        errs.append("核心层 %d 行超过硬上限 150；归位或降级到 norm/，不要删除" % n)
    core_fm = front_matter(read_text(os.path.join(P, "core.md")))
    if core_fm is None or core_fm.get("readonly") != "true":
        errs.append("profile/core.md 文件头缺 readonly: true（只读护栏，见 references/schema.md）")
    for f in sorted(glob.glob(os.path.join(P, "constraint", "*.md"))):
        cfm = front_matter(read_text(f))
        if cfm is None or cfm.get("readonly") != "true":
            errs.append("%s 文件头缺 readonly: true（只读护栏）" % os.path.relpath(f, R))
    if INSTANCE:
        lab = os.path.join(INSTANCE, "calibration", "labels.json")
        if os.path.exists(lab):
            try:
                ok_lab = json.load(open(lab, encoding="utf-8")).get("readonly") is True
            except ValueError:
                ok_lab = False
            if not ok_lab:
                errs.append("calibration/labels.json 缺 \"readonly\": true（只读护栏）")
    for d in ("norm", "constraint", "project", "assets"):
        for f in sorted(glob.glob(os.path.join(P, d, "*.md"))):
            t = read_text(f)
            fm = front_matter(t)
            rel = os.path.relpath(f, R)
            if fm is None:
                errs.append("%s 缺少文件头" % rel)
                continue
            for k in ("layer", "topic", "load_when", "share", "budget_lines"):
                if k not in fm:
                    errs.append("%s 文件头缺 %s" % (rel, k))
            if fm.get("layer") != d:
                errs.append("%s 的 layer 应为 %s" % (rel, d))
            if fm.get("share") not in ("slice-ok", "controller-only"):
                errs.append("%s 的 share 取值不合法" % rel)
            if not re.match(r"^(?:\[.+\]|[\w.]+)$", fm.get("load_when", "")):
                errs.append("%s 的 load_when 应为「[标签, 标签]」或单个纯字符串" % rel)
            if d == "project" and "expires" not in fm:
                errs.append("%s 缺 expires" % rel)
            b = fm.get("budget_lines", "")
            if not b.isdigit():
                errs.append("%s 的 budget_lines 应为整数" % rel)
            elif len(t.rstrip("\n").split("\n")) > int(b):
                errs.append("%s 超预算 %s 行：拆主题，不要删除" % (rel, b))
    for f in glob.glob(os.path.join(P, "constraint", "*.md")):
        for a in sorted(set(re.findall(r"\|\s*(A\d{3})\s*\|", read_text(f)))):
            if a not in rows:
                errs.append("负向约束引用了不存在的 %s" % a)
            elif rows[a][5] == "被取代":
                errs.append("负向约束引用了已被取代的 %s" % a)
    scan = glob.glob(os.path.join(R, "**", "*.md"), recursive=True) + glob.glob(os.path.join(R, "**", "*.json"), recursive=True)
    for f in sorted(scan):
        m = SENSITIVE.search(read_text(f))
        if m:
            errs.append("%s 疑似敏感信息：%s" % (os.path.relpath(f, R), m.group(0)[:4]))
    if n > 120:
        print("提示：核心层 %d 行，超过软预算 120；周度复盘时归位到 norm/" % n)
    return errs


def sync():
    rows = status_rows()
    new = []
    cur = entries()
    for i, title, loc, d in cur:
        if i not in rows:
            rows[i] = [i, title, "陈述", loc, d, "现行", ""]
            new.append((i, title))
        else:
            rows[i][1] = title
            rows[i][3] = loc
    keep = {i for i, _, _, _ in cur}
    gone = [k for k in rows if k not in keep]
    for k in gone:
        del rows[k]
    head = ("# 条目状态与来源（check_kb.py --sync 维护；类型、状态、备注可手改）\n\n"
            "| 编号 | 标题 | 类型 | 位置 | 日期 | 状态 | 备注 |\n|---|---|---|---|---|---|---|\n")
    body = "".join("| " + " | ".join(rows[k]) + " |\n" for k in sorted(rows))
    try:
        open(os.path.join(P, "status.md"), "w", encoding="utf-8").write(head + body)
        if new:
            open(os.path.join(P, "CHANGELOG.md"), "a", encoding="utf-8").write(
                "".join("- %s 新增 %s%s（auto: --sync）\n" % (datetime.date.today().isoformat(), i, t) for i, t in new))
    except OSError as e:
        die("写入失败：%s" % e)
    print("状态表 %d 行；新增 %d%s" % (len(rows), len(new), ("；移除已归档/消失 %d" % len(gone)) if gone else ""))


if __name__ == "__main__":
    if "--sync" in FLAGSET:
        sync()
    e = check()
    print("\n".join(e) if e else "OK")
    sys.exit(1 if e else 0)
