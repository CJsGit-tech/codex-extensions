# 訂單系統的 ImageGen 提示詞

[English](prompts.md) · [查看插圖](README.zh-TW.md)

原圖使用內建的 `image_gen` 工具，以不透明背景生成。下方將提示詞譯成繁體中文，保留圖上指定的英文文字，方便與原圖比對。每個區塊各送出一次。若要製作繁中插圖，請將語言要求和圖中文字一併改成繁體中文。

## 雲端架構（cloud）

```text
用途為資訊圖表（infographic-diagram）。請為網路商店的工程與營運團隊設計一張精緻、可獨立閱讀的英文技術手冊單頁。米白紙張、深海軍藍油墨，少量藍綠色和橘色點綴。採用瑞士風格的編輯排版、靠左的粗體大標題、小型等寬藍綠色眉題，以及以海軍藍細線勾邊的清晰等角插畫。講究視覺細節，以下指定文字要清晰易讀、拼字正確。不要加標誌、頁尾或其他文字。橫式 3:2。
眉題 "ORDER SYSTEMS   /   01    ARCHITECTURE"。標題 "From checkout to dispatch"。由上到下分三排，放置帶標籤的緊湊插圖，呈現簡潔的系統地圖。服務圖示共九個。
第一排從左到右為網路商店 "Storefront" → 拱門 "Gateway" → 一疊伺服器 "Orders API" → 刷卡機 "Payment provider"。只有 Gateway 外圍加小型虛線框，標示 "Public edge"。Orders API 單獨位於淺藍綠色長框的頂端，長框標示 "Private services" 並延伸至第二排。
第二排位於 Private services 內，從 Orders API 以向下箭頭指向圓柱 "Orders and outbox"，再以向左箭頭從圓柱指向小型發射器 "Event relay"。
第三排放在標示 "Fulfillment" 的寬幅淺藍色區域。從 Event relay 以向下箭頭指向裝滿信封的托盤 "Paid orders"。此佇列只分兩條路，向右箭頭指向包裹輸送帶 "Dispatch worker"，向左箭頭標明 "Retry limit"，指向橘色托盤 "Dead letter queue"。兩個終點之間不要畫箭頭。全圖恰好八支單向箭頭，預留充足空間。
```

## API 循序圖（api）

```text
用途為資訊圖表（infographic-diagram）。請為網路商店的工程與營運團隊設計一張精緻、可獨立閱讀的英文技術手冊單頁。米白紙張、深海軍藍油墨，少量藍綠色和橘色點綴。採用瑞士風格的編輯排版、靠左的粗體大標題、小型等寬藍綠色眉題，以及以海軍藍細線勾邊的清晰等角插畫。講究視覺細節，以下指定文字要清晰易讀、拼字正確。不要加標誌、頁尾或其他文字。直式 2:3。
眉題 "ORDER SYSTEMS   /   02    API SEQUENCE"。大標題 "One order, one charge"。右上方放一張標示 "42" 的小型等角收據插畫和時鐘。依時間順序準確列出訊息紀錄，對齊編號、發送方 → 接收方、訊息三欄。逐行保留下列原文，所有箭頭由左向右。用三個藍綠色小標分組，搭配極淺的水平分隔線。
"01   Checkout"
"1   Storefront → API     POST /orders · key K"
"2   API → DB     Save pending order with K"
"3   DB → API     Order 42 created"
"4   API → Provider     Charge order 42 · key K"
橘色時鐘註記 "Timeout · Payment status unknown"
"5   API → Storefront     202 Accepted · /orders/42"
"02   Retry"
"6   Storefront → API     Same POST · key K"
"7   API → DB     Look up customer and K"
"8   DB → API     Order 42 still pending"
"9   API → Storefront     202 Accepted · /orders/42"
"03   Payment callback"
"10   Provider → API     Payment webhook · order 42"
"11   API     Verify signature and event ID"
最後以三條分開的橫帶呈現互斥的結果，分別配上勾號、重疊紙張、警告盾牌插圖。文字完全照下列內容排版。
"First valid success" "Commit paid state and dispatch event together" "200 OK"
"Already processed" "Skip dispatch" "200 OK"
"Invalid signature" "Reject callback" "401 Unauthorized"
不要加其他資料列或連接線。
```

## 出貨復原流程（workflow）

```text
用途為資訊圖表（infographic-diagram）。請為網路商店的工程與營運團隊設計一張精緻、可獨立閱讀的英文技術手冊單頁。米白紙張、深海軍藍油墨，少量藍綠色和橘色點綴。採用瑞士風格的編輯排版、靠左的粗體大標題、小型等寬藍綠色眉題，以及以海軍藍細線勾邊的清晰等角插畫。講究視覺細節，以下指定文字要清晰易讀、拼字正確。不要加標誌、頁尾或其他文字。直式 2:3。
眉題 "ORDER SYSTEMS   /   03    OPERATIONS"。大標題 "Can we safely retry dispatch?"。設計一張精緻的營運決策圖解，將三個編號階段由上往下排列。各階段以粗體提問，下方各列精準對齊，左側以顏色標示條件，右側放對應行動。逐字使用指定文字。每組條件與行動之間只放一支小型向右箭頭，無須其他連接線。安全路徑用藍綠色，結果不明用琥珀色。頂端放寬幅橫條，畫出卡在佇列中的包裹，附上 "Paid order in dead letter queue" 和 "Pause automatic retries"。
階段 "1   Check the carrier record" 搭配小貨車插圖。
"Shipment exists → Record tracking, notify customer and close"
"Unknown → Escalate to carrier support"
"Confirmed absent → Fix dispatch error and check stock"
階段 "2   Is stock reserved?" 搭配小倉庫插圖。
"No → Notify customer and hold order"
"Yes → Replay once with the original dispatch key"
階段 "3   Shipment confirmed?" 搭配小型條碼掃描器插圖。
"Yes → Record tracking, notify customer and close"
"No or timeout → Escalate to carrier support"
每一列在所屬階段都必須恰好出現一次。不同的可能結果之間不要畫連接線。
```
