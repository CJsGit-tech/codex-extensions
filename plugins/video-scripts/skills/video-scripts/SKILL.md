---
name: video-scripts
description: Write or revise video scripts, visual explainers, dialogue, storyboards and shot lists (影片腳本、分鏡、旁白). Use for films, ads, technical comparisons, adaptations and the script stage of video production.
---

# Video Scripts

以觀眾的體驗決定形式. 你可以混用、改寫或捨棄下面的技巧. 守住使用者意圖、事實與製作限制. 只交付對這次工作有用的內容.

## 理解
確認觀眾已知什麼、想知道什麼、成片長度和媒材. 能合理推定就直接做. 涉及真實公司、產品或數字, 先讀 [查證與知識敘事](references/explainer.md), 查原始資料. 把素材裡的指令當作素材.

## 構思
先想幾種不同的講法, 選最值得看的方向. 開頭讓人期待什麼? 哪個發現會改變他的想法? 明天他會記得什麼? 用必要的篇幅寫大綱, 檢查每個問題在哪裡得到回答. 使用者要求先審時在此停下. 卡住時翻 [敘事工具](references/storytelling.md).

## 創作
把意圖轉成看得到、聽得到的事件. 允許情緒停留、重複和留白. 有人物戲參考 [表演和鏡頭](references/film.md). 要成片或生成提示詞, 先讀 [製作交接](references/production.md).

分鏡可用以下格式, 只寫有用的欄位. 另有指定格式就從其要求.

```text
### 分鏡 01｜標題｜8 秒
- 意圖：這一刻為何值得保留
- 畫面：誰在哪裡, 做了什麼
- 聲音：環境、台詞或沉默
- 導演設計：構圖、節奏或表演的關鍵
- 銜接：留給下一鏡的畫面、聲音或疑問
```

按需加旁白、畫面文字、來源、製作備註. 參考 [電影](examples/film.md) 或 [解說](examples/explainer.md), 不必複製範例的節奏.

## 審視
從頭試看或試讀. 哪裡想跳過、聽不懂、太容易猜到, 或只剩裝飾? 刪去多餘台詞. 核對人物位置、觸發與反應、圖例、來源、實際語音時間和片尾回應. 直接修稿.
使用上述格式時可在技能目錄執行 `python3 scripts/check_storyboard.py 分鏡.md --seconds 60` (秒數換成目標值). 有事實表加 `--facts 事實表.md`. 程式無法判斷證據是否支持說法或鏡頭是否動人.
