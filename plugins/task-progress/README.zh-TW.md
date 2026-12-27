# Task Progress · 0.7.2

[English](README.md)

在目前對話的內嵌應用程式追蹤多步驟任務。每列會列出該步驟的檢查類型，展開即可查看證據或要求重跑。失敗的檢查和等待人工決定的項目會自動展開。支援英文和繁體中文。

[試用三個提示詞](../../examples/task-progress/runs.zh-TW.md) · [執行流程](../../docs/workflows.zh-TW.md#task-progress) · [外掛目錄](../../README.zh-TW.md)

[![Task Progress 的三個入門提示詞](../../examples/task-progress/prompts.zh-TW.png)](../../examples/task-progress/runs.zh-TW.md)

## 在 Codex 桌面程式即時查看進度

同一個對話有新任務時，面板會切換到新清單。展開「Earlier in this chat」即可查看先前計畫。即使隱藏面板後暫停輪詢，後續仍會沿用該面板。收到平台通知面板已關閉後，下個任務就能開啟新畫面。若平台關閉面板卻未通知外掛，可說「重新開啟 Task Progress」來恢復。重啟 MCP 伺服器會清空記憶體中的畫面登錄資料。

0.7.2 版以 MCP App 內嵌清單，Codex 桌面程式可將它顯示在右側欄或對話中。面板顯示時，工作期間每兩秒檢查一次更新，閒置時每四秒檢查一次。它沿用現有的 MCP 連線，不會開啟 localhost 連接埠。

測試 0.7.0 版時，在 macOS 重新開啟 Codex 桌面程式後，同一個側欄從 **2/3 步驟已完成** 自動更新為 **3/3 步驟已驗證**，不用重新載入，也仍可在對話裡查看先前計畫。

## 安裝

請使用 macOS、Git、可從 PATH 執行的 Python 3.10 以上版本，以及已登入且支援 CLI 外掛的 Codex 桌面程式。執行時只使用 Python 標準函式庫，不需額外帳號、API 金鑰或第三方 Python 套件。在可信的本機儲存庫根目錄，先檢查[掛鉤](hook.py)、[掛鉤設定](hooks/hooks.json)和 [MCP 指令](.mcp.json)。掛鉤與伺服器會以你的本機帳號執行 Python。MCP 使用標準輸入與輸出，內嵌程式透過平台呼叫 MCP，無須啟動 HTTP 監聽服務。

```sh
codex plugin marketplace add "$PWD"
codex plugin add task-progress@codex-extensions
```

請保留這份本機儲存庫，避免重複註冊同名市集或同時啟用兩份 Task Progress。在設定中授予信任前，請先檢查掛鉤，更新後也要再確認。完全退出 Codex 桌面程式，再重新開啟並建立新對話。無需重新啟動電腦。

## 從 0.6.0 升級

在既有的 codex-extensions 儲存庫執行以下指令。

```sh
git pull --ff-only
codex plugin add task-progress@codex-extensions
```

完全退出再開啟 Codex 桌面程式，讓舊版 HTTP 監聽服務停止並載入內嵌程式。關閉瀏覽器裡舊的追蹤分頁。若使用自動追蹤，請在設定中確認掛鉤的信任狀態。

## 呼叫方式

在 Codex 桌面程式開啟新對話，輸入 `@`。若清單中有 Task Progress，就選取它並說「追蹤 README 審閱、連結檢查和摘要的進度。」也可用 `$task-progress:progress` 呼叫內附技能。信任 UserPromptSubmit 掛鉤後，一般多步驟工作即使沒提及外掛，也會自動收到追蹤指引，由代理判斷何時建立計畫。只詢問狀態時，應只讀取目前對話，不建立新任務。

若要測試自動啟用，請另開對話並說「審閱 README，執行目錄檢查，摘要說明失敗項目。」觀察內嵌程式是否即時更新，切回原對話確認兩邊只保留各自的計畫。安裝本身不會自動授予新的掛鉤信任權限。

## 第一次試用

> 用 Task Progress 規劃一份審閱 README 的示範清單。不要編輯檔案或執行指令。

預期目前對話會出現示範計畫，不會改動專案，但仍會在本機寫入計畫資料。啟用掛鉤後，後續多步驟提示會自動套用追蹤指引。若不信任掛鉤，請明確使用 `$task-progress:progress`。

## 進一步試用

在可隨時捨棄的測試專案中，請 Codex 執行以下要求。

> 用 Task Progress 檢查測試套件，挑一項相關測試執行並整理結果。記下測試名稱與輸出，列出仍待確認的事項。

在介面中展開步驟，或在對話中詢問細節。只要必要檢查失敗，該步驟就應保持未完成。MCP 服務會記錄重跑要求，再由代理評估並執行符合條件的測試。請勿直接信任儲存的指令。

## 驗證

使用 Node.js 22.19 以上版本與 Python 3.10 以上版本，從完整儲存庫的根目錄執行 `python3 -B tests/task-progress/run.py`、`python3 -B examples/task-progress/test_examples.py` 和 `python3 -B tests/check.py`。測試位於可安裝套件之外。冒煙測試會把執行環境複製到暫存區，檢查掛鉤輸出、透過 MCP 探索工具、儲存與讀取示範計畫、確認跨對話存取遭拒，並檢查狀態工具。這項測試不會操作桌面介面。

只想檢視時，可在目前工作階段執行 `python3 -I -B status.py`，或在另一個終端機指定單一對話 ID。人工檢查須由本人核對目前的預期結果後，在另一個終端機確認。請在 `plugins/task-progress/` 目錄執行 `python3 -I -B scripts/confirm.py CHAT PLAN STEP CHECK REVISION`，並代入實際參數。

## 失敗時的處理方式

- 若面板無法開啟，在對話裡繼續維護清單。若 MCP 無法使用，請告知資料暫時無法保存，檢查 Python 指令與外掛狀態後再試。沒有證據就不能聲稱檢查已通過。
- 若想安全測試失敗情境而不動用真實專案，執行 `python3 -B tests/task-progress/support/smoke.py`。最後一個狀態請求會在已綁定的測試工作階段使用另一個對話 ID。預期收到 MCP 錯誤，且不會洩露該對話資料。
- 若要停止使用，請在 Codex 停用外掛和掛鉤。移除外掛不會清除獨立資料庫。

## 隱私

掛鉤會讀取提示事件並傳回該工作階段的指引，不會儲存提示詞。計畫、檢查指令、證據與歷史紀錄以未加密形式保存在 `$CODEX_HOME/task-progress/plans.sqlite`，通常位於 `~/.codex` 下。每個對話都有獨立的清單、歷史與重跑佇列。呼叫 MCP 需要平台提供的對話執行緒 ID，或已綁定工作階段的程序。計畫完成 72 小時後，該計畫及其證據會過期，並在下次存取資料庫時清除。未完成的計畫會持續保留。工具結果可能出現在 Codex 對話裡。分享資料時請移除私人資訊與暫時性的畫面識別碼。

外掛不向外部服務傳送遙測資料。Codex 可能將工具輸出放入模型請求。內嵌程式透過 MCP 讀取狀態及排入重跑要求，伺服器不會執行佇列中的指令。沒有平台執行緒 ID 或程序綁定時，MCP 伺服器會拒絕呼叫。請只在可信的單人帳號中使用。

[版本紀錄](CHANGELOG.zh-TW.md) · [MIT 授權](LICENSE) · [上游專案](https://github.com/CJsGit-tech/task-progress)

## 本機相容性

在 Codex CLI 0.174.0 版中，若根目錄有可攜版資訊清單，CLI 雖能找到 MCP 伺服器，卻會漏掉提示掛鉤。本機版本使用 Codex 資訊清單和 `.mcp.json`，讓兩者都能被找到。儲存庫將可攜版定義放在安裝目錄外供參考。變更格式前請重新確認掛鉤可被找到。即使找到掛鉤，仍須使用者授予信任。
