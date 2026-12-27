# DeepResearch 2.4.0

[English](README.md)

<img src="assets/icon.png" alt="DeepResearch" width="96">

DeepResearch 從一個問題出發，寫出附來源的研究報告。Codex 先擬大綱，沿著可能改變答案的證據追查，並記錄為什麼要調整問題。撰寫報告時可依讀者需要重新安排順序。

[試用三個提示詞](../../examples/deep-research/runs.zh-TW.md) · [執行流程](../../docs/workflows.zh-TW.md#deepresearch) · [外掛目錄](../../README.zh-TW.md)

[![DeepResearch 的三個入門提示詞](../../examples/deep-research/prompts.zh-TW.png)](../../examples/deep-research/runs.zh-TW.md)

## 安裝與移除

先[加入市集](../../README.zh-TW.md)，只需一次。在 Codex 桌面程式的 Codex Extensions 選擇 DeepResearch，或執行 `codex plugin add deep-research@codex-extensions`。開啟新對話並選取 DeepResearch。外掛已包含所需技能。要移除時執行 `codex plugin remove deep-research@codex-extensions`。

## 試用

> 只用這組示範資料研究產品退貨率。一月出貨 100 件、退貨 4 件，二月出貨 200 件、退貨 6 件。先列大綱，自主追問，做一份有圖表的 PDF，交代還缺哪些資料。

報告應說明退貨件數雖然增加，退貨率卻從 4% 降至 3%。判斷品質是否改善前，先確認各月的退貨是否都來自當月的出貨。

## 試做知識圖譜

> 只用以下虛構資料製作 PDF 與互動 HTML。甲公司公告已供貨給星河。媒體推測乙公司也供貨給星河，乙公司尚未確認。請畫出雙方與星河的關係，附來源、查核日期和限制，指出最值得補查的證據。

應有兩個箭頭指向星河，一條代表已確認的供貨關係，另一條代表媒體推測。在 HTML 選取星河，應能同時看到兩條連線，並從來源回查題目提供的摘錄。這兩個箭頭都無法證明甲、乙之間有合約。接著可提供乙公司附日期的否認聲明，詢問結論有何變化。沿用相同的筆記 ID，重新查證並比較前後快照。

## 執行需求與資料處理

- Codex 使用這次對話可用的工具研究，預設以繁體中文撰寫，需要其他語言可直接指定。外掛未附掛鉤、MCP 伺服器或額外 API 金鑰。
- [本機工具](skills/deep-research/TOOLS.md) 需要 Python 3.10 以上版本。PDF 使用 Chrome 和 Codex 桌面程式提供的 Node／Playwright 執行環境。若要手動指定路徑，可用 `DR_RUNTIME` 指向執行環境的相依套件目錄，以 `DR_CHROME` 指向 Chrome 執行檔。已在 macOS 測試，請安裝支援報告語言的字型。
- HTML 為選用格式。製作可編輯簡報另需 Codex Presentations 工具、Artifact Tool 和 openpyxl。各相依套件需另行取得，並遵循各自條款。
- 研究檔案、筆記、快照與成果保存在指定工作區。網路搜尋會把查詢內容送往啟用的服務供應商。分享前請檢查敏感資料，且只採用可信的列印樣式。研究紀錄工具會檢查結構與審閱狀態，仍須另行核對證據能否支持主張，並檢視實際輸出頁面。

## 驗證

在儲存庫根目錄執行 `python3 -B tests/check.py` 和 `python3 -B tests/test_deep_research.py`。第二個指令可加上 `--pdf` 驗證僅輸出 PDF 的情境，接著將圖譜輸出成 PDF 和 HTML，分別以手機與桌機的畫面寬度測試離線瀏覽。

## 版本與授權

- 2.4.0 — PDF 與離線 HTML 可加入附來源日期的有向知識圖譜，支援選取實體、查看共同關係與追查線索，以及比較快照。圖譜為選用功能，既有稿件與簡報的輸出方式維持不變。新程式使用 Python 標準函式庫與既有渲染工具。
- 2.3.1 — 新增供市集與輸入框使用的淺色、深色 SVG 圖示，以及 512 像素 PNG。
- 2.3.0 — 首次上架，提供修訂歷程、證據審查、自適應列印排版，以及選用的 HTML 與簡報。原始碼見[內附技能](skills/deep-research/SKILL.md)。研究方法參考 [Co-STORM](https://arxiv.org/abs/2408.15232)，未隨附上游框架，也未另行授予再散布權。
