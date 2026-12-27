# 安裝 Codex Extensions

[English](README.md) · [外掛目錄](../../README.zh-TW.md) · [範例集](../../examples/README.zh-TW.md)

**只需完全退出再開啟 Codex 桌面程式，不必重開電腦。** 在 macOS 可按 ⌘Q 退出。只關閉視窗時，程式可能仍在執行。

## 加入市集

請使用已登入且支援外掛的 Codex 桌面版，在同一台電腦安裝 Git 和 Codex CLI。終端機與桌面程式須使用同一個使用者帳號和 Codex 設定目錄。如果外掛來源已顯示 **Codex Extensions**，可略過這一步。

在任意目錄執行一次下列指令。CLI 會從公開的 GitHub 儲存庫下載並管理本機副本。加入市集後，仍可自行選擇要安裝的外掛。

```sh
codex plugin marketplace add https://github.com/CJsGit-tech/codex-extensions.git
```

## 在桌面程式安裝

1. 完全退出再開啟 Codex 桌面程式，進入 **Plugins**。
2. 在市集來源選單選擇 **Codex Extensions**。這個獨立市集與預設目錄分開顯示。
3. 選擇 Ambition、DeepResearch、Design Studio、Diagram Studio、ImageGen Studio、Video Scripts 或 Task Progress，逐一按 **Install**。
4. 若要讓 Task Progress 自動追蹤任務，請依下方說明設定 Hook。安裝完成後開啟新對話。

支援的來源和各用戶端差異，請參考 [OpenAI 市集指南](https://developers.openai.com/codex/plugins/build)。

## 也可以用終端機安裝

加入市集後，只執行想安裝的外掛所對應的指令。已在桌面程式安裝的外掛可略過。

```sh
codex plugin add ambition@codex-extensions
codex plugin add deep-research@codex-extensions
codex plugin add design-studio@codex-extensions
codex plugin add imagegen-studio@codex-extensions
codex plugin add diagram-studio@codex-extensions
codex plugin add video-scripts@codex-extensions
codex plugin add task-progress@codex-extensions
```

## 啟用 Task Progress 自動追蹤

在 macOS 執行 `python3 --version`，確認 PATH 中的 Python 至少為 3.10 版。先閱讀 [Hook 設定](../../plugins/task-progress/hooks/hooks.json)、[Hook 程式](../../plugins/task-progress/hook.py) 和 [MCP 伺服器](../../plugins/task-progress/server.py)。這些程式會以你的帳號在本機執行。確認信任後，前往 **Settings → Hooks**，選取 **Task Progress** 並授予信任，再退出並重開 Codex 桌面程式。

## 驗證安裝

開啟新對話，輸入 `@` 並選取外掛。從[範例集](../../examples/README.zh-TW.md)複製一段提示詞，對照實際結果。例如選取 **Ambition** 後送出下列內容。

```text
幫我寫一段製作儀表板的提示詞。
```

觀察它是否先問你想用儀表板做什麼決定。實際措辭可能不同。

若要測試自動追蹤，另開新對話，不加 `@`，再試一次 [Task Progress 範例](../../examples/task-progress/runs.zh-TW.md)。依用戶端而定，面板可能出現在對話中或側欄。

## 更新與疑難排解

- **找不到市集** — 執行 `codex plugin marketplace list`，檢查有沒有 `codex-extensions`。確認 CLI 和桌面程式使用相同的 Codex 設定目錄，且工作區允許自訂來源。
- **找不到外掛** — 執行 `codex plugin list`，確認已安裝並啟用。退出再開啟 Codex，另開對話輸入 `@`。避免同時啟用不同來源的同一外掛。
- **從 GitHub 更新** — 執行 `codex plugin marketplace upgrade codex-extensions`，再為使用中的外掛重跑上方安裝指令。若 Task Progress 的 Hook 有變更，重新授予信任前請先檢閱。
- **已登錄本機目錄** — 如果加入市集時指定的是本機目錄，請保留原路徑。在該目錄執行 `git pull --ff-only` 後重新安裝。避免重複登錄同名市集。

## 選用獨立版 Ambition 技能

外掛已提供 `@Ambition`。若還需要獨立的 `$ambition` 指令，可在 macOS 或 Linux 的本機儲存庫根目錄執行下列指令。若目標技能目錄已存在，指令會停止以保留原檔。

```sh
dest="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$dest" && mkdir "$dest/ambition" && cp skills/ambition/SKILL.md "$dest/ambition/"
```

## 貢獻者檢查

使用 Python 3.10 以上版本與 Codex CLI，在儲存庫根目錄執行 `python3 -B tests/check.py`，以暫時環境測試所有外掛的安裝、封裝和本機行為。模型輸出品質請另用範例對話評估。
