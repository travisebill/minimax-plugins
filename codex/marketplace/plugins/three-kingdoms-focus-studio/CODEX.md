# Codex runtime guidance

## New music and candidate intake

Read the [Lyria policy](skills/yt-focus-music-pipeline/references/lyria.md) for every new generation or candidate review, including direct skill calls. Default to Google Flow Music with the latest verified official Lyria release (minimum Lyria 4). Run the before and candidate checks at their respective stages. Stop on unavailable versions or missing evidence. Existing tool availability, old prompts and legacy provider examples never authorize a fallback. Keep historical audio and its provenance.

## Package routing

凡長片、MV、故事／音樂 Shorts，在企劃時先完成[多音軌聲音設計](skills/yt-focus-music-pipeline/references/sound-design.md)的片型決策，並於成片驗收檢查。Sound 是可選環境音／音效工具，不更換核准音樂或角色聲線。

Use the installed files below, even when older global skills have matching names. A sibling skill handoff means reading its file with the available file tool. It does not require MiniMax's `skill` tool or a separate agent.

| Request | Bundled skill |
| --- | --- |
| Whole workflow or resume | [yt-focus-music-pipeline](skills/yt-focus-music-pipeline/SKILL.md) |
| Release and long-form assembly planning | [three-kingdoms-focus-music](skills/three-kingdoms-focus-music/SKILL.md) |
| Character-led project, covers and chapter images | [three-kingdoms-video-project](skills/three-kingdoms-video-project/SKILL.md) |
| Instrumental caption | [music3-instrumental-prompts](skills/music3-instrumental-prompts/SKILL.md) |
| Prompt, technical, listening or continuity review | [three-kingdoms-music-review](skills/three-kingdoms-music-review/SKILL.md) |
| Long-form instrumental to vertical Shorts | [three-kingdoms-music-shorts](skills/three-kingdoms-music-shorts/SKILL.md) |
| Character vocal single and storyboards | [three-kingdoms-vocal-single](skills/three-kingdoms-vocal-single/SKILL.md) |
| Direct waveform compositing and transparent editor overlays | [audio-reactive-waveform](skills/audio-reactive-waveform/SKILL.md) |
| YouTube metadata and policy checks | [yt-publish-strategy](skills/yt-publish-strategy/SKILL.md) |

Resolve a skill's `references/`, `templates/` and `scripts/` relative to that skill directory. Keep generated project files in the user's workspace, outside the installed plugin. `SKILL.cn.md` and `meta.yaml` are retained upstream companion material; `SKILL.md` is the executable workflow entrypoint.

For instrumental Shorts, follow the [Shorts workflow](skills/three-kingdoms-music-shorts/SKILL.md) even when resuming a single cut. Check the project’s creative brief and approved versions. Story A and music B are independent concepts, separate from the review modes below. Keep channel examples and private analytics in the project.

## Review scope for long-form instrumental projects

Read the project record first. Apply this section to all bundled skills including direct invocations. It takes precedence over the individual per-asset waiting steps below those skills' headings. Keep all technical, listening, provenance, prompt and safety checks in every mode.

1. Start in A. Confirm the brief, review the exact representative prompt, obtain generation authorization and present the original and any edited representative. Record the exact selected file, approved style, listening evidence and arrangement constraints.
2. Recommend C for the remainder once the representative and style are accepted. Record the user's chosen mode and delegated scope once, including any previously confirmed standing choice. Approval of one track alone does not delegate a batch. Use A when scope is absent. A request for a single step stays a single step.
3. Store mode, authorization wording, assets/chapters covered, provider, settings, candidate limits, paid budget and stop point in the project record. On changes preserve all prior approvals, versions and data. Apply new scope only going forward. Reconfirm only material changes outside the authorization.

| Mode | Decisions delegated within scope | Next owner review |
|---|---|---|
| A 逐首審閱 | Recommend only. Follow per-item confirmation steps. | Each prompt, selection and asset |
| B 章節審閱 | Review prompts, generate within authorization, listen, select, trim and assemble a chapter. | Each chapter WAV and transition before proceeding |
| C 成片審閱 | B plus chapter transitions, master, covers, chapter art, loops, waveform and full render as authorized. | Review the finished long video and unresolved issues before release |

In B/C, replace per-item approval waits for **delegated** decisions with a recorded `delegated-selection` (version, reason, evidence, scope). It may feed the next internal stage including the next anchor, chapter assembly or render. Reserve `user-approved` for the user's explicit decisions. Never mark an unassessed item as heard. If audio input is unavailable, seek human evidence before committing an unheard selection. Stop on unresolved defects or changed creative direction. Delegation never expands paid execution authority. Keep provider cost confirmations, final film acceptance, Shorts production, upload, public scheduling and public comments distinct. Reuse existing explicit authorization for each without asking twice.

## Approval and evidence

Read current project specifications, candidate manifests and approval records before resuming. Explicit user instructions and project-specific approved decisions take precedence over generic workflow defaults.

Every newly drafted or materially revised music prompt must pass the bundled music review on the exact final payload before it is presented for approval or submitted. Save a versioned report under the project's `music-review/`; any later payload edit requires another review. Keep each provider payload standalone, with track planning in separate continuity records.

`prompt 已確認` authorizes immediate generation for the confirmed payload version, provider, settings and declared candidate count. Reuse that authorization without another execution confirmation. Explicit authorization to revise and then generate also permits execution after the revised payload has been reviewed. Candidate selection, assembly, cover selection and publication retain their own approval scopes. Preserve all candidates and original provider files.

Measure audio with the bundled helper using Python 3.11 or newer, `ffmpeg` and `ffprobe`. Check these executables only when technical audio work is needed. Use an absolute script path and a new report path. A measurement, waveform or embedded player provides no auditory perception: listening remains `not-assessed` without actual audio-native or human evidence.

## Available capabilities and external dependencies

This is a skills package with a local measurement helper; it supplies no MCP server, provider credentials, music/video endpoint or YouTube upload connector. Discover the host's actual tools before each external operation. Use the selected provider and the user's authorized account. If the required capability is missing, finish the approved local artifacts and give an exact handoff instead of claiming generation or publication occurred.

For image work use the host's available image generation/editing tool and approved references. For external music/video generation preserve the approved payload and record the actual response, task or file as evidence. A generated file may arrive through an authorized tool or from the user; verify its provenance and decode before intake.

`music-caption-rewriter` is an external prerequisite for the MiniMax workflow that requires it. Discover the installed skill through Codex's skill catalog and read that actual file. The existing `three-kingdoms-video-project` section describes how to install it if missing. This package does not silently substitute its instrumental skill for that prerequisite. Lyria workflows and unrelated planning do not require it.

Provider limits, access policies, prices, model IDs and YouTube rules in the upstream files are dated reference material. Verify consequential current claims against official provider/YouTube documentation before advice or execution, record the checked date and selected interface, and distinguish hosted APIs, model weights and website fields. Upstream channel comparisons are historical snapshots, not current search rankings or guaranteed outcomes.
