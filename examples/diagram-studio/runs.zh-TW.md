# Diagram Studio 使用範例

[English](runs.md) · [範例總覽](../README.zh-TW.md) · [執行流程](../../docs/workflows.zh-TW.md#diagram-studio)

在新對話中選取 **@Diagram Studio**，貼上其中一個指令。每張圖都可以編輯 Mermaid 原始碼。你也可以在對話中修改規則，請 Codex 重新繪圖。

## 判斷要借書還是預約

```text
畫出圖書館借書流程。有書就借，否則預約。
```

**執行過程**　找出是否有書可借的判斷條件，畫成決策節點，再標示兩個分支。

```mermaid
flowchart TD
    A["開始借書"]:::input --> B{"有書可借嗎？"}:::decision
    B -->|有| C(["借書"]):::action
    B -->|沒有| D(["預約"]):::action
    classDef input fill:#e6f1ff,stroke:#225796,color:#12345b
    classDef decision fill:#f1f4f8,stroke:#475569,color:#172536
    classDef action fill:#e6f6ec,stroke:#246342,color:#123b28
```

藍色是起點，灰色是判斷條件，綠色是兩種可能的動作。只有走「沒有」分支才會預約。

## 追蹤一次上傳重試

```text
畫出 App 向 API 上傳檔案、收到 503、重試一次後收到 201 的過程。
```

**執行過程**　依呼叫順序排列 App 和 API，將請求與回應一一配對，並限制只重試一次。

```mermaid
sequenceDiagram
    participant App
    participant API
    App->>API: 上傳
    API-->>App: 503 服務暫時無法使用
    loop 重試一次
        App->>API: 再次上傳
        API-->>App: 201 已建立
    end
```

實線箭頭是請求，虛線箭頭是回應。第二次上傳成功。

## 畫出版本發布時間軸

```text
畫出版本發布時間軸。週一凍結版本，週二品管測試，週五上線。
```

**執行過程**　找出三個日期，配對各自的里程碑，再依一週中的先後順序排列。

```mermaid
timeline
    title 版本發布週
    週一 : 凍結版本
    週二 : 品管測試
    週五 : 上線
```

由左至右閱讀。間距只表示事件順序，題目沒有指定品管測試持續多久。
