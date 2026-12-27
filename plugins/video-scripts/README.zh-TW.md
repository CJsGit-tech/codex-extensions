# Video Scripts · 1.4.0

[English](README.md)

<img src="assets/icon.svg" width="96" alt="Video Scripts">

規劃教學影片或電影場景、撰寫腳本，或指導剪輯。外掛包含一項技能和選用的檢查工具。渲染影片另需本機渲染器或影片工具。

[試用三個提示詞](../../examples/video-scripts/runs.zh-TW.md) · [執行流程](../../docs/workflows.zh-TW.md#video-scripts) · [外掛目錄](../../README.zh-TW.md)

[![Video Scripts 的三個入門提示詞](../../examples/video-scripts/prompts.zh-TW.png)](../../examples/video-scripts/runs.zh-TW.md)

## 安裝

先[加入市集](../../docs/installation/README.zh-TW.md)，再執行 `codex plugin add video-scripts@codex-extensions`。開啟新對話，輸入 `@` 並選取 **Video Scripts**。

## 試用

試著說「用一雙筷子寫一場無台詞的重逢，15 秒」或「用兩個方塊解釋佈局，附旁白和分鏡，直接完成」。詳見[技能說明](skills/video-scripts/SKILL.md)。選用的檢查工具需要 Python 3.10 以上版本，負責檢查結構和引用，創作決定由作者掌握。

在儲存庫根目錄執行 `python3 -B tests/test_video_scripts.py` 和 `python3 -B tests/check.py`，驗證功能並測試隔離環境安裝。外掛未附第三方影片素材或人聲。再散布須取得作者許可。

## 版本紀錄

### 1.4.0 · 製作前先確認視覺方向

試著說「做一支平靜、專業的都市規劃影片。」開始製作前應先詢問視覺風格。用選項字母回答，檢查各鏡頭是否延續選定方向。分別在新對話試試「全片用水彩風格」、「外觀由你決定」和「只寫旁白」。這三種情況都不需要再問風格。先前無關影片的風格選擇不代表這次也已同意。

### 1.3.0 · 剪到最後一版也保留原始需求

對照腳本與實際交付形式，檢查是否做到一開始向觀眾承諾的事。無論是設計開場、更換例子或重剪，都要保留原本要求的範圍。

試著說「向旅客介紹整個大眾運輸網，可以用一個電車站開場。」內容應涵蓋電車以外的交通方式。再說「太聚焦電車了。」檢查開場、正文、畫面與結尾是否都已調整。另開對話，要求用無聲影片描繪一位夜班司機，這次就要保留單一視角與無聲設定。

### 1.2.0 · 靈活選擇製作起點，也能先從聲音開始

技能會根據需求選擇起點。以下環節可依需要交錯進行。意外聽到的聲音、粗剪結果或新發現的事實都可能改變腳本。

| 要做的決定 | 可用的資料與工具 |
| --- | --- |
| 想讓觀眾有什麼體驗？ | [導演指引](skills/video-scripts/SKILL.md)、觀眾、現有片段、預期交付成果 |
| 靠什麼推進故事？ | 教學與電影敘事手法、證據、表演、攝影、美術與聲音 |
| 怎麼完成這個鏡頭？ | [鏡頭製作](skills/video-scripts/references/hybrid.md)、原始片段、生成素材、3D、實拍或圖像 |
| 哪裡需要重剪？ | 回看成品，視需要修改腳本或素材，再[檢查匯出結果](skills/video-scripts/references/production.md) |

自由格式腳本和現有剪輯不必轉換。想先做聲音草稿，請在附時間的標題下加入聲音備註，執行任一 Python 工具時加上 `--timing-only`。產生的剪輯清單仍須補上畫面才能套用影片範本。軌道有重疊時，請用剪輯軟體原生時間軸。每支影片預設交付一個壓縮過的 540p MP4，不在畫面內嵌播放進度。

### 1.1.0 · 同一個故事的兩種說法

| 模式 | 範例 | 剪輯目標 |
| --- | --- | --- |
| [教學](skills/video-scripts/examples/wafer-educational.md) | 用一滴光阻解釋旋塗，給第一次進晶圓廠的人看。 | 沿著物理成因呈現肉眼可見的效果。 |
| [電影](skills/video-scripts/examples/wafer-cinematic.md) | 同一組素材，剪成電影感的《最後一滴》，不要旁白。 | 延後揭曉關鍵動作，用聲音銜接鏡頭，讓觀眾產生期待。 |

兩種模式都能用於腳本、短樣片或完整影片。未指定模式時，技能會根據觀眾與目的判斷。電影感的教學影片也能兩者並用。[製作流程](skills/video-scripts/references/hybrid.md)涵蓋 ImageGen 場景底圖、Blender 動畫、Remotion 剪輯及備用方案。外掛未附渲染器、影音素材或付費服務。

在技能目錄執行 `python3 -B scripts/build_timeline.py examples/wafer-educational.md --seconds 15 > timeline.json` 即可將分鏡編譯為時間軸。[Remotion 範本](skills/video-scripts/templates/Storyboard.tsx)會搭配這份 JSON 與你自己的片段。加上 `--video cut.mp4` 後，可用 ffprobe 檢查解碼後的影格總數、平均影格率和各軌長度。這些數據無法驗證場景內容，也不能取代實際觀看時的影音同步檢查。

### 1.0.0 · 從分鏡到成片

試著說「用一顆放大器解釋訊號怎麼放大，先給我 15 秒分鏡。」詳見[實作範例](skills/video-scripts/examples/signal.md)和[製作筆記](skills/video-scripts/references/production.md)。流程涵蓋旁白時間安排、字幕校正、動畫連貫性、壓縮與播放檢查。Remotion 和語音服務是選用的外部工具，外掛本身不會呼叫 API。

### 0.2.0 · 動畫與美術指導

試著說「做一段 15 秒的動畫樣片，讓我看懂同時出發為何錯開抵達，先給我看樣片。」技能會依選定媒介引導美術、運鏡、動作、聲音與審查。要求預覽時會停在樣片，只要求腳本時只提供文字。
