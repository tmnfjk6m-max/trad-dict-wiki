#!/bin/bash
# 把當前版本推上 GitHub：提交、push、打包全量詞條、發 Release（可重跑，附件用 --clobber 覆蓋）
set -e
V="${1:?用法: publish.sh 2015_YYYYMMDD}"
cd "$(dirname "$0")/../.." || exit 1
REPO="tmnfjk6m-max/trad-dict-wiki"
TAG="v${V/_/.}"
TAR="/tmp/dict_entries_${V}.tar.gz"

[ -d entries ] && tar -czf "$TAR" entries

git add -A
git commit -m "更新至 $V" --allow-empty -q
git push -q origin main

gh release view "$TAG" -R "$REPO" >/dev/null 2>&1 || \
  gh release create "$TAG" -R "$REPO" --title "v${V/_/.} 全量詞條" \
    --notes "教育部《重編國語辭典修訂本》${V} 版本。授權：創用 CC 姓名標示-禁止改作 3.0 臺灣；姓名標示：中華民國教育部（Ministry of Education, R.O.C.）。《重編國語辭典修訂本》（版本編號：${V}）http://dict.revised.moe.edu.tw/"

[ -f "$TAR" ] && gh release upload "$TAG" -R "$REPO" "$TAR" --clobber
[ -f "sources/dict_revised_${V}.zip" ] && gh release upload "$TAG" -R "$REPO" "sources/dict_revised_${V}.zip" --clobber

echo "REPO=https://github.com/$REPO"
echo "RELEASE=https://github.com/$REPO/releases/tag/$TAG"
