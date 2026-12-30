# Diagram Studio · 0.7.0

[English](README.md)

請在支援外掛的環境中選取 **@Diagram Studio**，說明想了解的問題。對話預設使用 Mermaid。若要使用 ImageGen，需要平台提供影像工具。請勿輸入機密資訊。

**字型與尺寸**　選取節點或連線後按「字型」，可調整黑體、明體、等寬、圓體或楷體、10 到 32 px 字級、字重、斜體及字色。節點也能設定寬高。字型取自裝置，缺字時由系統替補。

**模組 I/O**　開啟一張流程圖後按「模組 I/O」。拖曳接點連線，拖到空白處可接新模組。選取連線後拖動方形端點可改接，並可設定雙向、選填、條件、路徑和文字。選取模組後拖曳四角，或在「外觀」調整尺寸與標題字型。點接點名稱可修改型別、字型及是否接受多條線。Shift 多選可封裝。範本保存在這張圖內。

按「套用」才會將變更寫回原流程，關閉前可捨棄。一般畫布保留群組與圖例，模組畫布顯示接點與詳細走線。要匯出含接點的 PNG，請在模組畫布按下載。此功能用於繪圖，不執行自動化。

流程圖預設在聊天中顯示 Mermaid。產圖完成後，外掛會要求開啟 Diagram Studio 分頁。每個流程都有一張 Model Card，上方是圖名，下方顯示實際縮圖。點卡片才進入該流程的獨立畫布。可依文件或流程名稱搜尋，在「本對話全部」找回舊圖。「切換流程」會等候儲存完成。每張圖各自保留節點、連線、圖例及版本。支援 MCP Apps 的 Codex 可顯示內嵌畫布，位置由主機決定。需要 python3，無須啟動網站。圖依對話儲存在 Codex 設定目錄的 diagram-studio/diagrams.sqlite。聊天中的圖是快照。特殊時序圖、時間軸與架構圖保留 Mermaid。

拖曳移動節點，雙擊改字，Shift 多選，⌘/Ctrl+C 和 V 複製貼上。選起點、按連線、再選終點。點連線可改字、反向或刪除。選取節點後開啟「圖例」，為顏色和形狀的組合命名。修改分類會同步更新同類節點，刪除分類保留節點樣式。點圖例可選取整組。

選「群組」，拖曳拉出背景框，輸入名稱並選顏色。點框線或名稱選取群組，拖曳框線移動、拖右下角調整大小，按「編輯群組」改名。群組是背景標記，移動或刪除框線會保留原有節點和連線。卡片縮圖及 PNG 會顯示分組，PNG 也會包含圖例。

先[加入市集](../../docs/installation/README.zh-TW.md)，再執行 `codex plugin add diagram-studio@codex-extensions`，然後開啟新對話。

