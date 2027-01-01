# Design Studio · 1.0.0

[English](README.md)

從空白畫布或既有作品出發，探索美術方向、製作原型、審查並改善數位體驗。請使用支援外掛的 Codex。若要使用本機專案檢查與文件更新功能，需要 Python 3.9 以上版本及其標準函式庫。外掛未附掛鉤、MCP 伺服器或憑證。

[試用三個提示詞](../../examples/design-studio/runs.zh-TW.md) · [執行流程](../../docs/workflows.zh-TW.md#design-studio) · [外掛目錄](../../README.zh-TW.md)

[![Design Studio 的三個入門提示詞](../../examples/design-studio/prompts.zh-TW.png)](../../examples/design-studio/runs.zh-TW.md)

## 安裝

先[加入 Codex Extensions 市集](../../docs/installation/README.zh-TW.md)，只需一次。再執行以下指令。

```sh
codex plugin add design-studio@codex-extensions
```

開啟新對話，輸入 `@` 並選取 **Design Studio**。若要移除，請執行 `codex plugin remove design-studio@codex-extensions`。

## 單獨產出設計敘事

> @Design Studio narrative 請描述寵物旅行 App 的海灘地圖與狗狗資料頁。

這個指令只產出 [00 設計敘事初稿（Design Narrative）](skills/design-studio/NARRATIVE.md)。Design Studio 會寫入可編輯的 `design/00-design-narrative.md`，若專案已有敘事檔則沿用原路徑。每頁都有固定編號（例如 `P01`），分三段描述**視覺方向**、**版面構想**與**互動方式**。尚無線框圖的頁面會標記為「待製作」。

## 接續完整設計提案

> 請為寵物旅行 App 製作完整設計提案。

1. Design Studio 會先請 GPT-6.3 Astra 以高推理強度研究實際案例，接著交付必備的 **00** 敘事檔，讓你在線框繪製前確認構想。
2. 確認後，線框圖沿用相同頁面編號，並與敘事互相連結。任一方變動時，會核對受影響的頁面。完整提案的 **01 創意方向（Creative Directions）** 通常提供三個視覺方案、取捨與建議。
3. 確認 **00** 後，仍需另行選定 **01** 的風格。明確回覆「就用 C」後，才繼續製作 **02 使用者流程**、**03 體驗分鏡**與 **04 設計系統**。實際開發 App 需另外授權。

想聚焦審查某個元件，可以說「檢查篩選選單展開前後的對齊、留白和選取狀態，先不要修改。」商業智慧（BI）分析可問「比較各店營收排名和成長貢獻，應該怎麼選圖？」審查（Review）與驗證（Verify）只讀取資料。產品修改經核准後，代理可更新相關設計文件與決策紀錄。實驗草稿請分開存放。

## 完成前的視覺對齊檢查

宣告畫面完成前，必須[檢查最新畫面](skills/design-studio/REVIEW.md#optical-alignment)，說明檢查範圍、觀察結果及「通過、待修、待驗」狀態。只有通過才能宣告視覺設計完成。純文字初稿可先交付，視覺對齊留待有畫面時驗證。`inspect` 只列出檢查要求，實際判讀由代理執行。

## 從儲存庫根目錄驗證

```sh
python3 -B -m unittest discover -s tests/design-studio
python3 -B plugins/design-studio/skills/design-studio/scripts/studio.py inspect plugins/design-studio --brief '找一些海岸生活的靈感'
```

預期測試通過，建議階段為 Explore。工具會讀取指定目錄並顯示本機路徑，請勿在需求描述中加入敏感資訊。同步工具需要明確的計畫與 `--apply` 參數才會寫入，請先檢查計畫和目標。階段建議由規則推估。風格核准由代理依指令遵守，沒有檔案鎖或背景服務強制執行。

## 版本與條款

- 1.0.0 — 將 0.10.0 的設計指南定為正式版，工作流程與工具維持不變。
- 0.10.0 — 從產業情境探索[視覺與排版](skills/design-studio/CREATIVE.md#visual-judgment)，檢視[介面文案](skills/design-studio/INTERACTION.md#words-in-context)與[資料導覽](skills/design-studio/DATA-NAVIGATION.md)。試試「檢視工程師如何篩選失敗記錄、定位問題，再返回原本的選取位置。」
- 0.9.1 — 宣告視覺設計完成前，必須檢查最新畫面的視覺對齊。可以說「請用原尺寸檢查這兩個按鈕，指出偏移的位置。」
- 0.9.0 — 新增 `@Design Studio narrative`，頁面設計一律先交付 Markdown 敘事初稿。
- 0.8.0 — 即使需求未提及，也會為關鍵操作考量[互動模式](skills/design-studio/INTERACTION.md)與[動態效果](skills/design-studio/MOTION.md)。可以說「幫我設計手機上的自選清單。」檢查操作結果是否清楚、失敗時能否恢復，以及轉場是否適合任務。
- 0.7.0 — 繪製線框圖前先研究，從整頁與元件兩個層級檢視視覺效果，並加入 [BI 圖表選擇](skills/design-studio/VISUALIZATION.md)。保留風格核准步驟。[原始碼與說明](skills/design-studio/SKILL.md) · [測試](../../tests/design-studio/test_signoff.py)。未另附再散布授權。
