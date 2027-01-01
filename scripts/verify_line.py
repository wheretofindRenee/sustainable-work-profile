#!/usr/bin/env python3
"""事后核对「档案对齐」行（work-profile §4）。用法：python3 verify_line.py <回复文件> --writes yes|no [--root DIR] [--changed 文件 ...]
检查：前 6 行内有「档案对齐：命中 ...；冲突：...；写文件：是/否」；命中编号在知识库里存在且未被取代；写文件声明与参数一致；
声明「否」却给了 --changed 文件 → 失败。只能事后判定，不能在运行中阻止 agent。"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
LINE = re.compile(r"档案对齐：命中\s*(?P<hit>[^；\n]+)；冲突：\s*(?P<conf>[^；\n]+)；写文件：\s*(?P<w>是|否)")
ap = argparse.ArgumentParser(); ap.add_argument("reply"); ap.add_argument("--writes", choices=("yes", "no"), required=True)
ap.add_argument("--root"); ap.add_argument("--changed", nargs="*", default=[]); a = ap.parse_args()
head = "\n".join(open(a.reply, encoding="utf-8").read().split("\n")[:6]); m = LINE.search(head); errs = []
if not m: print("前 6 行内没有「档案对齐：命中 ...；冲突：...；写文件：是/否」"); sys.exit(1)
if m.group("w") != ("是" if a.writes == "yes" else "否"): errs.append(f"声明写文件：{m.group('w')}，实际参数是 {a.writes}")
if m.group("w") == "否" and a.changed: errs.append("声明不写文件，但有改动：" + "，".join(a.changed))
hits = re.findall(r"A\d{3}", m.group("hit"))
if not hits and not re.match(r"无（.{2,}）", m.group("hit").strip()): errs.append("命中为空：写编号，或写「无（原因）」")
if m.group("conf").startswith("有") and not re.search(r"A\d{3}", m.group("conf")): errs.append("写了冲突但没带编号")
if a.root or hits:
    sys.argv = ["check_kb.py"] + (["--root", a.root] if a.root else [])
    try:
        import check_kb as k
        rows = k.status_rows()
        for h in hits:
            if h not in rows: errs.append(f"{h} 不在知识库里")
            elif rows[h][5] == "被取代": errs.append(f"{h} 已被取代，不能再引用")
    except SystemExit: errs.append("找不到知识库根目录")
print("\n".join(errs) if errs else "verify passed"); sys.exit(1 if errs else 0)