[試用三個提示詞](../../examples/diagram-studio/runs.zh-TW.md) · [執行流程](../../docs/workflows.zh-TW.md#diagram-studio) · [外掛目錄](../../README.zh-TW.md)

[![Diagram Studio 的三個入門提示詞](../../examples/diagram-studio/prompts.zh-TW.png)](../../examples/diagram-studio/runs.zh-TW.md)

## 從結帳到出貨

顧客已經付款，商店卻仍顯示「處理中」。這時該再試一次嗎？以下三張圖從不同角度追蹤同一筆虛構訂單，帶你看懂商店前台、金流和出貨團隊如何合作。

選取 **@Diagram Studio**，貼上下方任一段提示詞。用日常用語描述即可，團隊名稱、狀態和重試規則都可以換成自己的。如果希望助理補足缺漏並標示假設，請明確要求它提出設計方案。

從英文 Mermaid 原始碼直接匯出的 JPG 圖檔 · [系統架構](../../examples/diagram-studio/jpg/cloud.jpg) · [API 循序圖](../../examples/diagram-studio/jpg/api.jpg) · [出貨復原流程](../../examples/diagram-studio/jpg/workflow.jpg)

同一筆訂單也有[三張 ImageGen 教學插圖](../../examples/diagram-studio/imagegen/README.zh-TW.md)，可供培訓使用。

試用時，在新對話選取 **@Diagram Studio**，輸入「分別畫出下單、付款、出貨，以及申請退貨、驗收、退款兩個流程」。確認出現兩張卡片，在其中一張圖移動節點，再切換到另一張確認排版保持不變。

## 1. 結帳在哪裡結束？出貨從哪裡開始？

> 為客服團隊畫一張雲端架構圖。商店前台透過公開閘道存取私有的訂單 API。API 呼叫外部金流服務，並把訂單和待發送事件存進同一個資料庫。事件轉送服務將已付款訂單送進佇列，再由出貨服務負責配送。超過重試上限後，佇列會把失敗訊息移到死信佇列。請標明哪些系統位於我們的雲端環境之外。

為了讓不同版本的 Mermaid 都能顯示中文標籤，這張圖以直向流程圖呈現架構。英文原始碼使用 `architecture-beta`。

```mermaid
flowchart TD
    shop["商店前台（外部）"]:::outside
    gateway["公開閘道"]:::service
    api["私有訂單 API"]:::service
    db[("訂單與<br/>待發送事件")]:::data
    relay["事件轉送服務"]:::service
    pay["金流服務商<br/>（外部）"]:::outside
    queue["已付款訂單佇列"]:::event
    worker["出貨服務"]:::service
    review["死信佇列"]:::event
    shop --> gateway --> api
    api --> pay
    api --> db --> relay --> queue
    queue --> worker
    queue -->|超過重試上限| review
    classDef outside fill:#f1eafe,stroke:#7041a1,color:#381e58
    classDef service fill:#e6f6ec,stroke:#246342,color:#123b28
    classDef data fill:#fff1d6,stroke:#92400e,color:#78350f
    classDef event fill:#cffafe,stroke:#0e7490,color:#164e63
```

[編輯英文架構圖原始碼](../../examples/diagram-studio/cloud.mmd)

紫色代表外部系統，綠色代表服務，琥珀色代表資料庫，青色代表佇列。從商店前台沿箭頭追蹤請求，經過閘道後，訂單 API 一次存下付款結果與出貨訊息，稍後再由事件轉送服務送出訊息。即使出貨服務暫時無法使用，商店仍能記錄付款。箭頭表示主要處理方向，下方循序圖會展開付款回呼的細節。

## 2. 重新送出結帳請求會重複扣款嗎？

> 畫出訂單 42 的 API 循序圖。商店用唯一的請求鍵 K 送出 POST /orders。付款呼叫逾時，API 回傳 202 和狀態查詢網址。商店重送相同請求時，請沿用處理中的訂單。畫出附簽章的付款回呼、重複送達和簽章無效三種情況。出貨訊息只能排入佇列一次。

```mermaid
sequenceDiagram
    autonumber
    participant C as 商店前台
    participant A as 訂單 API
    participant D as 訂單資料庫
    participant P as 金流服務商
    C->>A: 用請求鍵 K 送出 POST /orders
    A->>D: 登記 K 並儲存處理中的訂單
    D-->>A: 已建立訂單 42
    A->>P: 用 K 為訂單 42 扣款
    Note over A,P: 等待回覆逾時，扣款狀態未知。
    A-->>C: 202 Accepted，查詢位置 /orders/42
    C->>A: 用 K 重送同一筆 POST
    A->>D: 查詢這位顧客的請求鍵 K
    D-->>A: 訂單 42 已存在，仍在處理中
    A-->>C: 202 Accepted，沿用原查詢位置
    P->>A: 訂單 42 的付款 webhook
    A->>A: 驗證簽章與事件 ID
    alt 首次收到有效的付款成功通知
        A->>D: 在同一筆交易中寫入已付款狀態和出貨事件
        D-->>A: 交易已提交
        A-->>P: 200 OK
    else 事件已處理
        A-->>P: 200 OK，不重複出貨
    else 簽章無效
        A-->>P: 401 Unauthorized
    end
```

[編輯英文循序圖原始碼](../../examples/diagram-studio/api.mmd)

逾時代表付款結果尚未確定。第二次請求會用原來的鍵找到訂單 42，不再呼叫金流服務。收到有效的成功通知後，系統會在同一筆交易中更新訂單並寫入一筆出貨事件。這裡假設資料庫會確保顧客與請求鍵的組合唯一，也能以原子操作排除重複回呼。

## 3. 營運團隊何時能安全地重試出貨？

> 請為營運團隊整理已付款訂單用完自動重試次數後的處理流程。先暫停重試，查詢物流商紀錄。已有貨件就沿用，結果不明就轉交物流商客服，確認沒有貨件才修正錯誤。只有已保留庫存時，才能用原出貨鍵重送一次。標出該通知誰，以及何時能結案。

```mermaid
flowchart TD
    Q["已付款訂單的訊息進入死信佇列"] --> H["營運團隊暫停自動重試"]
    H --> D{"物流商有這筆訂單的貨件紀錄嗎？"}
    D -->|已有貨件| S["記錄物流追蹤碼"]
    D -->|結果不明| E["轉交物流商客服"]
    D -->|確認無貨件| F["修正出貨錯誤並檢查庫存"]
    F --> G{"已保留庫存嗎？"}
    G -->|否| B["通知顧客並暫緩處理訂單"]
    G -->|是| R["用原出貨鍵重送一次"]
    R --> A{"已確認出貨嗎？"}
    A -->|是| S
    A -->|否或逾時| E
    S --> C["通知顧客並結案"]
    classDef decision fill:#edf2f7,stroke:#475569,color:#0f172a
    classDef action fill:#dbeafe,stroke:#1d4ed8,color:#172554
    classDef hold fill:#fff1d6,stroke:#92400e,color:#78350f
    classDef done fill:#dcfce7,stroke:#166534,color:#14532d
    class D,G,A decision
    class Q,H,F,R,S action
    class E,B hold
    class C done
```

[編輯英文流程圖原始碼](../../examples/diagram-studio/workflow.mmd)

藍色代表操作，灰色代表判斷，琥珀色代表尚待處理，綠色代表結案。只有確認無貨件且已保留庫存，才能重送。未收到回覆時應轉交物流商客服。這裡假設物流商會依出貨鍵避免重複出貨。

## 改成自己的情境

> 向［讀者］說明［流程］，幫他們判斷［問題］。流程從［觸發條件］開始。［負責人］把［項目］交給［下一位負責人］。若發生［異常］，請依［復原規則］處理。請標明流程如何結束，並指出缺少的資訊。

支援 Mermaid 的用戶端會直接在對話中顯示圖表。需要教學插圖時，請明確說「用 ImageGen 把出貨復原流程畫成訓練海報，直接顯示在對話裡」。若兩種格式都需要，請一併提出，ImageGen 插圖會另外生成。

## 匯出 Mermaid 圖表

可以說「把這張 Mermaid 圖表存成高解析度 JPG。」Diagram Studio 會在本機使用原始碼繪製白底圖表，再編碼成 JPEG。這需要 Mermaid CLI 等渲染工具，以及 macOS 的 sips 或 ImageMagick 等影像編碼工具。請確認檔案能正常開啟，所有標籤和箭頭都與原圖一致。一般對話仍使用原生 Mermaid。

## 驗證

逐一試用上述提示詞。每次應得到一段原生 Mermaid，關係與上圖一致，沒有點陣圖。改成只要求 ImageGen 時，預期插圖直接顯示在對話內。特別確認貨件狀態不明時，流程不會直接進入重送。

## 更新紀錄

- 0.7.0 — 新增模組 I/O 畫布、接點與連線編輯、尺寸及字型設定，支援兩種畫布的 PNG 匯出。
- 0.6.0 — 新增內嵌側欄、流程卡片、獨立畫布、背景群組、顏色與形狀圖例、本機儲存和 PNG 匯出。
- 0.5.1 — 在市集和 `@` 選單加入分支圖示。
- 0.5.0 — 將原生 Mermaid 直接匯出成高解析度 JPG，無須透過生成式工具重繪。
- 0.4.0 — 對話支援原生 Mermaid，可明確要求直接顯示 ImageGen 插圖，並新增三個結帳範例。
- 0.3.0 — 加入雲端架構圖、API 循序圖、作業流程及選用的 ImageGen 插圖。
- 0.2.2 — 統一可攜版與 Codex 版的資訊清單，方便本機測試。
- 0.2.1 — 納入作者在本機對原始碼輸出、內嵌圖例和備用 HTML 渲染方式的改善。
- 0.2.0 — 原始個人外掛提供架構圖、流程圖和時間軸模式。
