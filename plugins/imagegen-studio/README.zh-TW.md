# ImageGen Studio · 0.1.0

[English](README.md)

使用內建影像工具探索視覺方向、修改參考圖，或準備建模參考圖。此獨立技能可搭配系統的 imagegen 技能使用。

[試用三個提示詞](../../examples/imagegen-studio/runs.zh-TW.md) · [執行流程](../../docs/workflows.zh-TW.md#imagegen-studio) · [外掛目錄](../../README.zh-TW.md)

[![ImageGen Studio 的三個入門提示詞](../../examples/imagegen-studio/prompts.zh-TW.png)](../../examples/imagegen-studio/runs.zh-TW.md)

## 安裝

先[加入市集](../../docs/installation/README.zh-TW.md)，再執行 `codex plugin add imagegen-studio@codex-extensions`。開啟新對話，輸入 `@` 並選取 **ImageGen Studio**。若要移除，請執行 `codex plugin remove imagegen-studio@codex-extensions`。

請使用支援外掛的 Codex。生成圖片會使用所在平台的影像工具，受該平台用量限制。研究參考資料時可能搜尋公開網頁。你提供的圖片會送到平台工具處理。外掛未附伺服器、掛鉤、憑證或 API 用戶端。能否選擇模型取決於平台。

## 試用

> 只給我三種海洋探測機設計提示詞，造型要不同。

這一步應只回傳三段提示詞，不會生成圖片。三種造型可以是雙翼能折疊的魟魚、隨波漂流的球形感測器，以及六足海床步行機。

> 把第二款畫成一張 Blender 建模參考圖，正、側、背面等比例，探測器分開畫。

預期得到一張視角對齊的三視圖，感測器另畫在一旁。描圖前請檢查輪廓和連接位置。生成的各視圖可能有差異，也不能用來確認實際尺寸。

> 保留球形輪廓和鏡頭位置，只把外殼換成霧面陶瓷。

應沿用上一張圖，只修改指定部位。請比較修改前後的輪廓與鏡頭位置。

## 版本與條款

0.1.0 新增創意（Creative）、參考（Reference）、精準（Precision）三種模式與視覺檢查。詳見[技能說明](skills/imagegen-studio/SKILL.md)。從儲存庫根目錄執行 `python3 -B tests/check.py` 可檢查封裝與隔離環境安裝。請另行試用上述提示詞，檢視實際生成效果。指令與圖示均為原創，未另附再散布授權。
