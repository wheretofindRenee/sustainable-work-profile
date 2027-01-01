#!/usr/bin/env python3
"""work-profile 知识库校验（只用标准库）。用法：python3 skills/work-profile/scripts/check_kb.py [--sync] [--root DIR]
检查：skill 文件齐全；编号全局唯一且有状态行；状态合法；被取代写取代者；分层文件头合法且不超预算；核心层硬上限 150；
负向约束只引用存在且未被取代的编号；全仓 .md/.json 敏感信息扫描。--sync：给新编号补状态行并写 profile/CHANGELOG.md。
另有：--fingerprint（算 skill 正文聚合 sha256 并写入实例 STATE.md 的 skill_fingerprint 字段）、--check-update（一天最多查一次、只提示上游有新版，不替换文件，查不到静默退出 0）；两者用 --instance DIR 指定实例仓库，缺省取本 skill 同级的 renee-personalfit-profile。"""
import datetime, glob, hashlib, json, os, re, sys

# ---- 版本指纹（离线，只算哈希与提示，不替换任何文件）----
SD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # 本 skill 目录
def _isroot(d): return os.path.isdir(os.path.join(d, "profile")) and os.path.isdir(os.path.join(d, "skills"))
def _find_instance(start):
    d = os.path.abspath(start)
    while True:
        if _isroot(d): return d
        if d == os.path.dirname(d): return None
        d = os.path.dirname(d)
def _find_under(start):
    h = []
    if not os.path.isdir(start): return None
    for n in sorted(os.listdir(start)):
        p = os.path.join(start, n)
        if os.path.isdir(p) and _isroot(p): h.append(p)
    return h[0] if len(h) == 1 else None
INSTANCE = os.path.abspath(sys.argv[sys.argv.index("--instance") + 1]) if "--instance" in sys.argv \
           else (_find_instance(SD) or _find_instance(os.getcwd()) or _find_under(os.path.dirname(SD)))
def skill_files(d=SD):
    fs = [os.path.join(d, "SKILL.md")]
    for sub, pat in (("references", "*.md"), ("scripts", "*.py")):
        fs += sorted(glob.glob(os.path.join(d, sub, pat)))
    return [f for f in fs if os.path.exists(f)]
def fingerprint(d=SD):
    h = hashlib.sha256()
    for f in skill_files(d):
        h.update(os.path.relpath(f, d).replace(os.sep, "/").encode()); h.update(b"\0")
        h.update(open(f, "rb").read()); h.update(b"\0")
    return h.hexdigest()
def write_state_fp(fp):
    p = os.path.join(INSTANCE, "STATE.md")
    t = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
    line = "skill_fingerprint: " + fp
    if re.search(r"^skill_fingerprint:.*$", t, re.M):
        t = re.sub(r"^skill_fingerprint:.*$", line, t, count=1, flags=re.M)
    else:
        t = t.rstrip("\n") + "\n\n## 版本\n" + line + "\n"
    open(p, "w", encoding="utf-8").write(t)
    return p
CACHE = os.path.join(INSTANCE or SD, ".profile-update-cache.json")
def upstream_fp():
    for p in (os.path.join(INSTANCE, ".profile-upstream.json"), os.path.join(SD, "UPSTREAM.json")):
        if os.path.exists(p):
            try: return json.load(open(p, encoding="utf-8")).get("fingerprint")
            except Exception: return None
    return None
def check_update():
    today = datetime.date.today().isoformat()
    c = None
    if os.path.exists(CACHE):
        try: c = json.load(open(CACHE, encoding="utf-8"))
        except Exception: c = None
    if not c or c.get("checked_at") != today:
        up = upstream_fp()
        if not up: return 0                          # 查不到就静默退出
        c = {"checked_at": today, "upstream": up}
        open(CACHE, "w", encoding="utf-8").write(json.dumps(c, ensure_ascii=False, indent=1))
    if c.get("upstream") and c["upstream"] != fingerprint():
        print("上游有新版：本地 %s / 上游 %s；只提示，等本人确认后再更新，本脚本不替换任何文件。"
              % (fingerprint()[:12], c["upstream"][:12]))
    return 0
if "--version" in sys.argv:
    print("skill_fingerprint: " + fingerprint()); print("skill_dir: " + SD); sys.exit(0)
