# Codex Extensions

[English](README.md) · [安裝指南](docs/installation/README.zh-TW.md) · [21 個範例](examples/README.zh-TW.md) · [七個外掛的執行流程](docs/workflows.zh-TW.md)

每個外掛都能獨立使用。從下表挑選想完成的任務，點「範例」看實際輸出，或點「流程」查看 Codex 何時會等你回覆。

## 試用一個指令

安裝後開啟新對話，輸入 `@` 並選取外掛。點下圖進入 Diagram Studio 的範例頁，複製其中一段提示詞，貼到對話中送出。

[![Diagram Studio 的三個入門指令](examples/diagram-studio/prompts.zh-TW.png)](examples/diagram-studio/runs.zh-TW.md)

## 選擇外掛

| 外掛 | 能做什麼 | 使用需求 | 說明 |
| --- | --- | --- | --- |
| [Ambition](plugins/ambition/README.zh-TW.md) · 0.4.0 | 一次釐清一個問題，檢查假設和可用工具，再整理成可重複使用的提示詞。 | 支援外掛的 Codex | [範例](examples/ambition/runs.zh-TW.md) · [流程](docs/workflows.zh-TW.md#ambition) |
| [DeepResearch](plugins/deep-research/README.zh-TW.md) · 2.4.0 | 追查證據、畫出關係圖，比較不同版本的研究結論。 | Python 3.10+，匯出 PDF 另需 Chrome 和 Playwright | [範例](examples/deep-research/runs.zh-TW.md) · [流程](docs/workflows.zh-TW.md#deepresearch) |
| [Design Studio](plugins/design-studio/README.zh-TW.md) · 0.10.0 | 將逐頁設計敘事寫入 Markdown，連結線框圖、探索風格並為儀表板選圖。 | 選用工具需 Python 3.9+ | [範例](examples/design-studio/runs.zh-TW.md) · [流程](docs/workflows.zh-TW.md#design-studio) |
| [Diagram Studio](plugins/diagram-studio/README.zh-TW.md) · 0.7.0 | 預覽 Mermaid，編輯模組 I/O、連線及字型，匯出 PNG 或 JPG。 | 支援 MCP Apps 的 Codex 桌面版、Python 3 | [範例](examples/diagram-studio/runs.zh-TW.md) · [流程](docs/workflows.zh-TW.md#diagram-studio) |
| [ImageGen Studio](plugins/imagegen-studio/README.zh-TW.md) · 0.1.0 | 探索造型、修改參考圖，製作 Blender 建模用的三視圖。 | 內建圖片生成工具 | [範例](examples/imagegen-studio/runs.zh-TW.md) · [流程](docs/workflows.zh-TW.md#imagegen-studio) |
| [Task Progress](plugins/task-progress/README.zh-TW.md) · 0.7.2 | 在 Codex 側欄追蹤進度和檢查結果，無須另開本機 HTTP 服務。 | macOS、Codex 桌面版和 Python 3.10+ | [範例](examples/task-progress/runs.zh-TW.md) · [流程](docs/workflows.zh-TW.md#task-progress) |
| [Video Scripts](plugins/video-scripts/README.zh-TW.md) · 1.4.0 | 從企劃、旁白和分鏡一路規劃到教學影片或劇情短片。 | 選用工具需 Python 3.10+ | [範例](examples/video-scripts/runs.zh-TW.md) · [流程](docs/workflows.zh-TW.md#video-scripts) |

## 在 Codex 桌面版安裝

1. 在使用 Codex 的電腦上確認已安裝 Git 和 Codex CLI。開啟終端機，在任意目錄執行一次下列指令，加入公開市集。無須自行複製儲存庫。

   ```sh
   codex plugin marketplace add https://github.com/CJsGit-tech/codex-extensions.git
   ```

2. **完全退出再重新開啟 Codex 桌面程式即可，無須重新啟動電腦。** 在 macOS 可按 ⌘Q 退出。重開後進入 **Plugins**，在來源選單選擇 **Codex Extensions**，再對想用的外掛按 **Install**。
3. 若要在 macOS 自動追蹤 Task Progress，請先確認已安裝 Python 3.10 以上版本。閱讀 [Hook 程式](plugins/task-progress/hook.py) 和 [本機 MCP 伺服器](plugins/task-progress/server.py)，確認信任後再到 **Settings → Hooks** 授權。
4. 開啟新對話，輸入 `@`，選取上表已安裝的外掛。

[安裝、更新與疑難排解](docs/installation/README.zh-TW.md) · [獨立版 Ambition 技能](skills/ambition/README.zh-TW.md) · [參與貢獻](CONTRIBUTING.zh-TW.md) · [發布指南](docs/publishing/README.zh-TW.md)

## 授權

這是獨立維護的外掛集合，各外掛分別適用自己的授權條款。Task Progress 採用 [MIT 授權](plugins/task-progress/LICENSE)。
