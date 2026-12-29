# Design Studio 使用範例

[English](runs.md) · [範例總覽](../README.zh-TW.md) · [執行流程](../../docs/workflows.zh-TW.md#design-studio)

在新對話中選取 **@Design Studio**，貼上其中一個指令。這些範例採用 [Design Studio 技能](../../plugins/design-studio/skills/design-studio/SKILL.md)。當時已達可用代理程式的數量上限，因此由同一個代理程式查閱參考資料並撰寫回覆。

## 選擇列車發車看板的設計方向

```text
用純文字比較兩種手機版列車發車看板設計，對象是每天搭車的通勤族。先不要實作。
```

**研究**　[National Rail](https://www.nationalrail.co.uk/live-trains/departures/london-kings-cross/) 讓乘客查看車站所有發車班次，也能依目的地篩選。[Transit](https://help.transitapp.com/article/103-save-your-favorite-transit-lines) 則把釘選的路線排在附近路線清單的最前面。這兩個做法分別對應到乘客打開畫面時可能最想看到的資訊。

**00 設計敘事初稿 · P01 · 發車看板**

只想看敘事時，可輸入 `@Design Studio narrative` 並附上前面的需求。以下示範 `design/00-design-narrative.md` 中的一頁，線框圖待製作。

> **視覺方向**　發車時間採用粗體等寬數字。月台異動時用醒目的色塊加上「月台變更」文字，在灰階畫面也能辨認。
>
> **版面構想**　車站名稱和目的地篩選放在班次清單上方。月台號碼靠右對齊，方便乘客邊走邊比對。
>
> **互動方式**　點選班次展開沿途停靠站，收合後保留原本的清單位置。換月台時，在新號碼旁保留原號碼。

以下示範完整提案在使用者確認 P01 後的下一步。對應的線框圖會沿用 P01 編號，並連回這段敘事。

**01 設計方向（Creative Directions）**　以下時間與月台僅供示範。

| A · 我的班次 | B · 車站看板 |
| --- | --- |
| **08:12 往 Central** | **從 Oak Park 出發** |
| **第 6 月台** · 原為第 2 月台 | 08:10 · Riverside · 第 3 月台 |
| 下一班往 Central 的車在 08:27 發車 | 08:12 · Central · 第 6 月台（原為第 2 月台） |
| 顯示所有班次 | 08:27 · Central · 第 1 月台 |

> 如果每天都走同一條通勤路線，我推薦 **A**。月台號碼用最大的字，臨時換月台時把原號碼留在旁邊。常換路線的人可能更喜歡 **B**，因為時間上下對齊，方便快速比較其他班次。
>
> 你希望我接著發展 A 還是 B？

**暫停點**　這次示範停在選擇方向，尚未核准或實作任何方案。

## 審查草稿儲存失敗的處理方式

```text
審查這個草稿編輯器的行為。儲存失敗時沒有提示，文字也被清空了。先不要修改。
```

**追查問題**　使用者遺失草稿，又不知道儲存失敗。短暫出現的[浮動通知](https://www.radix-ui.com/primitives/docs/components/toast)可能在使用者注意到之前就消失。[W3C 的狀態訊息指引](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html)說明如何讓輔助技術讀出狀態變化，同時把焦點留在編輯器。

**審查結果**

> 這是資料遺失問題。儲存期間應保留草稿內容。等待回應時顯示「儲存中⋯」，防止重複送出。失敗時在「再試一次」旁持續顯示「無法儲存。你編輯的內容仍在這裡。」等伺服器確認已儲存目前版本後，再提示「已儲存」。

**驗證範圍**　這次只依描述進行唯讀審查。由於沒有可操作的編輯器，未實測重試或鍵盤焦點。

## 選圖比較各店的銷售成長貢獻

```text
哪種圖最能看出哪家店增加的銷售額最多？四月至五月以千美元計，Oak 從 80 到 92，Elm 從 10 到 15，Ash 從 30 到 22。
```

**選擇指標**　各店五月銷售額減去四月銷售額。[水平長條圖](https://help.tableau.com/current/pro/desktop/en-us/buildexamples_bar.htm)可用同一把尺比較不同門市。若想解釋銷售總額如何變動，[瀑布圖](https://learn.microsoft.com/en-us/power-bi/visuals/power-bi-visualization-waterfall-charts)會更適合。

**圖表建議**

> **Oak 增加的銷售額最多，達 12,000 美元。** 依增加金額排序，標明各店的增減金額。Elm 的成長率最高，達 50%，但只增加了 5,000 美元。

```text
銷售額變動（千美元）
Oak          │████████████  +12
Elm          │█████          +5
Ash  ████████│               −8
             0
```

**核對**　三家門市合計增加 9,000 美元。分別加總各月銷售額，四月是 120,000 美元，五月是 129,000 美元，差額一致。
