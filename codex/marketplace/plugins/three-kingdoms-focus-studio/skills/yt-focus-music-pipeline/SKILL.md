---
name: yt-focus-music-pipeline
description: >-
  新曲使用最新正式 Lyria，核對送出與回傳模型。統籌三國志 YouTube 專注音樂影片與音樂發布流程的單一入口。當使用者想做長時間專注音樂、
  角色人聲單曲 MV、專輯曲目，或需要從構思走到「已核准的音樂 prompt + 封面 + 章節圖 +
  循環影片 + 可上架文案」整套發布包時使用。支援聽審剪輯、成片審閱和長片衍生 Shorts，負責分流到專門 skill、擋下必須人工確認的
  閘門、並管理 skill 之間的交接契約。若使用者只想要單一步驟（例如只寫 prompt、只做審查），
  直接呼叫對應 skill 即可，不必走本流程。
---

# 三國志專注音樂影片 — 流程協調層

新音樂預設最新正式 Lyria（最低 Lyria 4）。先讀[版本與候選查核](references/lyria.md)，逐首執行送出前及候選檢查。無法驗證時暫停，保留既有錄音。

Read [Codex runtime guidance](../../CODEX.md) before using this skill. Resolve bundled skills and resources relative to this installed package.

每次建立音樂影片、MV 或 Shorts 的企劃，讀[多音軌聲音設計](references/sound-design.md)，記錄環境音、音效、音樂、旁白的使用或省略理由；既有 Lyria 音樂與審閱閘門維持不變。


本 skill **不重做**底下專門 skill 的工作。它只做三件事：

1. **分流** — 判斷這次要做哪一條路徑。
2. **擋閘門** — 認出哪些節點必須由使用者明確確認，不能由代理自行跨越。
3. **管交接** — 定義 skill 之間要傳什麼、怎麼命名、狀態怎麼記。

依製作需求讀取下列套件內 skill。

| Skill | 目錄 | 職責 |
|---|---|---|
| `three-kingdoms-focus-music` | `skills/three-kingdoms-focus-music/` | 發布類型分類、長時混音結構、封面圖、15 秒循環影片、發布包、QC |
| `three-kingdoms-video-project` | `skills/three-kingdoms-video-project/` | 角色導向的專案包、規格閘門、master prompt、候選審查、章節音訊拼接、兩階段封面 |
| `music3-instrumental-prompts` | `skills/music3-instrumental-prompts/` | 純器樂 Music 3.0 Structured Caption 撰寫（templates/ + references/） |
| `three-kingdoms-music-review` | `skills/three-kingdoms-music-review/` | prompt 與音檔的審查 QA，附 `scripts/measure_audio.py` |
| `three-kingdoms-music-shorts` | `skills/three-kingdoms-music-shorts/` | 貓咪生活小喜劇、音樂欣賞、直式動畫與成片驗收 |
| `three-kingdoms-vocal-single` | `skills/three-kingdoms-vocal-single/` | 角色人聲單曲、歌詞與發音鎖、分鏡圖、YouTube Short 分支 |
| `audio-reactive-waveform` | `skills/audio-reactive-waveform/` | 用小型頻譜資料在成片渲染時疊加波形，也支援剪輯器用的透明素材 |
| `yt-publish-strategy` | `skills/yt-publish-strategy/` | **YouTube 發布策略**：標題與關鍵字選詞、說明結構、hashtag 使用、AI 揭露義務、YPP 變現合規、競爭者基準 |

讀取這些檔案時以套件內的相對路徑為準，不要假設它們存在於 `~/.agents/skills/` 或 `~/.codex/skills/`。

---

## MiniMax 執行層

本節只適用於已獲授權的 MiniMax 工作。圖像與影片可獨立選用 MCP，不能據此更換音樂供應商。

完整執行手冊（能力契約、參數表、坑 A–K、產出取回、閘門規則、直連 MCP、實測單價）：

> **讀 [references/design-mcp-execution.md](references/design-mcp-execution.md)** — 動手前先讀它。

### 選定 MiniMax 後的三條路由

