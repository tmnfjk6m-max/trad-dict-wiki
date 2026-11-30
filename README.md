# 重編國語辭典・本地詞條庫（trad-dict-wiki）

以教育部《重編國語辭典修訂本》公眾授權資料為底，做成可查、可雙鏈、可版本化的繁體中文詞條庫。供個人自用，兼作文言文專案的輔助索引。

- 版本：**2015_20260929**（教育部授權網最新）
- 條目：**163,909**（單字 13,417／複詞 150,492）
- 授權：創用 CC 姓名標示-禁止改作 3.0 臺灣（見 `授權說明.md`）

## 這個 repo 放什麼

| 內容 | 位置 | 說明 |
|---|---|---|
| 查詢頁 | `index.html`、`data/idx.js` | 離線單頁查詢：字詞、注音（ㄅㄚ）、拼音、部首、字數 |
| 對照表 | `tables/對照表.csv` | 163,909 列：字詞號、字詞、字數、部首、筆畫、注音、拼音、路徑 |
| 雜湊 | `tables/條目雜湊.tsv` | 版本比對用（id → 釋義+注音 SHA1） |
| 建置與更新 | `scripts/build.py`、`scripts/update.py` | xlsx → 詞條庫；每月偵測新版並重建、出差異報告 |
| 全量詞條 | Release 附件 | 163,909 個 `.md`（四段結構）打包為 `dict_entries_*.tar.gz` |
| 使用說明 | `使用說明_教育部.pdf` | 教育部原版公眾授權使用說明，再散布時須完整保留 |

## 詞條結構

```
# 字詞
定義（首義）
關鍵事實（注音、漢語拼音、部首／筆畫、多音序）
釋義（原文照錄，一字未改）
與其他詞條的關係（異體、相似、相反、多音參見，雙鏈指向本地檔案）
來源（版本、字詞號）
```

單字按部首分區、複詞按字數＋雜湊分桶，避免單一資料夾塞十幾萬檔。

## 用法

```bash
bash scripts/serve.sh            # http://127.0.0.1:7893/index.html
python3 scripts/build.py 2015_20260929   # 由 sources/raw/*.xlsx 重建
python3 scripts/update.py        # 偵測新版，有就下載重建並產生差異報告
```

Release 附件解開後放到 `entries/`，即可用查詢頁讀全文。

## 授權與出處

資料來源：中華民國教育部（Ministry of Education, R.O.C.）。《重編國語辭典修訂本》（版本編號：2015_20260929）http://dict.revised.moe.edu.tw/

採「創用 CC－姓名標示－禁止改作 3.0 臺灣」授權：允許重製、散布、傳輸（含商業利用），**不得修改個別條目的詞目、部首、筆畫、字形、音讀及釋義，不得轉為簡化字**。本庫只做欄位拆解、排序、索引與排版，條目內容原樣保留。

再散布時請完整保留 `使用說明_教育部.pdf` 與 `授權說明.md`。

## 改進建議 / Feedback

此倉長期開放改進窗口，舉凡錯漏、功能、用法與文件之議，皆樂於收受。填表時於「這是哪一個專案」選本倉即可；選單最末有「其他」，可自由填寫。

- **[填寫改進意見表單](https://ecny0csqbqji.feishu.cn/share/base/shrcnwH7uzeamx0a1tLhLMfnfuc)**
- **[全部專案總覽](https://tmnfjk6m-max.github.io/project-feedback/)**

Suggestions are welcome through the Feishu feedback form: https://ecny0csqbqji.feishu.cn/share/base/shrcnwH7uzeamx0a1tLhLMfnfuc
