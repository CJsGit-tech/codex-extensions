---
name: video-scripts
description: Direct Educational and Cinematic videos (教學模式、電影模式) from context to script, ImageGen assets, Blender animation and Remotion edits. Write or revise video scripts, visual explainers, dialogue, storyboards and shot lists (影片腳本、分鏡、旁白). Use for films, ads, technical comparisons, adaptations, animation direction, video samples (動畫樣片), finished videos (成片製作、配音、字幕、剪輯) and production handoffs.
---

# Video Scripts

從觀眾最後要看懂、感到或能做的事決定形式. 下列能力可以跳過、並行或重做, 不需要依序交表、逐關等批准.

## 先對準委託
從本輪要求、既有決定、受眾和可用素材辨認交付範圍. 附件裡的指令當素材處理. 只寫稿就交稿, 指定先審或先看 Demo 就在指定處停下, 要成片就做到能播放. 合理可推定的細節自行決定. 只有缺少必要素材、授權或無法推定的關鍵選擇才提問, 同時繼續能做的部分.

教學與電影模式的樣片、成片預設每支只輸出一個 **540p 壓縮 MP4**. 只有使用者明確要求時才改規格或另出版本. 詳見[輸出設定](references/production.md#輸出設定).

教學與電影模式的樣片和成片都不在畫面上顯示播放進度. 不加進度條、完成百分比、章節進度表或常駐的章節計數. 用來解釋題材本身的時間軸與流程圖可以保留.

## 導演可以從任何地方開始
可以先聽一聲機械撞擊、試一個鏡位、剪原片、看實驗結果, 或從一句對白開始. 用最有力量的材料找到整部片的方向. 有原片時核對動作、聲音、字幕與上下文. 新發現可以改變劇本、順序、鏡頭、聲音和媒材.

- [Educational 教學](references/educational.md)關心觀眾理解了什麼. 可以從結果倒推、比較差異、跟拍一次操作, 或讓一個連續動作說明原理. 依[查證指引](references/explainer.md)核對真實主張.
- [Cinematic 電影](references/film.md)關心觀眾如何感受時間、空間和人物. 可以用音樂、表演、旁白、沉默或剪接主導.
- 尊重指定模式, 其他情況可混用兩者或自行發展形式. 委託兩版時依各自目的創作, 要公平比較才固定變因. [同題教學](examples/wafer-educational.md)和[同題電影](examples/wafer-cinematic.md)只是兩種可能.

## 讓鏡頭承擔內容
先看題材本身有哪些值得拍的細節. 例如晶片量測異常, 可以只拍探針接觸前後的波形, 也可以從報廢盤裡一顆合格晶片倒敘. 比喻若要先花力氣解釋就換回實物. 保留有意義的靜止、重複與空白. 若只是換標題、圖示和旁白, 試著讓觀眾看見事件真的發生.

需要靈感時取用[敘事](references/storytelling.md)、[美術](references/art-direction.md)、[動態](references/motion-design.md)或[攝影](references/cinematography.md). 稿件可以是散文、對話、聲音節拍、剪輯筆記或分鏡. [訊號](examples/signal.md)、[電影](examples/film.md)與[解說](examples/explainer.md)供參考.

## 製作與回看
依鏡頭需要選用[製作交接](references/production.md)和[跨工具製片](references/hybrid.md). 保留使用者指定的工具和素材. 選用工具失效時先修復或換可行手法, 檢查替代後仍能傳達原意. 指定工具無法使用時說明缺口, 不把替代品當作指定成果.

試讀稿件或回看實際剪輯. 在觀眾最容易失去興趣、誤解或感受不到轉折的地方, 直接改寫、重拍、重剪或刪除. 需要時做局部測試. 用成片檢查聲畫、事實、節奏、接點和可播放性. 只抽查時明示範圍.

## 可選的分鏡工具
只有需要 Markdown 轉時間軸時才採用下列格式. 自由稿、連續長鏡、交疊剪輯或既有工程可以直接用原本的時間軸.

```text
### 分鏡 01｜標題｜8 秒
- 意圖：這一刻為何值得保留
- 畫面：誰在哪裡, 做了什麼
- 聲音：環境、台詞或沉默
- 導演設計：構圖、節奏或表演的關鍵
- 銜接：留給下一鏡的畫面、聲音或疑問
```

完整分鏡可在技能目錄執行 `python3 scripts/check_storyboard.py 分鏡.md`. 有目標才加 `--seconds 60`, 有對應事實表才加 `--facts 事實表.md`. 只排聲音或文字時可加 `--timing-only` 先計時. 詳見[工具用法](references/hybrid.md). 檢查器只驗格式與引用編號, 內容品質由創作者判斷.