| 情況 | 走哪條 | 結果 |
|---|---|---|
| 有 `minimax-design` MCP | **MCP 執行層**（首選） | 代理生成、取回、本地驗證、交付 |
| 只有 Hosted API key | Hosted API 路線 | 依 `music3-instrumental-prompts/references/api-contract.md` |
| 什麼都沒有 | 交付 prompt 文字 | **明說**這條路做不到長度控制與器樂保證 |

### 三個最容易錯譯的地方（全部實測過）

1. **`max_new_tokens` 不存在於 MCP。** 它只屬於 SGLang 開源權重路線。
   MCP 的時長**只能靠 prompt 內的分鐘級時間軸** —— 實測不寫時間軸得 59.9 秒、
   寫 `0:00 … 3:50` 得 188 秒。
2. **器樂控制閥是 `params.mode: "instrumental"`，不是 `lyrics`。**
   實測 `lyrics` 欄位五種寫法（含留空控制組）**全部**帶無字人聲；
   `mode: "instrumental"` + 不送 `lyrics` + 正向描述 → 18/18 乾淨。
3. **`audio: false` 不保證無聲。** 實測兩次都產出 AAC 軌 → 產出後必須剝除並驗證。

### 代理仍然要自己驗收的兩件事

- **循環影片接縫**：`first-last-frame` 把首末幀綁成同一張圖**不保證**無縫
  （實測繞回差異 1.6949 > 片內最大自然轉場 0.9067）。
  必須量測，並在需要時用本地交叉溶解修掉。
- **圖像尺寸**：`resolution: "1k"` + `16:9` 實得 **1672×941**（不是 1920×1080），
  `2k` 得 2560×1440。要標準尺寸就在本地正規化。

### 授權邊界

MCP 執行層**不取消**任何閘門。創意核准 ≠ 供應商執行授權；
付費呼叫前要先向使用者說明**金額**（`confirm_cost` 不可代理自行核准）；
`deliver`、上傳、外部寫入都要先取得同意。

---

## 分流

