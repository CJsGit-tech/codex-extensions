# Task Progress 使用範例

[English](runs.md) · [範例總覽](../README.zh-TW.md) · [執行流程](../../docs/workflows.zh-TW.md#task-progress)

在 Codex 開啟這個儲存庫，選取 **@Task Progress**，貼上其中一個指令。每個範例都使用 Python 3.10 以上版本和暫存設定檔執行[結帳測試](test_examples.py)。以下結果整理自 MCP 伺服器的實際回應。測試只檢查面板資料，沒有開啟 Codex 桌面程式，也沒有變更真實訂單。

## 驗算訂單總額

```text
執行訂單範例，核對兩件單價 120 元和一件單價 180 元的商品，合計是否為新台幣 420 元。
```

1. **讀取（Read）** 商品數量與單價。
2. **驗算（Verify）** 測試算出 `2 × 120 + 1 × 180 = 420`，並記錄 `420 TWD` 作為佐證。
3. **回報（Report）** 三個步驟都已通過。

```text
Order total
Read    passed
Verify  passed    420 TWD
Report  passed
```

## 庫存檢查失敗後重新驗證

```text
執行庫存範例。庫存不足時連續要求複查兩次，補貨後再檢查。
```

訂單需要三件商品。測試對同一個未通過的檢查提出兩次複查要求，接著提高庫存量並記錄新證據。

| 階段 | 庫存檢查 | 排隊中的要求 | 驗算步驟（Verify） |
| --- | --- | ---: | --- |
| 初次盤點 | 未通過 · 庫存 2 件 | 0 | 未通過 |
| 兩次複查要求 | 未通過 · 庫存 2 件 | 1 | 未通過 |
| 補貨後 | 通過 · 庫存 5 件 | 0 | 執行中 |

兩次相同的要求只排入佇列一次。範例停在單項檢查通過時。上層的 Verify 步驟還需要另外記錄完成狀態，Report 仍待執行。

## 查看另一段對話能讀取的資料

```text
執行對話隔離範例。第二段對話看得到第一段對話的訂單嗎？
```

1. 在第一段測試對話啟動 **Store-only order**，讓 Verify 維持執行中。
2. 用第二個測試身分讀取面板，得到空白的計畫清單。
3. 再次讀取原面板，確認清單仍保有三個步驟的狀態。

```text
第二段對話    plans = []
第一段對話    Store-only order
              Read passed · Verify running · Report pending
```

---

在儲存庫根目錄執行以下指令，即可重跑三個範例。只要觀察到的行為符合情境，測試就會通過，包括刻意讓庫存檢查失敗的情境。

```sh
python3 -B examples/task-progress/test_examples.py
```

```text
test_1_order (__main__.Examples.test_1_order) ... ok
test_2_stock (__main__.Examples.test_2_stock) ... ok
test_3_sessions (__main__.Examples.test_3_sessions) ... ok
```
