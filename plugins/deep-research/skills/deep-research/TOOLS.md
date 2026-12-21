# 本機研究工具

選用 Python 3.10+ 工具時, 下列 scripts 路徑相對於本技能. RUN 是工作區內的研究目錄. 腳本協助保存與排版, 題目、證據判讀與敘事由研究者決定.

## 大綱與追問

搜尋前寫 RUN/brief.json, 用 `python3 -B scripts/outline.py RUN init` 保存原始大綱. 後續由主編依線索呼叫 `python3 -B scripts/outline.py RUN revise CHANGE.json`, 用 show 檢視. 腳本管理版本, AI 判讀證據、主動決定追問及執行搜尋. 平行研究者回傳發現, 主編依序寫入. 例如以下將 Q1 拆為兩題.

```json
{"from":["Q1"],"set":{"Q2":"同產品合約價變多少?","Q3":"產品組合如何改變均價?"},"pause":["Q1"],"why":"公司只揭露混合均價, 無法單獨解釋議價力.","source":"法說會逐字稿, 定價問答"}
```

set 用原 ID 改寫或新 ID 增補. 合併可從多個 from 新增一題, pause 原題. resume 恢復. 每次附 why 和 source (原文網址、定位、筆記 ID 或使用者更正). 原 brief 保留, outline.jsonl 依序追加, 時間是寫入時間. 擱置保留證據, 不要求補齊該題. 未解的使用者原問要交代限制. 不事後編造歷程.

## 續研與查證

以 `python3 -B scripts/ledger.py find 關鍵字 RUN1 RUN2` 在指定研究快照中找線索. 核對版本、日期、原文及適用條件再引用.

- RUN/brief.json 記錄 objective、questions (編號對應問題), 可附 date、audience、scope.
- RUN/notes/作者.json 為筆記陣列. 每筆含 id、qid、question、why、finding、limit、queries (實際搜尋字串陣列)、sources (title 含定位、url、選填 family 標原始出處). 只在確有觸發關係時用 parent 接續追問, related 連結其他筆記 ID 陣列, kind 標記 fact、observation、hypothesis、estimate、relationship、conflict 或 question. 未用線索可標 unused. 於 RUN/events.jsonl 當下記錄 at、qid、action (search/open/test)、target、result.
- `python3 -B scripts/ledger.py RUN collect` 建立 current.json 和版本快照. 從 open、missing、leads 找下一個能改變結論的問題.
- RUN/review.json 以筆記 ID 為鍵, 值含 version、reviewer、reason、status (accept、qualify、exclude 或 recheck). 自查時用作者檔名去除副檔名作 reviewer 並設 self_check 為 true, 說明查核界線. 證據有限時在 finding 與 limit 寫清楚. `python3 -B scripts/ledger.py RUN release` 驗證版本及覆蓋範圍, 無法驗證事實或身分.

## 產出

`python3 -B scripts/publish.py RUN RUN/paper.json OUT/檔名` 預設只生成機構式 PDF. 可指定 --html-only 或 --pptx-only, 或用 --formats pdf pptx 等組合. PDF 使用 Codex runtime 的 Node、Playwright 與本機 Chrome (DR_CHROME 可指定執行檔). 不會另存網頁.

pages 表示內容單元, 一頁可含多節, 一節也可跨頁. 省略 rows 可寫純文字段落. 依資料與篇幅自動調整圖文, 每節也可用 layout 選 paired、columns 或 full. 可用 --print-css 指定自己撰寫的樣式, 覆寫 @page、欄寬、分頁或色彩. 這些是選用工具, 也可自行設計、繪製其他圖形並以其他工具輸出 PDF. 用 pdfinfo、pdftotext 和 pdftoppm 核對頁面、數值、字形與圖表, 長表和密集圖尤其要看換頁.

 簡報使用 Codex 桌面執行環境及 Presentations 工具, 可用 DR_RUNTIME 指向 dependencies、DR_SLIDES 指向工具目錄. 選新檔名, 核對數據、投影片版面及窄螢幕引用跳轉.

paper.json 最小結構示意如下, 將欄位換成本次已查證內容.

```json
{
  "snapshot":"current.json 的 digest",
  "title":"研究題目","subtitle":"核心問題","edition":"主題","date":"研究日期",
  "summary":"結論[1]","method":"方法、查核範圍與限制",
  "sources":[["簡稱","出處與定位","https://example.org/"]],
  "pages":[{"title":"發現","sub":"條件","body":"解釋與依據[1]","evidence":["筆記 ID"],
    "exhibit":"圖名及單位","intent":"summary","rows":[["欄名","欄名"],["對象","觀察"]],
    "focus":"重點","take":"意義"}],
  "followups":[{"question":"下一個問題","why":"如何影響判斷"}]
}
```

pages 依讀者需求排序. 可另給同結構的 slides 陣列獨立選材, 省略時沿用 pages. 引用從 [1] 起, body 附原文編號. 本機資料以 #local-代號 配合頂層 exhibits 內同代號的可分享節錄. 地圖顯示章節引用的筆記, 排除私密內容. 線性互動試算可加 model, 含 label、unit、min、max、step、initial 與 outputs (每列為名稱、斜率、截距、單位).

## 機構報告的閱讀順序

先寫讀者能核對的判斷和最大限制. PDF 與 HTML 可在 paper.json 加 highlights, 例如 `[{"page":1,"label":"第三季實績","value":"92%","note":"產能利用率"}]`, 連到支持章節. 各頁可給 basis 寫圖表範圍與單位, alt 寫圖形和主要趨勢, caption 說明取捨與基準, figure_sources 填圖表專用引用編號陣列. 有實際差異再拆前版、基準和替代情境. 簡報可重新編排並在圖名或副標交代口徑.

檢閱大綱內容可分享後, 在 paper.json 設 show_outline 為 true, 讓知識地圖顯示起始問題、調整原因與依據. 預設只公開正文引用的筆記分組. 不將私人日誌自動嵌入成品.

## 自主選圖

研究者自行判斷每一節要回答的問題, 填 intent 即可. rows 首列是欄名. 兩種輸出共用選圖結果, 可依讀者另排 slides.

| intent | 資料與圖形 |
|---|---|
| composition | 互斥且完整的類別與非負值, 附同單位 total. 2 至 6 類合計相符才畫圓餅, 否則直條或表格 |
| trend | 時間與數值兩欄, 核對等距且順序正確後給 regular 為 true. 缺期或缺值改表格, 不跨缺口連線 |
| comparison | 類別、數值兩欄, 直條從零起算 |
| matrix | 同尺度二維數值, 首欄列名. 熱圖標值, null 留缺. 混合單位改 summary |
| process | 兩欄步驟與說明, 或三欄來源、條件、去向. 以節點與箭頭呈現, 同源可分支 |
| summary | 多欄摘要表. 適合結論、證據、限制或不同單位 |

可直接指定 type 為 pie、line、bar、heatmap、flow、table. 資料不合用時保留原值改選合適圖表. 更多分支或長序列可拆頁或改用其他繪圖工具.