if "--fingerprint" in sys.argv:
    fp = fingerprint(); print("skill_fingerprint: " + fp)
    if not INSTANCE:
        print("未找到实例仓库：请加 --instance <实例目录>（该目录下应有 profile/ 与 skills/）"); sys.exit(1)
    print("已写入 " + write_state_fp(fp)); sys.exit(0)
if "--check-update" in sys.argv:
    sys.exit(check_update())

def find_root(start):
    d = os.path.abspath(start)
    while True:
        if _isroot(d): return d
        if d == os.path.dirname(d): break
        d = os.path.dirname(d)
    subs = []
    for n in sorted(os.listdir(start)):
        p = os.path.join(start, n)
        if os.path.isdir(p) and _isroot(p): subs.append(p)
    return subs[0] if len(subs) == 1 else None
R = os.path.abspath(sys.argv[sys.argv.index("--root") + 1]) if "--root" in sys.argv else find_root(os.getcwd())
if not R:
    print("找不到知识库根目录：当前目录（%s）及其上级、下级都没有同时含 profile/ 与 skills/ 的目录。" % os.getcwd())
    print("请在实例仓库内运行，或加 --root <实例仓库路径>（该目录下应有 profile/ 与 skills/）。")
    sys.exit(1)
P = os.path.join(R, "profile")
ITEM = re.compile(r"^\s*(?:- |\d+\. )\[A(\d{3})\]\s*(.*)$"); STATES = ("现行", "被取代", "待确认")
SENSITIVE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)|[\w.+-]+@[\w-]+\.[A-Za-z]{2,}|(?<!\d)\d{17}[\dXx](?!\d)|(?i:password|secret|api[_-]?key|token)\s*[:=]\s*\S{6,}")
SKILL_FILES = ["SKILL.md", "references/schema.md", "references/intake.md", "references/maintenance.md", "references/git-ops.md", "scripts/check_kb.py", "scripts/verify_line.py"]
def entry_files():
    fs = [os.path.join(P, "core.md")] + sorted(glob.glob(os.path.join(P, "norm", "*.md"))) + sorted(f for f in glob.glob(os.path.join(P, "project", "*.md")) if not f.endswith("README.md")) + sorted(f for f in glob.glob(os.path.join(P, "archive", "*.md")) if not f.endswith("README.md"))
    return [f for f in fs if os.path.exists(f)]
def where(f, sec): rel = os.path.relpath(f, P)[:-3]; return ("核心" if rel == "core" else rel) + "§" + sec
def entries():
    out = []
    for f in entry_files():
        sec = ""; code = False
        for l in open(f, encoding="utf-8"):
            if l.strip().startswith("```"): code = not code
            if code: continue
            if l.startswith("## "): sec = l[3:].strip()
            m = ITEM.match(l)
            if m:
                d = re.search(r"\d{4}-\d{2}-\d{2}", m.group(2)); title = re.sub(r"[*`]", "", m.group(2))[:20].replace("|", "/")
                out.append(("A" + m.group(1), title, where(f, sec), d.group(0) if d else ""))
    return out
def status_rows():
    rows = {}; sp = os.path.join(P, "status.md")
    if os.path.exists(sp):
        for l in open(sp, encoding="utf-8"):
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            if len(c) == 7 and re.match(r"A\d{3}$", c[0]): rows[c[0]] = c
    return rows
def front_matter(t):
    if not t.startswith("---\n") or "\n---" not in t[4:]: return None
    fm = {}
    for l in t[4:].split("\n---", 1)[0].split("\n"):
        m = re.match(r"^([a-z_]+):\s*(.*)$", l)
        if not m: return None
        fm[m.group(1)] = m.group(2).strip()
    return fm
