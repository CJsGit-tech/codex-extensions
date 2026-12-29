# 外掛執行流程

[English](workflows.md) · [外掛目錄](../README.zh-TW.md) · [安裝與疑難排解](installation/README.zh-TW.md) · [試用範例](../examples/README.zh-TW.md)

每張圖追蹤一次請求。從上往下讀，依箭頭上的條件選擇分支。箭頭往回指時，代表 Codex 會重新檢查前面的步驟。各外掛都能獨立運作。

[Ambition](workflows.zh-TW.md#ambition) · [DeepResearch](workflows.zh-TW.md#deepresearch) · [Design Studio](workflows.zh-TW.md#design-studio) · [Diagram Studio](workflows.zh-TW.md#diagram-studio) · [ImageGen Studio](workflows.zh-TW.md#imagegen-studio) · [Task Progress](workflows.zh-TW.md#task-progress) · [Video Scripts](workflows.zh-TW.md#video-scripts)

## Ambition

**Codex 什麼時候會先提問？**

```mermaid
flowchart TD
    A["描述任務"]:::user --> B["確認目標、範圍和成功條件"]
    B --> C{"缺少的資訊會改變提示詞嗎？"}:::choice
    C -->|是| D["回答一個問題"]:::user
    D --> B
    C -->|否| E["檢查相關工具和存取權限"]
    E --> F["對照限制條件檢查草稿"]
    F --> G(["一段可重複使用的提示詞"])
    classDef default fill:#e6f6ec,stroke:#246342,color:#123b28
    classDef user fill:#e6f1ff,stroke:#225796,color:#12345b
    classDef choice fill:#f1f4f8,stroke:#475569,color:#172536
```

_藍色代表使用者輸入，灰色代表判斷，綠色代表處理步驟或結果。_

你隨時可以要求先看草稿。Ambition 會在提示詞外註明重要資訊缺口，交付提示詞後就停下來，等你決定是否執行。

[試用 Ambition](../examples/ambition/runs.zh-TW.md) · [執行規則](../plugins/ambition/skills/ambition/SKILL.md)

## DeepResearch

**什麼證據會改變研究方向？**

```mermaid
flowchart TD
    A["提出研究問題"]:::user --> B["保存大綱，列出可能推翻初判的證據"]
    B --> C["追溯主張來源並核算數字"]
    C --> D{"繼續追問可能改變結論嗎？"}:::choice
    D -->|是| E["修訂問題並記錄原因"]
    E --> C
    D -->|否| F(["附來源的研究結果與未解問題"])
    classDef default fill:#e6f6ec,stroke:#246342,color:#123b28
    classDef user fill:#e6f1ff,stroke:#225796,color:#12345b
    classDef choice fill:#f1f4f8,stroke:#475569,color:#172536
```

_藍色代表使用者輸入，灰色代表判斷，綠色代表處理步驟或結果。_

例如退貨件數增加，退貨率卻可能下降。查到出貨量，就能比較兩者的差異。若你要求先審閱大綱，研究會在那裡暫停。

[試用 DeepResearch](../examples/deep-research/runs.zh-TW.md) · [執行規則](../plugins/deep-research/skills/deep-research/SKILL.md)

## Design Studio

**完整設計提案何時可以進入下一階段？**

```mermaid
flowchart TD
    A["說明任務與偏好"]:::user --> B["研究實際案例"]
    B --> N["將 00 設計敘事寫入 Markdown"]
    N --> P{"確認敘事構想了嗎？"}:::choice
    P -->|修改| N
    P -->|確認| W["依頁面編號連結線框圖與敘事"]
    W --> D["展示 01 創意方向"]
    D --> C{"選定風格了嗎？"}:::choice
    C -->|修改| D
    C -->|選定| F["製作流程、體驗分鏡與設計系統"]
    F --> G(["審閱過的設計提案"])
    classDef default fill:#e6f6ec,stroke:#246342,color:#123b28
    classDef user fill:#e6f1ff,stroke:#225796,color:#12345b
    classDef choice fill:#f1f4f8,stroke:#475569,color:#172536
```

_藍色代表使用者輸入，灰色代表判斷，綠色代表處理步驟或結果。_

單獨使用 `@Design Studio narrative` 只產出 00。完整提案先確認 00 的構想，再繪製線框圖。明確選定 01 的風格後，才會繼續製作 02 至 04。若更換風格，會回到第 01 份。實作產品需另外授權，Review 與 Verify 只讀取資料。

[試用 Design Studio](../examples/design-studio/runs.zh-TW.md) · [執行規則](../plugins/design-studio/skills/design-studio/SKILL.md)

## Diagram Studio

**怎麼把筆記變成圖表或圖片檔？**

```mermaid
flowchart TD
    A["提供筆記或既有圖表"]:::user --> B{"需要什麼格式？"}:::choice
    B -->|預設| C["選擇圖表類型並核對關係"]
    C --> D(["聊天中的 Mermaid 預覽"])
    D -->|編輯流程圖| I["在側欄選擇流程"]
    I --> L["開啟該流程的獨立畫布"]
    L --> J["調整節點、連線與圖例"]
    J --> K(["匯出含圖例的 PNG"])
    B -->|JPG 或 PNG| E["渲染原有或新寫的 Mermaid"]
    E --> F["重開圖片檢查標籤、箭頭和邊界"]
    F --> G(["已檢查的圖片檔"])
    B -->|生成插圖| H(["ImageGen 插圖"])
    classDef default fill:#e6f6ec,stroke:#246342,color:#123b28
    classDef user fill:#e6f1ff,stroke:#225796,color:#12345b
    classDef choice fill:#f1f4f8,stroke:#475569,color:#172536
```

_藍色代表使用者輸入，灰色代表判斷，綠色代表處理步驟或結果。_

要精確匯出，請提供 Mermaid 原始碼。只看截圖可能無法確認所有連線。你也可以同時要求 Mermaid 和 JPG，保留可編輯版本。

[試用 Diagram Studio](../examples/diagram-studio/runs.zh-TW.md) · [執行規則](../plugins/diagram-studio/skills/diagram-studio/SKILL.md)

## ImageGen Studio

**什麼情況會呼叫圖片生成工具？**

```mermaid
flowchart TD
    A["描述主體並提供參考圖"]:::user --> B["區分固定條件與可自由發揮的部分"]
    B --> C{"需要生成圖片嗎？"}:::choice
    C -->|否| D(["提示詞、講評或規劃"])
    C -->|是| E["使用內建工具生成圖片"]
    E --> F["對照需求檢查細節"]
    F --> G{"有明顯缺陷且預算允許修正嗎？"}:::choice
    G -->|是| H["修正一次並重新檢查"]
    H --> I(["選定的圖片與尚未解決的問題"])
    G -->|否| I
    classDef default fill:#e6f6ec,stroke:#246342,color:#123b28
    classDef user fill:#e6f1ff,stroke:#225796,color:#12345b
    classDef choice fill:#f1f4f8,stroke:#475569,color:#172536
```

_藍色代表使用者輸入，灰色代表判斷，綠色代表處理步驟或結果。_

檢查建模三視圖時，會比對正面、側面和背面的特徵位置。若無法使用圖片生成工具，Codex 會說明原因，並提供可直接使用的提示詞。

[試用 ImageGen Studio](../examples/imagegen-studio/runs.zh-TW.md) · [執行規則](../plugins/imagegen-studio/skills/imagegen-studio/SKILL.md)

## Task Progress

**一個步驟要符合哪些條件才算驗證通過？**

```mermaid
flowchart TD
    A["提出多步驟任務"]:::user --> B["建立或修訂檢查清單"]
    B --> C["將步驟標為執行中並蒐集證據"]
    C --> D{"已記錄證據且所有必要檢查都通過嗎？"}:::choice
    D -->|是| E(["步驟驗證通過"])
    D -->|否| F["步驟仍未通過驗證"]:::pending
    F -->|修正後或收到安全的重跑請求| C
    E -->|還有下一步| C
    classDef default fill:#e6f6ec,stroke:#246342,color:#123b28
    classDef user fill:#e6f1ff,stroke:#225796,color:#12345b
    classDef choice fill:#f1f4f8,stroke:#475569,color:#172536
    classDef pending fill:#ffe9e7,stroke:#993d38,color:#662521
```

_藍色代表使用者輸入，灰色代表判斷，綠色代表處理步驟或結果。紅色代表未通過驗證的步驟。_

展開步驟可查看證據。要求重跑會把檢查排入佇列。人工檢查只能由使用者在終端機確認。單純查詢進度不會更改計畫。

[試用 Task Progress](../examples/task-progress/runs.zh-TW.md) · [執行規則](../plugins/task-progress/skills/progress/SKILL.md)

## Video Scripts

**影片製作會在哪一步停下來？**

```mermaid
flowchart TD
    A["說明觀眾和預期成果"]:::user --> B{"希望收到什麼成果？"}:::choice
    B -->|只需文字| C(["腳本或旁白"])
    B -->|需要新畫面| D{"已確定風格或授權代選嗎？"}:::choice
    D -->|否| E["選擇視覺方向"]:::user
    E --> F["規劃鏡頭並準備素材"]
    D -->|是| F
    F -->|先看分鏡| G(["供審閱的分鏡"])
    F -->|影片| H["渲染並播放檢查"]
    H --> I(["指定的樣片或成片"])
    classDef default fill:#e6f6ec,stroke:#246342,color:#123b28
    classDef user fill:#e6f1ff,stroke:#225796,color:#12345b
    classDef choice fill:#f1f4f8,stroke:#475569,color:#172536
```

_藍色代表使用者輸入，灰色代表判斷，綠色代表處理步驟或結果。_

教學與劇情影片都能從現有腳本、錄音或鏡頭開始。若要求先看樣片，交付樣片後就會暫停。製作可播放的影片需要渲染器或影片工具。

[試用 Video Scripts](../examples/video-scripts/runs.zh-TW.md) · [執行規則](../plugins/video-scripts/skills/video-scripts/SKILL.md)