先查目前授權、使用者最新指示與已採用版本。依 [共用審閱模式](../../CODEX.md#review-scope-for-long-form-instrumental-projects) 執行 A 逐首、B 章節或 C 成片審閱。模式與下列製作路徑分開記錄。預設先逐首確認代表曲，曲目與風格定案後建議切換為 C；使用者已明確選定此預設且委託整片時沿用。只在委託範圍內代選和製作。

先讀使用者的第一句話，再決定路徑。**不要**在需求已經夠具體時硬跑一輪問卷。

### 路徑 A — 長時專注音樂影片（純器樂，預設路徑）

觸發：長時間專注 / 讀書 / 工作 BGM、YouTube 發布、循環封面影片、專輯式長時混音。

**主導 skill：`three-kingdoms-focus-music`**

```
需求分流
  → 發布類型分類（focus-music STEP 1）
  → 專案規格閘門「確認規格」（video-project 的規格閘門）
  → 依最新正式 Lyria 的實際介面撰寫音樂提示
  → three-kingdoms-music-review 審查確切最終 payload，保存版本化報告
  → 核實執行授權、預算、設定與候選數，通過 before 後生成，通過 candidate 後篩選
  → 音檔來源驗證，再依聽審流程分開記錄量測、實聽與銜接，必要時另存剪輯版並複聽
  → 依模式記錄候選推薦、授權代選或使用者核准
  → 章節拼接：video-project 的 chapter audio assembly
  → 封面圖兩階段：無文字母版 → 有標題成品（依審閱模式分別保留確認或代選紀錄）
  → 15 秒循環影片：MiniMax-H3，以已核准封面為首幀；產出後剝音軌 + 量測循環接縫
  → 整片合成：按 video-project 的 Full-length video production，需要波形時使用頻譜資料串流疊加
  → 依需求評估故事篇 A 與音樂篇 B，使用者可略過、選一或兩案
  → 分別準備長短片發布文案 + 置頂留言草稿 + 歸檔紀錄
  → 交付前 QC
```

### 路徑 B — 角色人聲單曲 MV

觸發：角色歌、有人聲、有歌詞、人聲單曲 YouTube Short 或三分鐘完整 MV。

**主導 skill：`three-kingdoms-vocal-single`**

```
需求分流
  → 領域邊界確認（vocal-single §Domain boundaries）
  → 規格與核准閘門
  → 歌詞 + 虛構演唱音色指引 + 發音與韻律鎖
  → 依最新正式 Lyria 準備歌詞和編曲提示
  → 分鏡圖核准
  → 核對授權與模型後生成，查驗候選來源、實聽及選曲後製作字幕
  → 驗證
```

**不要**把路徑 B 混進路徑 A 的長時混音。一個 prompt 一個最終單位，不要把多首歌藏進同一次生成。

### 路徑 C — 續作或資產修訂

觸發：使用者提到既有的 project ID、slug、資產或狀態。

先檢查專案包現況再往下走。修訂時保留目前已核准或候選的版本，另開新版本，回到對應的核准閘門。

### 長片衍生宣傳 Shorts

純音樂長片的直式預告直接交給 [三國音樂直式短片](../three-kingdoms-music-shorts/SKILL.md)。可從已完成長片或現有試剪單獨開始。先查專案的角色、案例與片主偏好。故事篇 A 可用[貓咪生活小喜劇](../three-kingdoms-music-shorts/references/cat-comedy.md)，音樂篇 B 以完整樂句帶動畫面。依指定題材和支數提案，等選定方案、授權及費用確認再生成。逐支記錄曲首、剪入點和驗收結果。若只要求上架，直接走發布路徑。

### 路徑 D — 發布策略（標題、說明、關鍵字、變現合規）

觸發：使用者要上架影片、調整標題或說明、選關鍵字或 hashtag、確認 YPP／變現資格、
問「為什麼沒人看到我的片」、或提到搜尋排名與曝光。

**主導 skill：`yt-publish-strategy`**

```
需求分流
  → 先讀長短片發布核對表；以下長片規範不套用到直式故事短片
  → 讀 SKILL.md 的硬性規則 R1–R8（標題結構、片長、搜尋匹配句、創作筆記、hashtag、AI 揭露）
  → 標題選詞：references/title-keyword-strategy.md（實測競品數據 + 可套用範本）
  → 說明撰寫：templates/description-template.md（分層範本：搜尋匹配句 / 正文 / 創作筆記 / 章節 / hashtag）
  → 變現合規檢查：references/monetization-policy.md（YPP 門檻、inauthentic content、AI 揭露、Content ID、mid-roll）
  → 競品與失敗對照：references/channel-baseline.md（同策略失敗案例 + 成功案例做法）
  → 發布前檢查清單（SKILL.md 末段）
```

**路由 A/B/C 任一路徑在產出發布包時，都必須呼叫本路徑檢查標題與說明。**
不要在 A/B/C 裡自行發明標題格式或 hashtag 組合。

---


## 成片波形

成片需要波形時，在 FFmpeg 直接將頻譜 RGBA 幀疊入 MP4。保留母帶、精簡頻譜樣本、樣式及時間軸，供重製與檢驗。操作見 [成片波形合成](../audio-reactive-waveform/references/direct-compositing.md)。交付需求是獨立透明素材時，使用波形技能的 MOV 流程。

## 供應商選擇

新音樂預設 Google Flow Music。僅在使用者另行指定且專案允許時改走其他路線。

- **Google Flow Music 或另行授權的 Gemini API** 依[最新正式 Lyria 流程](references/lyria.md)執行。

- **MiniMax Design MCP**（已指定 MiniMax 時）— `generate_music:music-3.0`，`prompt` ≤ **2,000 字元**，
  器樂控制閥是 `params.mode: "instrumental"`（**不是** `lyrics`），**沒有任何時長參數**，
  長度只能靠 prompt 內的分鐘級時間軸。詳見 [MCP 執行層](references/design-mcp-execution.md)。
- **MiniMax Music 3.0 公開 API** — 公開 API 與網頁欄位使用 `model: music-3.0`，`prompt` 上限 **2,000 字元**，`lyrics` 分開送出，器樂控制閥是 `is_instrumental: true`。上限 5 分鐘。既有付費／Token Plan 用戶保留存取權（120 RPM）；**自 2026-08-20 起付費 Music Generation API 不再開放新用戶** — 不要把新用戶導去申請金鑰。

**絕對不要**把開源權重（`MiniMaxAI/MiniMax-Music3`）的 token 上限當成公開 API 的字元上限，兩者不同；
也**不要**把 SGLang 的 `max_new_tokens` 當成 MCP 或公開 API 的長度控制。詳情讀 `skills/music3-instrumental-prompts/references/api-contract.md`。

視覺供應商：**循環影片一律 MiniMax-H3**（預設 15 秒無縫循環），**封面圖 16:9**（YouTube 封面與縮圖），只有明確要求專輯平台作品時才用正方形。MCP 路線下，**圖像尺寸不會自動等於 1920×1080**（`1k` + `16:9` 實得 1672×941），交付前要本地正規化。

---

## 硬性閘門（不可自行跨越）

以下為逐項確認規則。B、C 模式下已明確委託的中間項目依共用審閱模式處理，未委託項目仍逐項確認。代理給建議不等於使用者核准。先核對既有紀錄；相同版本與範圍的核准直接沿用，不重複詢問。

1. **規格閘門 `確認規格`** — 動任何 prompt 或生成任何圖之前，先用繁體中文總結已定案的設計並取得此明確回應。
2. **`prompt 已確認`（音樂）** — 音樂 prompt 先經**確切 payload 審查**（不是概念描述），再取得核准。
   此回應已包含該供應商、設定與候選數的**立即生成授權**；明確授權「修訂後立即生成」時，
   完成修訂版本的審查即可執行，不必再問一次。
3. **封面 prompt 確認** — 產生封面圖之前必須先給出確切 prompt 讓使用者確認或修改。
4. **影片 prompt 確認** — 產生循環影片之前同樣必須先確認。
5. **候選選曲核准** — `agent-recommended` 不等於 `user-approved`。候選比較只能就實際評估過的維度排序。
6. **人工審查保留** — 使用者保留最終核准權。審查者的建議不得自動變更已選候選、核准 prompt、重新生成、置入或發布。
7. **貓咪在場** — 自 S02-P04 起**每支影片都要有貓**，這是頻道層面的硬規則，
   不是每支片各自決定的創意選項。規格閘門就要宣告分派：
   封面哪一隻、每張章節圖哪一隻、哪些留輪替庫；**長片封面和各章循環同一時刻最多 1 隻貓**（宣傳 Shorts 允許多貓同框互動），
   且貓**必須有動作**（甩尾／抬頭／伸懶腰／蹭柱子），不明顯但可觀察。
   11 隻貓全是**頻道永久資產**，各自鎖定外觀／性格／固定動作家族，
   **要改就升版、舊版保留**；花名冊在上一支發布包的 `character-assets/manifest.md`。
   詳見 `skills/three-kingdoms-video-project/SKILL.md` §The cat。

**創意核准 ≠ 供應商執行授權。** 兩者是分開的紀錄，不可互相代替。

另外，未被要求時不要主動生成人聲；未定義視覺方向時不要擅自擴張成完整發布包；超過 60 分鐘或明顯轉向戲劇化戰爭配樂前要先問。完整確認點清單見 `skills/three-kingdoms-focus-music/SKILL.md` §Confirmation Points — 本節不是窮舉。

---

## 交接契約

skill 之間靠檔案與命名交接，**不要靠對話記憶**。

### 檔案命名（照 `three-kingdoms-focus-music` §Audio naming and provenance）

- 來源候選：`<release-id>-<track-id>-candidate-<NN>-source.<actual-ext>`
- 章節混音：`<release-id>-chapter-<NN>-mix-v<NN>.<ext>`
- 完整發布：`<release-id>-full-mix-v<NN>.<ext>`

候選編號兩位數、不重用、不改寫供應商原始檔名與位元組 — 把供應商檔名記在 canonical ID 旁邊，不要取代它。**在對應核准閘門之前，檔名不可出現 `final` 或 `approved`。**

### 時長算術

時長綁定型的專注發布要先把總時長算出來。音樂總長不足指定時長時，**新增相容的音樂單位直到總長 ≥ 需求**，不要靠拉長或循環太短的素材硬湊。tail / crossfade 修補只用於小幅銜接，不是缺分鐘的主要解法。

### 時序

音樂生成 **Music 3.0 單次上限 5 分鐘**，這不改變專案的發布拓樸 — 60 分鐘的專注發布仍依計畫切成獨立 cue 再拼接。整片完整覆蓋過，才能宣稱全曲性質的結論。

### 審查交接

交給 `three-kingdoms-music-review` 時要附上：prompt 版本、專案／track／章節、anchor、來源路徑與 hash。審查只回建議與證據標籤（`measured` / `audio-model-observation` / `human-observation` / `prompt-intent` / `inference` / `not-assessed`）。

**沒有實際聆聽證明就是 `not-assessed`，永遠不等於通過。** MP3 路徑、播放器嵌入、波形、頻譜或 ffmpeg 報告本身都不構成語言模型的聽覺知覺。技術失敗可以和使用者的人工藝術選擇並存 — 記下修復義務，不要撤銷使用者的選擇。

---

## 上線後的封存與暫存清理

發布包交出去之後，工作目錄裡會剩下一批「已經沒有用途」的東西。清理有兩條規則，
**順序不能顛倒**。

### 規則一：先記錄，再刪除

把「確定要移除」的來源副本的 sha256 寫成一份清單，放進發布包：

```json
{
  "purpose": "工作目錄的來源副本已封存。發布包內的這些檔案改以本清單的 sha256 驗證。",
  "archived_at": "YYYY-MM-DD",
  "algorithm": "sha256",
  "files": {
    "<發布包內路徑>": {"sha256": "...", "bytes": 123, "source": "<原來源路徑>"}
  }
}
```

**為什麼**：發布包的自我檢查通常是「副本 vs 來源，逐位元比對」。
一旦來源被移除，這項檢查就會報「來源缺檔」—— 檢查價值歸零，
但它其實正是最該保留的那一項。改成比對封存清單的 sha256，檢查價值不減。

實測：封存 13 個檔案（6 章 WAV ＋ 母帶 WAV ＋ 6 張章節圖）時逐檔比對，
13/13 與來源一致，清單才成立。

### 規則二：刪完必須重跑自我檢查，並把它擴充到涵蓋新的交付物

發布包的自我檢查不該只檢「檔案在不在」，還要檢：

- **成片的實際規格**：編碼、解析度、影格率、pix_fmt、
  幀數 == round(時長 × fps)、**影片與音軌等長**；
- **交付文件裡的每個數字與實測一致**（幀數、位元組數、時長）；
- 代表截圖數量齊全；
- 發布文案的標記字元數與文件記載一致（見 `yt-publish-strategy`）。

### 暫存檔分類 —— 刪之前先分類，不要整個目錄刪掉

| 類別 | 例子 | 可否刪 |
|---|---|---|
| **已被取代的中間產物** | 幀數修正前的成片、舊拼接法的逐章段落、AI 原始循環片（修接縫前）、各種修補實驗版本 | ✅ 刪。已無任何下游引用 |
| **與發布包重複的副本** | 章節 WAV／MP3、章節圖、量測 JSON | ✅ 刪，但**先記錄 sha256** |
| **發布包裡面的中間產物** | 早期方法的章節段落片段、來自已淘汰素材的舊截圖 | ✅ 刪。交付物內不留中間產物 |
| **成本來源與審查證據** | 供應商生成的原始音軌、人工聆聽裁決用的審查音檔 | ❌ 不刪。刪了無法重做也無法複核 |
| **成片的直接輸入** | 修好的循環片、疊加 PNG、暗角、母帶 WAV | ❌ 不刪。刪了就無法重新合成 |
| **驗證參考值** | waveform 參考 track、A/V 參考資料 | ❌ 不刪。驗證腳本要靠它重跑 |

### 容量估算不要用 `du`

實測：exFAT 的最小配置是 512 KB，100 個 60 KB 的 JSON 會被 `du` 報成 100 MB
（實際 6 MB）。估算可回收空間要用**檔案位元組總和**。

### 刪除用可復原的方式

用 `mavis-trash`（可復原），不要直接 `rm`。刪完再跑一次發布包自我檢查，
確認檢查本身沒有因為缺來源而失效。

**⚠️ `mavis-trash` 在 exFAT／外接磁碟卷上一律失敗** ——
實測回 `exclusive trash move failed: errno 18 (-2700)`（EXDEV）：
垃圾桶在同一個卷上，搬不過去，兩種模式都試過。

替代做法是 `mv` 到系統卷的垃圾桶（`~/.Trash/…`，仍是可復原），
但**沙箱通常無法列舉 `~/.Trash`**（`Operation not permitted`）→
搬過去之後等於拿不回來。實測為了取回 13.9 GB 的波形母檔，
只能用 `mv` 回專案目錄再重產一次（12–15 分鐘）。

使用串流合成的發布包，留存波形樣本、樣式、時間軸與重製指令。舊發布包若以透明 MOV 合成，先核對重製依賴及 `video/waveform/README.md` 的重產指令，再按核准範圍移出檔案。

---

## 自動守門 — Plugin Hook

以下為上游 MiniMax 版的 Hook。Codex 製作時按發布包記錄檢查合成所用的波形資料，並執行後述的成片驗證。
**它們是保險，不是流程的替代品** —— 閘門仍要使用者明確回應。

| 事件 | 觸發 | 會做什麼 |
|---|---|---|
| `SessionStart` | 回合開始 | 檢查上游工作區已記錄的合成依賴與發布包 |
| `PreToolUse` (`bash`) | 指令含 `git` | **先清側車檔再讓命令跑**。exFAT 上 macOS 會替每個檔案生成 `._檔名`，連 `.git/objects/pack/` 裡的都被 git 當 pack index 讀 → 每個指令都噴 `non-monotonic index`，錯誤訊息不可讀 |
| `PostToolUse` (`bash`) | 指令含 python／pytest／npm／node／git | 清掉 `__pycache__` 與側車檔。整包驗證掃的是**檔案系統**，遇到這些會直接斷言失敗 |
| `Stop` | 代理準備結束 | **交付前守門**：用 ffprobe 比對成片的**影片軌與音軌時長**（差 > 0.05 s 就擋）、**幀數 == round(時長 × 影格率)**。不符就要求代理繼續處理 |

`Stop` 守門是為了防「影片軌比音軌短幾幀」這類缺陷：它不會報錯、音軌比對也會過
（因為音軌本身是對的），只有兩軌互相比才看得出來 —— 而那正是波形疊加條相對音訊
漸進漂移的原因。章節要以**幀號**切，不是以秒數切。

Hook 本身只做 0.05～0.5 秒就能完成的量測；**完整的最終驗證（約 10 分鐘）不能放進 Hook**
（事件預算只有 15 秒），那仍然要代理顯式呼叫 `verify_final_video.py`。

---

## 不做的事

- 可將已取得的原始 WAV 另存修剪試聽版，記錄來源與剪點。不在本地生成音樂。這個套件產出的是 prompt、規格、審查、交接，以及**由已核准外部音檔做的本地確定性章節拼接 WAV** — 拼接必須標示為 `assembly from supplied external results`，不得描述為本地生成音樂。原始音檔由外部供應商生成，可由使用者提供或經已授權工具取得。
- 只對實際取得或本地渲染並驗證的檔案宣稱已產出；透明頻譜條 MOV 必須標明為由提供音樂驅動的本地視覺化，不是生成新音樂或外部影片。只有實際工具結果、供應商任務狀態或經驗證的來源檔案，才能支持已生成音訊或影片的陳述。
- 不把 MCP 產生的音訊說成「本地生成」。MCP 產物仍由 MiniMax 模型產生；本地的部分只有拼接、正規化與量測。
- 不跨越上面任何一個硬性閘門。
- 不在沒有既有專案包的情況下假設章節數。`three-kingdoms-focus-music` 對 60 分鐘的預設是 6 章 × 約 10 分鐘，但使用者宣告的章節數才是權威。
- 不把兩條路徑混在同一次生成裡。

---

## 語言

對話用使用者的語言。人類閱讀的專案文件（spec、審查報告、發布紀錄、發布文案、置頂留言）用繁體中文。送給外部生成模型的 prompt 用英文。機器可讀的交接檔與 manifest 維持英文。
