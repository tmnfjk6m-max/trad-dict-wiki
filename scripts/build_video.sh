#!/bin/bash
# 用系統台灣女聲（Meijia）產口播，與分鏡逐一對時後合成
set -e
cd "$(dirname "$0")/.."
rm -rf 成品/audio 成品/video && mkdir -p 成品/audio 成品/video
python3 - <<'EOF'
import subprocess, os, json
lines = [
"我把教育部十六萬七千條的國語辭典，搬進自己的電腦，做成一座能查、能連、還會自己更新的文字庫。",
"本來想一詞一頁丟進飛書，算下來十幾萬頁，根本不可能。於是改成四層：索引、字頭聚合、高頻詞條、全量對照表。",
"真正的母本留在本機。抓官方 Excel，拆欄位、補注音拼音，再把相近、相反、異體全部串成雙鏈。十六萬三千九百零九條，七百四十三 MB。",
"過程踩了四個坑：解壓亂碼、憑證驗證、版本號比對、定義抓到空行。每個都修掉，才敢跑全量。",
"然後掛上每月一號的定時任務：比對新版、自動重建、算出新增刪改，順手推上 GitHub 發 Release。",
"現在查一個字，注音、部首、書證、異體、相似詞，一次到位。",
"完整過程和資料都在公開倉庫，留言告訴我，你想先查哪個字。",
]
root = os.path.expanduser("~/Doubao/dict-wiki")
durs = []
for i, t in enumerate(lines, 1):
    n = f"{i:02d}"
    aiff = f"/tmp/dw_{n}.aiff"
    subprocess.run(["say", "-v", "Meijia", "-r", "185", "-o", aiff, t], check=True)
    wav = f"{root}/成品/audio/{n}.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", aiff, "-af", "highpass=120,lowpass=12000,volume=1.6", "-ar", "44100", "-ac", "1", wav], check=True)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav], capture_output=True, text=True).stdout)
    durs.append(round(d + 0.6, 2))
    print(n, round(d, 2), "->", durs[-1])
json.dump(durs, open(f"{root}/成品/durations.json", "w"))
EOF
python3 - <<'EOF'
import json, subprocess, os
root = os.path.expanduser("~/Doubao/dict-wiki")
durs = json.load(open(f"{root}/成品/durations.json"))
for i, d in enumerate(durs, 1):
    n = f"{i:02d}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", f"{root}/成品/frames/{n}.png",
                    "-i", f"{root}/成品/audio/{n}.wav",
                    "-vf", "scale=1080:1920,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                    "-r", "30", "-c:a", "aac", "-b:a", "128k", "-t", str(d), f"{root}/成品/video/{n}.mp4"], check=True)
print("segments ok")
EOF
python3 -c "
import os
root=os.path.expanduser('~/Doubao/dict-wiki')
open(root+'/成品/list.txt','w').write(''.join(f\"file '{root}/成品/video/{i:02d}.mp4'\n\" for i in range(1,8)))
"
ffmpeg -y -loglevel error -f concat -safe 0 -i 成品/list.txt -c copy 成品/口播_字典專案_v1.mp4
ffprobe -v error -show_entries format=duration,size -of default=nw=1 成品/口播_字典專案_v1.mp4
