# 三國音樂工作室 — Codex 版

原始碼版本 1.12.0。倉庫舊版 ZIP 與市場原始碼分開管理。

## 1.12.0 多音軌聲音設計

長片、MV 與 Shorts 均先做[聲音設計決策](skills/yt-focus-music-pipeline/references/sound-design.md)，支援 Sound 環境音、動作音效、獨立音軌和同響度 A/B 驗收。保留核准音樂、角色聲線與原片；純音樂預設不加干擾聲音。

## 1.11.0 故事篇與音樂篇

從[直式短片](skills/three-kingdoms-music-shorts/SKILL.md)開始。故事篇 A 可用[貓咪生活小喜劇](skills/three-kingdoms-music-shorts/references/cat-comedy.md)，保留自然玩耍的意外與反應。音樂篇 B 以完整樂句為主。分別選段、試框和驗收，依指定支數提供[分鏡紀錄](skills/three-kingdoms-music-shorts/templates/shorts-plan.md)。只改 A 時保留 B 和原試剪。

## 1.10.0 新曲與候選

新音樂預設使用 Google Flow Music 的最新正式 Lyria，最低為 Lyria 4。每批先查官方資訊，每首送出前核對選項，篩選前再查回傳結果。無法核實時暫停，保留歷史錄音。試作、補曲、人聲與新短片配樂也適用。詳見[查核方式與指令](skills/yt-focus-music-pipeline/references/lyria.md)。外掛不代管帳戶、不自動偵測版本或送出生成。

## 1.9.0 製作流程

- 先確認代表曲和風格，再依[授權範圍](CODEX.md#review-scope-for-long-form-instrumental-projects)選逐首、章節或成片審閱。預設建議成片審閱。
- 使用[實聽和修剪流程](skills/three-kingdoms-music-review/SKILL.md)記錄聽感、主題和剪點。保留原始 WAV。模型能力以當次實際音訊輸入為準。
- 長片完成後主動提出[兩個直式短片方案](skills/three-kingdoms-music-shorts/SKILL.md)，選一、兩案或略過。可用多貓互動與自然速度。另附解碼檢查工具。
- [發布核對表](skills/yt-publish-strategy/templates/paired-release.md)分開記錄兩片。台北時間 00:00／07:00 僅供確認。發布、連結與留言各依授權執行。

三國主題音樂的企劃、純器樂提示詞、角色人聲單曲、候選審查、章節拼接、封面與 YouTube 發布策略。保存人工核准與來源紀錄；內附上游 2026-09-30 的歷史研究資料，實際使用前查核最新政策。

## 技能

- `music3-instrumental-prompts`
- `three-kingdoms-focus-music`
- `audio-reactive-waveform`
- `three-kingdoms-music-review`
- `three-kingdoms-music-shorts`
- `three-kingdoms-video-project`
- `three-kingdoms-vocal-single`
- `yt-focus-music-pipeline`
- `yt-publish-strategy`

## 使用

在 Codex 外掛介面選取「三國音樂工作室」後，直接描述需求。技能可自然觸發；若環境有同名全域技能，從此外掛進入可確保使用移植版本。

本資料夾是單一 Agent Plugins 1.0 套件，另含 `.codex-plugin/plugin.json` 供 Codex 相容使用。本機 CLI 請依[Git 市場安裝說明](https://github.com/travisebill/minimax-plugins/tree/main/codex)安裝，核對目前啟用版本。

整體流程入口為 `yt-focus-music-pipeline`。範例：「規劃一支三國主題讀書音樂影片，先整理規格，再完成提示詞審查。」

技術量測需要 Python 3.11 以上、ffmpeg 與 ffprobe；部分 MiniMax 提示詞流程另需已安裝的 `music-caption-rewriter`。本外掛提供工作流程與量測脚本；音樂、圖片、影片生成及發布，使用 Codex 當次可用工具與經授權的服務。

## 來源

移植自 [travisebill/minimax-plugins](https://github.com/travisebill/minimax-plugins)，commit `0d74e7638bcb04bf589ed9b5e37e78efda3ec00c`。檔案對照與 SHA-256 見 `UPSTREAM.json`。保留上游作者與素材，未重新宣告授權；上游 README 記載部分素材授權仍待確認。本次為私人本機移植，未公開發布。