def check():
    errs = []
    for f in SKILL_FILES:
        if not os.path.exists(os.path.join(R, "skills", "work-profile", f)): errs.append(f"缺少 skills/work-profile/{f}")
    for f in ("STATE.md", "profile/core.md", "profile/status.md", "profile/inbox.md", "profile/CHANGELOG.md"):
        if not os.path.exists(os.path.join(R, f)): errs.append(f"缺少 {f}")
    if errs: return errs
    st = os.path.join(R, "STATE.md")
    if os.path.exists(st) and not re.search(r"^owner 确认\s*[:：]\s*\d{4}-\d{2}-\d{2}", open(st, encoding="utf-8").read(), re.M):
        print("提示：STATE.md 未写「owner 确认：<YYYY-MM-DD>」，agent 会判为「待确认」（冒号全/半角等价）。")
    ents = entries(); ids = [e[0] for e in ents]; rows = status_rows()
    errs += [f"编号重复：{i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    errs += [f"{i} 没有状态行（运行 --sync）" for i in ids if i not in rows]
    errs += [f"状态表有多余编号 {i}（条目已不在任何文件里）" for i in rows if i not in ids]
    for i, c in rows.items():
        if c[5] not in STATES: errs.append(f"{i} 状态不合法：{c[5]}")
        if c[5] == "被取代" and not re.search(r"A\d{3}", c[6]): errs.append(f"{i} 被取代但没写取代者")
        if c[5] == "待确认" and len(c[6]) < 2: errs.append(f"{i} 待确认但没写原因")
    n = len(open(os.path.join(P, "core.md"), encoding="utf-8").read().rstrip("\n").split("\n"))
    if n > 150: errs.append(f"核心层 {n} 行超过硬上限 150；归位或降级到 norm/，不要删除")
    for d in ("norm", "constraint", "project", "assets"):
        for f in sorted(glob.glob(os.path.join(P, d, "*.md"))):
            t = open(f, encoding="utf-8").read(); fm = front_matter(t); rel = os.path.relpath(f, R)
            if fm is None: errs.append(f"{rel} 缺少文件头"); continue
            for k in ("layer", "topic", "load_when", "share", "budget_lines"):
                if k not in fm: errs.append(f"{rel} 文件头缺 {k}")
            if fm.get("layer") != d: errs.append(f"{rel} 的 layer 应为 {d}")
            if fm.get("share") not in ("slice-ok", "controller-only"): errs.append(f"{rel} 的 share 取值不合法")
            if not re.match(r"^(?:\[.+\]|[\w.]+)$", fm.get("load_when", "")): errs.append(f"{rel} 的 load_when 应为「[标签, 标签]」或单个纯字符串")
            if d == "project" and "expires" not in fm: errs.append(f"{rel} 缺 expires")
            b = fm.get("budget_lines", "")
            if not b.isdigit(): errs.append(f"{rel} 的 budget_lines 应为整数")
            elif len(t.rstrip("\n").split("\n")) > int(b): errs.append(f"{rel} 超预算 {b} 行：拆主题，不要删除")
    for f in glob.glob(os.path.join(P, "constraint", "*.md")):
        for a in sorted(set(re.findall(r"\|\s*(A\d{3})\s*\|", open(f, encoding="utf-8").read()))):
            if a not in rows: errs.append(f"负向约束引用了不存在的 {a}")
            elif rows[a][5] == "被取代": errs.append(f"负向约束引用了已被取代的 {a}")
    for f in sorted(glob.glob(os.path.join(R, "**", "*.md"), recursive=True) + glob.glob(os.path.join(R, "**", "*.json"), recursive=True)):
        m = SENSITIVE.search(open(f, encoding="utf-8", errors="ignore").read())
        if m: errs.append(f"{os.path.relpath(f, R)} 疑似敏感信息：{m.group(0)[:4]}")
    if n > 120: print(f"提示：核心层 {n} 行，超过软预算 120；周度复盘时归位到 norm/")

    return errs
def sync():
    rows = status_rows(); new = []; cur = entries()
    for i, title, loc, d in cur:
        if i not in rows: rows[i] = [i, title, "陈述", loc, d, "现行", ""]; new.append((i, title))
        else: rows[i][1] = title; rows[i][3] = loc
    keep = {i for i, _, _, _ in cur}; gone = [k for k in rows if k not in keep]
    for k in gone: del rows[k]
    head = "# 条目状态与来源（check_kb.py --sync 维护；类型、状态、备注可手改）\n\n| 编号 | 标题 | 类型 | 位置 | 日期 | 状态 | 备注 |\n|---|---|---|---|---|---|---|\n"
    open(os.path.join(P, "status.md"), "w", encoding="utf-8").write(head + "".join("| " + " | ".join(rows[k]) + " |\n" for k in sorted(rows)))
    if new: open(os.path.join(P, "CHANGELOG.md"), "a", encoding="utf-8").write("".join(f"- {datetime.date.today()} 新增 {i}{t}（auto: --sync）\n" for i, t in new))
    print(f"状态表 {len(rows)} 行；新增 {len(new)}" + (f"；移除已归档/消失 {len(gone)}" if gone else ""))
if __name__ == "__main__":
    if "--sync" in sys.argv: sync()
    e = check(); print("\n".join(e) if e else "OK"); sys.exit(1 if e else 0)

