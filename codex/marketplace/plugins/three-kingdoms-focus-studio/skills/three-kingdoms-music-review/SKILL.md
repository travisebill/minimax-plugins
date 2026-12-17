---
name: three-kingdoms-music-review
description: Review Three Kingdoms focus-music prompts, generated audio candidates, and chapter transitions against the approved project brief. Produce evidence-based arrangement, harmony, listening-purpose and technical QA recommendations while preserving human selection. Use for direct audio listening, theme recognition, first-beat edits and re-listening (實聽、剪前奏、複聽).
---

# Three Kingdoms Music Review

新音樂預設最新正式 Lyria（最低 Lyria 4）。先讀[版本與候選查核](../yt-focus-music-pipeline/references/lyria.md)，逐首執行送出前及候選檢查。無法驗證時暫停，保留既有錄音。

Read [Codex runtime guidance](../../CODEX.md) before using this skill. Resolve bundled skills and resources relative to this installed package.


Act as a music editor combining arrangement, harmony, critical listening and audio-engineering perspectives. This is an advisory reviewer, not a credentialed human musician or a guarantee of musical accuracy. The user chose advisory mode: provide a clear recommendation and plain-language reasons; the user retains final approval.

## Establish the review contract

Read the target project's spec, music master, track manifest, continuity map, exact prompt and candidate review. Resolve the current chapter, role, selected variation, chapter anchor and immediate predecessor. Preserve approved creative choices and historical candidate decisions. A project-specific approved instrumentation exception overrides a generic channel default; identify and explain any unresolved conflict.

Separate **tonality** (tonal center, mode, harmonic movement) from **tone** (mood and chapter identity). Do not assign a key based on the character's personality or demand one key throughout a long mix. Compatible voice leading, phrase, texture and intended transition matter as well as tonal distance.

Record mode and evidence coverage before conclusions:

- `prompt`: text, specification and arrangement feasibility only.
- `technical`: measured source files; use scripts/measure_audio.py.
- `listening`: actual audio-native model or human listener evidence, with model/listener, exact source hash and timestamp coverage.
- `continuity`: both actual adjacent sources are required; clearly mark when only a planned transition was assessed.

Use evidence labels `measured`, `audio-model-observation`, `human-observation`, `prompt-intent`, `inference`, `not-assessed`. An MP3 path, player embed, waveform, spectrogram or ffmpeg report does not itself give the language model auditory perception. Missing listening evidence remains `not-assessed`, never a pass. Numeric DSP estimates of BPM, key or instrument identity are estimates, not listening facts.

## 實際聆聽與剪輯

