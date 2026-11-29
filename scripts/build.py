#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把教育部《重編國語辭典修訂本》xlsx 轉成本地詞條庫。
用法：python3 build.py <版本號，如 2015_20260929>
輸出：entries/、tables/對照表.csv、data/idx.js、index.html、manifest.json
"""
import sys, os, csv, json, re, hashlib, datetime
import openpyxl

VER = sys.argv[1] if len(sys.argv) > 1 else "2015_20260929"
ROOT = os.path.expanduser("~/Doubao/dict-wiki")
SRC = os.path.join(ROOT, "sources", "raw", f"dict_revised_{VER}.xlsx")
if not os.path.exists(SRC):
    cand = [f for f in os.listdir(os.path.join(ROOT, "sources", "raw")) if f.endswith(".xlsx") and "欄位" not in f]
    SRC = os.path.join(ROOT, "sources", "raw", cand[0])
ENT = os.path.join(ROOT, "entries")

def clean(v):
    if v is None: return ""
    s = str(v)
    s = s.replace("_x000D_", "").replace("\r", "")
    return s.strip()

def safe(s, n=40):
    s = re.sub(r'[\\/:*?"<>|\s]+', "_", s)
    return s[:n] or "untitled"

rows = []
wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
ws = wb.active
it = ws.iter_rows(values_only=True)
hdr = [clean(h) for h in next(it)]
for r in it:
    if r[0] is None: continue
    d = dict(zip(hdr, r))
    name = clean(d.get("字詞名"))
    if not name: continue
    nchar = int(d.get("字數") or 1)
    eid = clean(d.get("字詞號")).zfill(5)
    rows.append({
        "w": name, "id": eid, "n": nchar,
        "b": clean(d.get("部首字")),
        "bs": clean(d.get("總筆畫數")),
        "obs": clean(d.get("部首外筆畫數")),
        "k": clean(d.get("多音排序")),
        "zy": clean(d.get("注音一式")),
        "zy2": clean(d.get("變體注音")),
        "py": clean(d.get("漢語拼音")),
        "py2": clean(d.get("變體漢語拼音")),
        "sim": clean(d.get("相似詞")),
        "ant": clean(d.get("相反詞")),
        "def": clean(d.get("釋義")),
        "see": clean(d.get("多音參見訊息")),
        "var": clean(d.get("異體字")),
        "alias": clean(d.get("辭條別名")),
    })

# 路徑：單字按部首，複詞按字數＋雜湊分桶
def rel_path(e):
    if e["n"] == 1:
        return f"字/{safe(e['b'],8) or '無部'}/{e['id']}_{safe(e['w'])}.md"
    h = hashlib.md5(e["w"].encode()).hexdigest()[:2]
    bucket = f"{e['n']}字" if e["n"] <= 4 else "5字以上"
    return f"詞/{bucket}/{h}/{e['id']}_{safe(e['w'])}.md"

for e in rows:
    e["p"] = rel_path(e)
by_name = {}
for e in rows:
    by_name.setdefault(e["w"], e["p"])

def link(name):
    p = by_name.get(name)
    if not p: return f"「{name}」"
    return f"[{name}](../{p})"

def split_list(s):
    return [x.strip() for x in re.split(r'[、，,;；]', s) if x.strip()]

def first_sense(d):
    d = re.sub(r'\[[^\]]{1,3}\]', '', d)          # 去掉 [名][動] 等詞性標
    lines = [l.strip() for l in d.split("\n") if l.strip()]
    line = lines[0] if lines else ""
    line = re.sub(r'^\d+[\.、]', '', line).strip()
    return line[:120]

built = 0
for e in rows:
    fp = os.path.join(ENT, e["p"])
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    facts = [f"- 注音：{e['zy']}" + (f"（變體：{e['zy2']}）" if e['zy2'] else "")]
    facts.append(f"- 漢語拼音：{e['py']}" + (f"（變體：{e['py2']}）" if e['py2'] else ""))
    if e["n"] == 1:
        facts.append(f"- 部首：{e['b']}・總筆畫 {e['bs']}・部首外 {e['obs']}")
    else:
        facts.append(f"- 字數：{e['n']}")
    if e["k"] and e["k"] != "0":
        facts.append(f"- 多音序：第 {e['k']} 音")
    if e["alias"]:
        facts.append(f"- 別名：{e['alias']}")
    rel = []
    if e["var"]: rel.append("- 異體字：" + "、".join(link(x) for x in split_list(e["var"])))
    if e["sim"]: rel.append("- 相似詞：" + "、".join(link(x) for x in split_list(e["sim"])))
    if e["ant"]: rel.append("- 相反詞：" + "、".join(link(x) for x in split_list(e["ant"])))
    if e["see"]: rel.append(f"- 多音參見：{e['see']}")
    if not rel: rel.append("- 暫無資料（本條未收異體、相似、相反或參見）")
    md = f"""# {e['w']}

> 字詞號 {e['id']}｜版本 {VER}｜原文照錄，未改寫

## 定義
{first_sense(e['def']) or '暫無資料'}

## 關鍵事實
""" + "\n".join(facts) + f"""

## 釋義（原文照錄）
{e['def'] or '暫無資料'}

## 與其他詞條的關係
""" + "\n".join(rel) + f"""

## 來源
- 《重編國語辭典修訂本》{VER}，字詞號 {e['id']}
- 教育部國語辭典公眾授權網（創用CC 姓名標示-禁止改作 3.0 臺灣）
"""
    with open(fp, "w", encoding="utf-8") as f:
        f.write(md)
    built += 1

# 對照表
os.makedirs(os.path.join(ROOT, "tables"), exist_ok=True)
with open(os.path.join(ROOT, "tables", "條目雜湊.tsv"), "w", encoding="utf-8") as f:
    for e in rows:
        f.write(e["id"] + "\t" + hashlib.sha1((e["def"] + "|" + e["zy"]).encode()).hexdigest() + "\n")
with open(os.path.join(ROOT, "tables", "對照表.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["字詞號", "字詞名", "字數", "部首", "總筆畫", "注音", "漢語拼音", "多音序", "路徑"])
    for e in rows:
        w.writerow([e["id"], e["w"], e["n"], e["b"], e["bs"], e["zy"], e["py"], e["k"], e["p"]])

# 前端索引
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
idx = [{"w": e["w"], "z": e["zy"], "y": e["py"], "b": e["b"], "s": e["bs"], "n": e["n"], "p": e["p"]} for e in rows]
with open(os.path.join(ROOT, "data", "idx.js"), "w", encoding="utf-8") as f:
    f.write("window.DICT_INDEX=")
    json.dump(idx, f, ensure_ascii=False, separators=(",", ":"))
    f.write(";")

singles = sum(1 for e in rows if e["n"] == 1)
manifest = {
    "version": VER,
    "built_at": datetime.datetime.now().isoformat(timespec="seconds"),
    "total": len(rows),
    "single_char": singles,
    "multi_word": len(rows) - singles,
    "source_zip_sha256": hashlib.sha256(open(os.path.join(ROOT, "sources", f"dict_revised_{VER}.zip"), "rb").read()).hexdigest(),
}
with open(os.path.join(ROOT, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)
print(json.dumps(manifest, ensure_ascii=False))
