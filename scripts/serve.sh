#!/bin/bash
# 在本機起一個唯讀服務，讓查詢頁能讀取詞條檔（file:// 會被瀏覽器阻擋）
cd "$(dirname "$0")/.." || exit 1
PORT="${1:-7893}"
echo "詞條庫瀏覽： http://127.0.0.1:$PORT/index.html"
python3 -m http.server "$PORT" --bind 127.0.0.1