1. 先核對本次模型及工具能否把音訊送到模型的聽覺輸入。以一小段實際音訊確認可用。曾使用 GPT-6.3 Astra 的經驗僅供參考，依當次能力選擇。優先在授權環境直接聽原始 WAV。傳送給外部服務須有授權。
2. 用 [聽審紀錄](templates/listening.md) 記錄檔案版本、SHA-256、聽者與時間區段。超過輸入限制時可分成約 20–30 秒的連續區段，重疊約一秒，複聽跨段樂句。精確標示有聽到的範圍及缺口。無聽覺時仍交付量測與可播放片段，聽感記為 `not-assessed`，取得人工聽感後再判斷。
3. 分開寫下訊號起音與主旋律首拍。確認是否有打拍、哼唱、特殊聲音、額外短音、音色突變或不合規的前奏。按本曲規格評估主奏、配器、律動、情緒曲線、專注干擾與自然收尾。複聽最後一個樂句至檔尾，特別檢查尾音後再起奏。
4. 先單聽音樂，按專案主題評為「明顯／局部可辨／偏淡」，附實際時間和聽感。聖誕例子可聽頌歌式旋律、和聲回應與鈴音的位置。單憑三拍子、樂器標籤或畫面不足以判定。保留不同章節的強弱設計。
5. 若獲准修剪，先定位主句前的乾淨空隙，對照兩個剪點，保留起音與呼吸。可用 [trim_wav.py](scripts/trim_wav.py) 對一般 PCM WAV 按取樣框另存。下例為 48 kHz、4.970 秒的個案。依實聽決定剪點，不預設每首都要剪。輸出是試聽版，來源原封保留。預設保留檔尾，僅在獲准剪尾且已定位完整衰減後才指定排他的結束框。遇到重疊無法乾淨修復就報告，不自動重生。
6. 用原有 measure_audio.py 重測並直接複聽新檔，確認切口無爆音、首音完整、尾音未截斷。另記來源與新檔的時碼。全曲結論須有完整覆蓋。連播時跨每個接點聽前後兩句，檢查空白、音量、拍感、主題延續與下一首起音。抽聽接點的報告要標示未聽區段。
7. 依 [共用授權](../../CODEX.md#review-scope-for-long-form-instrumental-projects) 交由製作流程選用。聽審報告提供推薦。代選另存授權依據，最終核准留給使用者。

```sh
python3 scripts/trim_wav.py original.wav audition-v01.wav --start-frame 238560 --fade-ms 10
```

## Which question goes to which tool

Route by question type, because the two tool families fail in opposite directions.

| Question | Use | Why |
|---|---|---|
| Noise floor, band energy, dynamics, peaks, clipping, duration | `scripts/measure_audio.py` | Reproducible arithmetic on the samples. Deterministic and re-checkable. |
| Where exactly did a level jump happen? | `scripts/locate_level_jumps.py` | Same 100 ms ebur128 windows as `measure_audio.py`, with timestamps — turns a counter into a re-listenable moment, and shows whether a large share is many small jumps or one single event. |
| Does the spectrum support a claimed voice at the model's own timestamp? | `scripts/detect_vocal_bands.py` | Band-energy trend across 200–400 Hz, 1–2.5 kHz, 2.5–4 kHz and 8–12 kHz against the neighbouring windows. |
| Is there a voice? Which instruments? Does the emotional arc land? | An audio-capable model, labelled `audio-model-observation` | Genuine semantic judgement, but a judgement and not a measurement. |

A model asked whether it hears rain or crackle is answering a fine-grained perceptual question it is not built for. Two recorded failures on one 174 s lo-fi track:

- Asked the same question about two caption variants, it answered **backwards** — reporting ambience on the version whose prompt requested it least, and none on the version that named it as forbidden.
- On the accepted candidate it reported "vinyl crackle / tape hiss audible consistently throughout". The measured 10-16 kHz floor in that track's quietest passage was **-91 dB**, against -37 to -43 dB where the drum kit enters. A 50 dB separation, not a noise bed.

All figures from `measure_audio.py` are **genre-relative**. The separations quoted above come from
sparse lo-fi sleep material. A nylon-string bossa nova, a brass-forward jazz chart or a close-mic
folk recording will show a legitimately higher high-band floor and a wider short-term range. Compare
a track against its own sections and against other tracks of the same genre and instrumentation; never
apply one genre's absolute as another genre's pass/fail line. `windows_above_median_3lu` is a defect
signal for calm material and a normal reading for material that is supposed to move.

### The dynamic metric that actually detects an instant (LRA does not)

**LRA measures the overall loudness range of a track, not whether it contains a sudden jump.** It is
the wrong proxy and it misclassifies in both directions. Measured on four tracks (2026-10-22):

| Track | LRA | Verdict LRA gives | `w>3LU` windows | `w>6LU` windows | What was actually true |
|---|---|---|---|---|---|
| `c01-t04` | 11.9 | over threshold | 1 | 0 | no instant at all — wrongly rejected |
| `c06-t01` | 15.8 | over threshold | 1 | 0 | no instant at all — wrongly rejected |
| `c02-t02` | 8.2 | within threshold | 296 | **5** | a real dynamic jump — wrongly passed |
| `c06-t03` | 9.0 | within threshold | 543 | **116** | a real dynamic jump — wrongly passed |

Use the **short-term dynamics** counters instead:

- **`windows_above_median_6lu == 0` is the hard gate.** Any window sitting more than 6 LU above the
  track's own median is an instant jump — a dropped edit, a slammed limiter, a splice.
- `windows_above_median_3lu` is the "calm material defect" signal, but it is **not** an absolute
  pass/fail line. Every number is genre-relative.
- Two layers: `w>6LU == 0` is the hard gate **at track level**; the share of `w>3LU` windows is a
  strict layer at ≤3% and a concern layer at ≤6%. Use the relaxed layer only when the strict layer
  cannot fill the required minute range, and **record that it was relaxed**.
- **This is a track-level detector, not the master-level "does it sound uneven" criterion.** For the
  assembled master use the 3-second criterion below.

A large `w>3LU` share is also not automatically scattered jumps. In one measured track, a 17.13%
share turned out to be a **single one-second event** (00:23.30–00:24.30), not many small ones.
Locate the timestamps before describing the distribution — `locate_level_jumps.py` reuses the same
ebur128 100 ms windows as `measure_audio.py` and reports where the jumps actually are.

So: **never let a model's foley or ambience claim trigger regeneration on its own.** Measure first. If the measurement is clean and the model objects, the model's observation is recorded and set aside. If the measurement is dirty, still confirm by listening, because a band level shows how much of a sound there is, never what the sound is.

Conversely, do not let a clean measurement overrule a listener. If the user hears something objectionable that the numbers do not show, the finding stands and the number is reported as insufficient, not as a rebuttal.

### Master-level loudness evenness — 3-second sliding RMS, not a 100 ms window count

The `w>6LU` counters detect **instant jumps inside a track** (a dropped edit, a slammed limiter, a
hard splice). They are **not** the criterion for "does the finished hour sound like it keeps
swelling and fading". A 100 ms RMS window measures **the gaps between notes and the isolated
attacks**; the human short-term loudness perception window is about **3 seconds**.

Measured 2026-11-01, same audio, same window length, different meter:

| Measurement | S02-P03 (material the old gate was calibrated on) | S02-P04 jazz master |
|---|---:|---:|
| 100 ms **raw RMS** window count `w>6LU` | 3257 | 2681 |
| 100 ms **EBU R128 momentary** window count `w>6LU` | — | **0** |
| **3-second sliding RMS** exceedance ratio | 0.1108% | **0.0000%** |

**Rule.** The assembled master's loudness-evenness gate is
**the share of time that a 3-second sliding RMS sits more than 6 LU above the master's own median
≤ 0.15%**. On that scale S02-P04 is *cleaner than the material the old gate was calibrated on*; the
2681 raw-RMS windows are entirely the jazz attacks. **Do not squash the music to satisfy a
`w>6LU == 0` count.**

**When a release record shows both a 100 ms window count and a 3-second ratio, label which meter
produced which number.** The same file and the same window length differ by 2681 windows between
the two meters, so an unlabelled pair of numbers reads as a contradiction. `measure_audio.py`'s
`short_term_dynamics` is EBU R128 momentary; the raw-RMS counters in the seam verifier are a
different measurement and the two must not be compared directly.

### Head-noise detection has to run on every batch of candidates

**Running it on the first batch only misses every later batch.** Measured 2026-10-31: a candidate
that was on the recommended list opened with 0.5–3.4 s of broadband brush hiss, its head peak
measuring 21 dB above the track's own reference level.

| Parameter | Value | Why |
|---|---|---|
| Scan window | **12 s** | The hiss ran to 5.4 s; a 3 s window misses it |
| Trim limit | **8 s** | With a 4 s limit the longest offender keeps 1.5 s of hiss inside |
| Safety gate | **35%** | Only the part that is certainly noise is cut |
| Verdict threshold | head − reference P95 **> +8 dB** | Prefer under-flagging over mis-cutting |

**Re-measure after trimming.** The fade-in you add yourself becomes a false positive — it showed
up as a −20.36 dB high-frequency protrusion in the first 100 ms window and needed a second 0.35 s
trim to clear. Brush hiss is a broadband high-frequency protrusion, so the "HF(9–16 kHz) minus
low-mid(200 Hz–2 kHz)" ratio is what detects it.

A measurement passing is not the same as a candidate passing: every batch of candidates needs its
own head check, and the reviewer's recommended shortlist is where a missed batch hides.

## Consistency is not correctness

**A model's agreement with itself is not a reliability signal.** Judge the model against the human
and the measurement, never against the model's own repeated answers.

Measured 2026-10-22 on one 142.7 s candidate, across **four independent calls** (one prompt run
twice plus two other phrasings): the model reported `VOICE PRESENT` **every time**, and one response
added "synthesized vocaloid-style 'oooh' sounds and pitch-shifted vocal chops starting around the
25-second mark", naming specific timestamps. The human listening verdict was **no voice**, and the
spectral corroboration at the model's own reported timestamps (25 s and 33 s) showed 2.5–4 kHz
undulation of 14.3 and 14.7 dB — both **below** the 30.8/33.1 and 21.7/17.6 dB of the surrounding
windows. Two independent methods agreed and the model was wrong, **consistently** wrong. The likely
cause: the lead instrument is a breathy ocarina-like timbre whose formant structure resembles a
voice, and the model classified the instrument as a voice.

Consistency also fails the other way. Running one identical prompt over 18 candidates twice flipped
the answer on 4 of them — `VOICE`→`NO_VOICE` on one, `NO_VOICE`→`VOICE` on another, and a third
changed from a specific timestamped claim to a clean negative.

### Verification order for any "is there a voice?" claim

1. **Ask the same segment three ways.** If the answers disagree, the model is unreliable on this
   question and its answer carries no weight. A model that reverses with the phrasing of the
   question is hallucinating, not describing.
2. **Corroborate at the model's own timestamps.** Do not pick your own convenient spot — a
   self-chosen point may support the claim while the model's own point does not, and then the
   self-chosen point was a false signal. Human voice has formant structure: take a 0.25 s window and
   scan 200–400 Hz, 1–2.5 kHz, **2.5–4 kHz** and 8–12 kHz against the neighbouring windows. If the
   disputed window's 2.5–4 kHz trend matches its neighbours, there is no sustained voice feature.
3. **Human listening is the only binding gate.** Every measurement passing is not a pass. A
   measurement can be clean and the model can still be right about something the numbers do not
   model (a lyric in a language you do not read, a very quiet voice under the noise floor).

The same rule applies to a model's foley or ambience claim: it never triggers regeneration on its
own. Measured 2026-10-22, a candidate was said to carry "vinyl crackle", while the quietest passage
measured a 10–16 kHz floor of −91.0 dB — effectively digital silence. The claim was refuted by
measurement, not by argument.

## Final acceptance belongs to the user

For B/C intermediate assets, record the actual model listening evidence and delegated decision separately. Advance on an authorized `delegated-selection` within the agreed scope. The human acceptance rules here apply at the selected review boundary.

`agent-recommended` is not `user-approved`, and this is not a formality. A track the user has heard in their own room on their own equipment at their own volume is a stronger observation than any desk measurement, and it is the only observation that accounts for the listening context.

Only the user can mark a track as personally approved. "Much better" is progress, not approval. When a technical check passes but the listening gate is open, report `pending_user_confirmation` and keep working; never close the gate by inferring intent from an earlier comment.

Record the candidate number the user generated, not just the filename. `t03-v05.mp3` means five attempts existed; knowing which one was selected, and why, is the part that is lost when only the final file is kept.


## Review

Read [references/rubric.md](references/rubric.md) for the selected modes. Compare against the approved chapter function and exact musical intent, not generic prestige genres. Report the highest-impact findings first and give the smallest repair that preserves identity. Distinguish deliberate style from unwanted distraction and technical defects from artistic preference.

For prompts, inspect the actual paste-ready payload: independent track scope, selected chapter/variation, playable instrument roles, density, rhythmic and harmonic direction, temporal development, carryover, outgoing phrase, contradictions, achievable timing and provider field limits. Provider behavior is probabilistic; timestamps and named instruments are requested intent. Count actual payload including whitespace. Propose changes separately; editing an approved prompt requires a new version and its established approval gate.

For audio, first validate source provenance and full decode. Use the measurement helper if no current trustworthy same-hash measurements exist. Read output before making a technical claim. Preserve the originals. Technical failure can coexist with human artistic selection; record the repair obligation without revoking the user's choice.

For audible review, use an available audio-input-capable route with authorized file/destination scope. See [references/audio-listening.md](references/audio-listening.md). If unavailable, complete text/technical work and provide an exact handoff; say that perceptual review is incomplete. Full-track claims require documented full-track coverage. Label excerpts and do not extrapolate vocal absence from a few excerpts. Models can misidentify timbres, meter and chords; lower confidence or obtain a second targeted observation where a disputed finding would trigger regeneration.

For continuity, compare predecessor ending, candidate entry, phrase/pulse, harmonic behavior, low-end, timbral density, spatial decay and local loudness. Compare the candidate with the chapter anchor too. Integrated loudness difference alone does not establish a boundary jump. A crossfade cannot automatically solve incompatible rhythm/harmony. Do not render or alter audio without authorization.

## Recommendation and artifacts

Write a versioned Traditional Chinese human report under the project's `music-review/`. Keep AI handoffs and machine JSON separately in English. Include:

1. Plain-language recommendation: proceed to human review / revise prompt / repair audio / regenerate / insufficient listening evidence.
2. Scope: source paths/hashes, prompt version, project/track/chapter, anchors, tools/models and coverage.
3. Table: requirement, status (`pass`, `concern`, `fail`, `not-assessed`), evidence type, quote or timestamp, confidence, practical impact and proposed action.
4. Separate prompt, technical, listening and continuity verdicts; no misleading combined numeric score that hides missing evidence or a hard constraint failure.
5. A minimal suggested change or generation revision, and the decisions actually left to the user. Do not ask the novice to identify keys or diagnose audio engineering problems.

Candidate comparison: rank only on assessed evidence, equalize listening presentation when authorized, disclose unavailable dimensions and preserve every candidate. An `agent-recommended` assessment is not `user-approved`. Human candidate/prompt/assembly approval and external generation authorization remain separate records. Reuse explicit authorization already granted for the same scope; do not manufacture repeated confirmation requirements.

Review completes when every relevant rubric dimension has a supported result or an explicit `not-assessed` reason, and the next action is concrete. Do not change selected candidates, approve prompts, generate replacement music, upload audio or publish solely because the reviewer recommends it.
