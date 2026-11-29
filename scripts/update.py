#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""每月檢查教育部辭典新版，有新版就下載、重建、出差異報告。
用法：python3 update.py [--force]
"""
import os, re, sys, json, hashlib, subprocess, datetime, urllib.request, zipfile, shutil

ROOT = os.path.expanduser("~/Doubao/dict-wiki")
PAGE = "https://language.moe.gov.tw/001/Upload/Files/site_content/M0001/respub/dict_reviseddict_download.html"
BASE = "https://language.moe.gov.tw/001/Upload/Files/site_content/M0001/respub/download/"
LOG = os.path.join(ROOT, "更新日志.md")

def log(msg, kind="update"):
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"- [{stamp}] {kind} | {msg}\n")
    print(msg)

def latest_version():
    html = subprocess.run(["curl", "-sL", "--max-time", "30", PAGE], capture_output=True, text=True).stdout
    vers = sorted(set(re.findall(r"dict_revised_(2015_\d{8})\.zip", html)))
    return vers[-1] if vers else None

def current_version():
    p = os.path.join(ROOT, "manifest.json")
    if os.path.exists(p):
        return json.load(open(p, encoding="utf-8")).get("version")
    return None

def download(ver):
    zipname = f"dict_revised_{ver}.zip"
    dst = os.path.join(ROOT, "sources", zipname)
    if not os.path.exists(dst):
        subprocess.run(["curl", "-sL", "--max-time", "300", "-o", dst, BASE + zipname], check=True)
    sha = hashlib.sha256(open(dst, "rb").read()).hexdigest()
    raw = os.path.join(ROOT, "sources", "raw")
    os.makedirs(raw, exist_ok=True)
    with zipfile.ZipFile(dst) as z:
        for info in z.infolist():
            alt = info.filename
            if not alt.lower().endswith(".xlsx"): continue
            if "欄位" in alt:
                alt = f"dict_revised_{ver}_欄位說明.xlsx"
            else:
                alt = f"dict_revised_{ver}.xlsx"
            with z.open(info) as src, open(os.path.join(raw, alt), "wb") as out:
                shutil.copyfileobj(src, out)
    return sha

def diff(old, new):
    def load(p):
        if not os.path.exists(p): return {}
        d = {}
        for line in open(p, encoding="utf-8"):
            k, _, v = line.rstrip("\n").partition("\t")
            if k: d[k] = v
        return d
    a, b = load(old), load(new)
    added = sorted(set(b) - set(a))
    removed = sorted(set(a) - set(b))
    changed = sorted(k for k in set(a) & set(b) if a[k] != b[k])
    return added, removed, changed

if __name__ == "__main__":
    force = "--force" in sys.argv
    ver = latest_version()
    cur = current_version()
    if not ver:
        log("無法從授權網讀到版本號，檢查網路或頁面改版", "error"); sys.exit(1)
    if ver == cur and not force:
        log(f"無新版（現行 {cur}，授權網最新 {ver}）", "lint"); sys.exit(0)
    log(f"發現新版 {ver}（現行 {cur}）→ 下載重建")
    sha = download(ver)
    log(f"下載完成 sha256={sha[:16]}…")
    old_hash = os.path.join(ROOT, "tables", "條目雜湊.tsv")
    if os.path.exists(old_hash):
        os.makedirs(os.path.join(ROOT, "tables", "history"), exist_ok=True)
        shutil.copy(old_hash, os.path.join(ROOT, "tables", "history", f"條目雜湊_{cur}.tsv"))
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "build.py"), ver], capture_output=True, text=True)
    if r.returncode != 0:
        log("建置失敗：" + (r.stderr or "")[-300:], "error"); sys.exit(1)
    added, removed, changed = diff(os.path.join(ROOT, "tables", "history", f"條目雜湊_{cur}.tsv") if cur else "", old_hash)
    rep = os.path.join(ROOT, "tables", f"更新報告_{ver}.md")
    with open(rep, "w", encoding="utf-8") as f:
        f.write(f"# 辭典版本差異 {cur} → {ver}\n\n")
        f.write(f"- 新增 {len(added)} 條\n- 刪除 {len(removed)} 條\n- 修改 {len(changed)} 條\n\n")
        for title, ids in (("新增", added), ("刪除", removed), ("修改", changed)):
            if ids:
                f.write(f"## {title}（前 30 筆字詞號）\n" + "、".join(ids[:30]) + "\n\n")
    log(f"重建完成：新增 {len(added)}／刪除 {len(removed)}／修改 {len(changed)}，報告 {os.path.basename(rep)}")
    if "--no-publish" not in sys.argv:
        pub = subprocess.run(["bash", os.path.join(ROOT, "scripts", "publish.sh"), ver], capture_output=True, text=True)
        tail = (pub.stdout or pub.stderr or "").strip().splitlines()
        for line in tail[-2:]:
            print("PUBLISH:", line)
        log("已推送 GitHub 並發 Release" if pub.returncode == 0 else f"GitHub 推送失敗：{tail[-1] if tail else ''}",
            "update" if pub.returncode == 0 else "error")
