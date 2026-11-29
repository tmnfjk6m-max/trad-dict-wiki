#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成口播影片分鏡圖（1080×1920）與官網投稿封面（1080×1440）"""
import os, textwrap
from PIL import Image, ImageDraw, ImageFont

F = "/System/Library/Fonts/STHeiti Medium.ttc"
FL = "/System/Library/Fonts/STHeiti Light.ttc"
OUT = os.path.expanduser("~/Doubao/dict-wiki/成品/frames")
os.makedirs(OUT, exist_ok=True)

BG = (18, 16, 14)
INK = (240, 236, 228)
ACC = (214, 158, 74)
MUT = (150, 143, 132)

def font(sz, light=False):
    return ImageFont.truetype(FL if light else F, sz)

def wrap(draw, text, f, width):
    lines, cur = [], ""
    for ch in text:
        if draw.textlength(cur + ch, font=f) > width:
            lines.append(cur); cur = ch
        else:
            cur += ch
    if cur: lines.append(cur)
    return lines

def frame(idx, big, sub):
    W, H = 1080, 1920
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 18, H], fill=ACC)
    d.text((90, 150), f"{idx:02d}", font=font(64, True), fill=ACC)
    y = 640
    for line in wrap(d, big, font(92), 880):
        d.text((90, y), line, font=font(92), fill=INK); y += 118
    y += 40
    for line in wrap(d, sub, font(52, True), 860):
        d.text((90, y), line, font=font(52, True), fill=MUT); y += 78
    d.text((90, H - 140), "重編國語辭典｜本地詞條庫", font=font(38, True), fill=MUT)
    img.save(os.path.join(OUT, f"{idx:02d}.png"))

frames = [
    ("一部辭典，搬回本機", "教育部 16.7 萬字詞 → 163,909 條本地詞條"),
    ("一詞一頁？不可能", "改成四層：索引／字頭聚合／高頻詞條／全量對照表"),
    ("真源留在本機", "163,909 條｜743MB｜相近、相反、異體串成雙鏈"),
    ("四個坑，逐個修", "解壓亂碼、憑證驗證、版本號比對、定義抓到空行"),
    ("每月自動更新", "比對新版→重建→差異報告→推 GitHub 發 Release"),
    ("查一個字", "注音、部首、書證、異體、相似詞，一次到位"),
    ("公開可下載", "github.com/tmnfjk6m-max/trad-dict-wiki"),
]
for i, (b, s) in enumerate(frames, 1):
    frame(i, b, s)

# 官網投稿封面 1080×1440
W, H = 1080, 1440
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
d.rectangle([0, 0, 24, H], fill=ACC)
d.text((80, 120), "豆包工作 · 徵稿活動", font=font(40, True), fill=ACC)
y = 300
for line in wrap(d, "把教育部辭典", font(112), 900):
    d.text((80, y), line, font=font(112), fill=INK); y += 142
for line in wrap(d, "搬回本機", font(112), 900):
    d.text((80, y), line, font=font(112), fill=INK); y += 142
y += 30
d.text((80, y), "163,909 條｜743MB｜每月自動更新", font=font(46, True), fill=MUT)
d.text((80, 1080), "重編國語辭典修訂本 2015_20260929", font=font(40, True), fill=MUT)
d.text((80, 1150), "CC BY-ND 3.0 臺灣・原文照錄", font=font(40, True), fill=MUT)
d.text((80, 1260), "2026-11-30", font=font(38, True), fill=ACC)
img.save(os.path.expanduser("~/Doubao/dict-wiki/成品/封面_1080x1440.png"))
print("frames:", len(frames), "cover ok")
