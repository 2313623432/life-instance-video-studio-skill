---
name: life-instance-video-studio
description: >-
  End-to-end "人生副本" (Life Instance / Life Quest) minimalist white-faced cartoon
  (极简大白脸) video production skill for Antigravity. Takes a topic, generates an
  editable life-instance script & storyboard (supporting multi-round user revision),
  100% reuses the bundled directing-stickman-videos prompt contracts (character DNA,
  style lock, storyboard, timed beats, voice continuity, negatives), generates media
  via Google Flow MCP (with automatic fallback to auto-install flow-mcp, auto-download
  stock media, or user's own API), renders in Remotion, masters audio to -14 LUFS,
  and ALWAYS delivers 3 separate files: (1) subtitled MP4, (2) clean no-subtitle MP4,
  and (3) millisecond-accurate .srt subtitle file. Use when the user asks to make a
  人生副本视频, 大白脸动画视频, 极简火柴人人生故事, or topic-to-video with Google Flow MCP.
---

# Life Instance Video Studio (极简大白脸「人生副本」全自动视频工作流)

Turn any **topic (主题)** into a complete, viral-ready **极简大白脸「人生副本」** 2D cartoon narrative video — with **100% verbatim reuse of all reference prompt contracts**, **editable script approval**, **Google Flow MCP + smart fallbacks**, and **guaranteed 3-file delivery**.

---

## Mandatory 3 Deliverables (NEVER Overwrite Existing Videos)

Every run MUST output three uniquely named files using a descriptive `<slug>` derived from the topic:

1. **`<slug>_有声字幕版.mp4`** — 1080p H.264 MP4 with burned-in bold white-with-black-outline subtitles (matching `assets/references/protagonist-dabailian-ref.jpg`) + `-14 LUFS` mastered voiceover, Freesound SFX, and sidechain-ducked BGM.
2. **`<slug>_无字幕版.mp4`** — Clean 1080p H.264 MP4 **without burned-in subtitles** (retains mastered audio by default for YouTube/Bilibili soft-subs or Jianying/CapCut custom styling; pass `--mute-clean` if the user wants pure silent video).
3. **`<slug>.srt`** — Millisecond-accurate UTF-8 `.srt` subtitle file aligned via `edge-tts` WordBoundary timestamps.

---

## 100% Verbatim Reference Prompt Library (MANDATORY)

All prompt engineering — **not only character prompts, but ALL storyboard, style, timed-beat, continuity, voice, and negative prompts** — MUST 100% reuse the verbatim contracts bundled in `references/prompt-library/`:

- **Character & Drawing Style Lock (极简大白脸主角 + 2D 赛璐璐写实场景)** — Read and reuse verbatim:
  - [references/prompt-library/b4-style-lock.txt](./references/prompt-library/b4-style-lock.txt) (B4 Drawing Style Lock v3 — white circular head, minimal black oval eyes/brows/mouth, clear black ink contours, restrained cel-shaded full-color 2D everyday environments, exact `AVOID` block)
  - [references/prompt-library/cozy-storytelling.md](./references/prompt-library/cozy-storytelling.md) (Style 4 Cozy Storytelling — white filled round head, 4-scope separation of static design / movable prop / timed transfers / final state, new-segment new-location rule)
  - [references/prompt-library/historical-cartoon.md](./references/prompt-library/historical-cartoon.md) (Style 5 — clothed character + round white head + thick clean black outlines + exact negative block)
  - Visual anchors: [assets/references/protagonist-dabailian-ref.jpg](./assets/references/protagonist-dabailian-ref.jpg) & [assets/references/b4-driver-style-ref.png](./assets/references/b4-driver-style-ref.png)
- **Full Prompt & Storyboard Contracts** — Read and reuse verbatim:
  - [references/prompt-library/storyboard-template.md](./references/prompt-library/storyboard-template.md) (5-Stage High-Completion Heartbeat Engine, Director's Proposal Contract, Storyboard Table, Visual-Density Recipe)
  - [references/prompt-library/omni-flash-prompt-contract.md](./references/prompt-library/omni-flash-prompt-contract.md) (12-part standalone prompt order, anti-stutter/anti-lag concrete action beats, dialogue/text bans, negative contract, stitching guide)
  - [references/prompt-library/style-catalog.md](./references/prompt-library/style-catalog.md) (All A1–A5 style DNA locks, palette notation rules — ordinary color names only, zero hex codes in generation prompts)
  - [references/prompt-library/voice-continuity.md](./references/prompt-library/voice-continuity.md) (Voice continuity contract)
  - [references/prompt-library/a1-a5-direction.md](./references/prompt-library/a1-a5-direction.md) (Setup gate & revision rules)

### Default Protagonist Anchor (极简大白脸主角锁 — Repeat Verbatim in Every Scene Prompt)

Combine the reference image (`protagonist-dabailian-ref.jpg`) with the frozen reference description:

```text
Refined full-color 2D hand-drawn cartoon story illustration with thick clean black ink contours, broad painted color fields, and restrained simple cel-shaded shadow patches. One minimalist 2D cartoon protagonist with an oversized smooth pure-white filled circular head, two small solid black oval eyes, simple expressive black eyebrow strokes and a short curved mouth, no nose, no hair, no realistic skin texture. The protagonist wears story-appropriate simple cel-shaded everyday clothing (default: a plain dark charcoal zip-up jacket over a white collar, or the approved story outfit) with clean dark outlines and simple white rounded hands. Keep the exact same oversized white circular head, minimal five-mark facial grammar, proportions, and uniform bold black outline weight in every shot. Exactly two arms and two legs; each limb appears only in its current pose. Characters and detailed everyday 2D surroundings share one coherent outlined cel-shaded treatment.
```

---

## 6-Stage End-to-End Production Workflow

### Stage 1 — Topic Input → Generate Editable「人生副本」Script & Storyboard (Human-in-the-Loop Gate)

1. If the user only provides a topic (e.g., `"30岁网约车司机的觉醒副本"`, `"重生回2015买房副本"`, `"大厂裸辞做AI独立开发副本"`), immediately draft:
   - **副本设定卡片**：副本名称、副标题、难度评级、主角服装/道具设定、画幅（默认 `16:9` 或按用户要求 `9:16`）、目标时长（默认 `45–60s`）、配音音色（默认 `zh-CN-YunxiNeural`）。
   - **完整旁白文案 + 分镜表**（严格套用 `references/prompt-library/storyboard-template.md` 的 **5-Stage High-Completion Heartbeat Engine**：黄金钩子 → 打破常识/现实困境 → 拉出内幕/隐藏机制 → 真相揭秘/破局转折 → 升华互动/副本通关）。
   - **逐镜头完整英文生成提示词**：100% 遵循 `references/prompt-library/omni-flash-prompt-contract.md` 的 12 段式结构 + 极简大白脸主角锁 + `b4-style-lock.txt` 完整负向约束（严禁出现 hex 色号、严禁生成画面内文字/字幕/气泡）。
2. Save the draft to `<project-dir>/script_draft.md` and `<project-dir>/script.json`.
3. **MANDATORY PAUSE FOR REVISION（二次修改关卡）**：向用户完整展示剧本、旁白与分镜，明确询问：
   - 是否需要**二次修改**（改剧情、改台词、改主角穿搭、改画幅 `16:9`/`9:16`、改节奏/配音）？
   - 确认无误后，再进入素材生成阶段。**未经用户确认，严禁直接消耗积分生成视频或开始渲染。**

---

### Stage 2 — Asset Generation Engine (Google Flow MCP → Auto-Download / Own API Fallback)

Consult [references/google-flow-and-fallbacks.md](./references/google-flow-and-fallbacks.md) for full details. Follow this exact 3-tier priority:

#### Path A (Preferred) — Google Flow MCP (`flow`)
1. Call `flow_status` to check if the `flow` MCP server is connected and logged in.
2. If connected:
   - Call `flow_new_project` to create a clean project for `<slug>`.
   - Call `flow_character` with `name: "Protagonist"`, `image: "<absolute-path-to>/assets/references/protagonist-dabailian-ref.jpg"`, and the verbatim `look` description to lock the **极简大白脸** protagonist for FREE (0 credits).
   - Estimate credits and inform the user before calling `flow_generate`.
   - Call `flow_generate` for the approved scenes using:
     - `type: "video"` (e.g., `model: "Omni 1.2 Flash"` or `"Veo 3.1 - Lite"`) OR `type: "image"` (0 credits, Nano Banana 3, animated smoothly with Ken Burns in Remotion).
     - `reference_images: ["asset:Protagonist"]` (or `["<absolute-path-to>/assets/references/protagonist-dabailian-ref.jpg"]`).
     - `on_screen_text: false` (so Flow never burns garbled subtitles).
     - `prompt`: 100% verbatim reference-contract English prompt for each scene.
   - Poll `flow_wait` until `finished: true`, then call `flow_download` (`quality: "upscaled"` if on Pro plan, else `"original"`).
   - Copy/rename downloaded clips into `<project-dir>/public/media/scene1.mp4`, `scene2.mp4`, ...

#### Path B (When Google Flow MCP Is NOT Installed) — Ask User & Execute Chosen Fallback
If `flow` MCP is unavailable, present these options clearly and execute the user's choice:
- **Option B1 (Auto-Install Google Flow MCP)**: Run the bundled installer:
  ```bash
  python <skill-dir>/scripts/setup_flow_mcp.py
  ```
  This clones `https://github.com/GTAI-1/flow-mcp.git`, builds it, registers `flow` into `~/.gemini/antigravity/mcp_config.json`, and prints the one-time `npm run login` command.
- **Option B2 (Auto-Download Royalty-Free Stock Media)**:
  ```bash
  python <skill-dir>/scripts/fetch_assets.py \
    --project-dir ./<project-dir> \
    --script-json ./<project-dir>/script.json \
    --mode stock
  ```
  Automatically downloads HD video/image matches via Pexels (`PEXELS_API_KEY`) → Pixabay (`PIXABAY_API_KEY`) → Wikimedia Commons (zero-key fallback).
- **Option B3 (Use Your Own API — Bring Your Own API)**:
  ```bash
  python <skill-dir>/scripts/fetch_assets.py \
    --project-dir ./<project-dir> \
    --script-json ./<project-dir>/script.json \
    --mode api --provider openai   # or gemini / custom (--api-config api_config.json)
  ```
  Sends the exact 100% verbatim reference prompts to the user's own OpenAI-compatible (`OPENAI_API_KEY` / `OPENAI_BASE_URL`), Gemini Imagen (`GEMINI_API_KEY`), or custom API endpoint.
- **Option B4 (Local Assets)**: Place user-provided images/videos in `public/media/` and run `--mode local`.

---

### Stage 3 — Bootstrap Remotion Project + Accurate Voiceover & Millisecond SRT

1. Initialize the Remotion project (skip if already created in Stage 1):
   ```bash
   python <skill-dir>/scripts/init_project.py ./<project-dir>
   cd ./<project-dir>
   pnpm install   # or npm install
   ```
2. Generate Chinese/English voiceover, exact WordBoundary-aligned `.srt` (**Deliverable #3**), and `src/timeline.json`:
   ```bash
   python <skill-dir>/scripts/gen_voiceover_and_srt.py \
     --project-dir ./<project-dir> \
     --script-json ./<project-dir>/script.json \
     --out-srt ./<slug>.srt \
     --voice zh-CN-YunxiNeural \
     --fps 30
   ```
   (Use `--max-seconds 58` if the user wants a strict `<= 60s` short video.)

---

### Stage 4 — Optional Freesound CC0 SFX & Visual QA

1. Fetch real CC0 sound effects matching scene transitions & actions (whooshes, phone notification pings, car ambience, impact slams):
   ```bash
   python <skill-dir>/scripts/sfx.py freesound "cinematic whoosh transition" --license cc0
   python <skill-dir>/scripts/sfx.py get ./<project-dir>/public/audio/freesound fs:<id1> fs:<id2>
   ```
   Save timestamped SFX triggers to `./<project-dir>/cues.json`.
2. **Mandatory Visual QA**:
   ```bash
   cd ./<project-dir>
   pnpm exec tsc --noEmit
   pnpm exec remotion still src/index.ts LifeInstanceMain out/qa_frame1.png --frame=30
   pnpm exec remotion still src/index.ts LifeInstanceMain out/qa_frame2.png --frame=150
   ```
   Inspect the rendered stills to verify zero text clipping, crisp white-with-black-outline subtitles, and clean character framing.

---

### Stage 5 — Render Both Video Streams (Subtitled + Clean No-Subtitle)

Render both muted video tracks from the single Remotion composition (`LifeInstanceMain`) using `showSubtitles`:

```bash
cd ./<project-dir>

# 1. Subtitled intermediate (for Deliverable #1)
pnpm exec remotion render src/index.ts LifeInstanceMain out/subtitled_muted.mp4 \
  --codec=h264 --pixel-format=yuv420p --concurrency=4 --muted \
  --props='{"showSubtitles":true,"showHud":false,"showLetterbox":false}'

# 2. Clean no-subtitle intermediate (for Deliverable #2)
pnpm exec remotion render src/index.ts LifeInstanceMain out/clean_muted.mp4 \
  --codec=h264 --pixel-format=yuv420p --concurrency=4 --muted \
  --props='{"showSubtitles":false,"showHud":false,"showLetterbox":false}'
```
*(Pass `"showHud":true` if the user wants the optional RPG `STAGE 01` progress HUD overlay.)*

---

### Stage 6 — Master Audio (`-14 LUFS`) & Export + Verify All 3 Deliverables

Losslessly remux (`-c:v copy`) mastered voiceover + SFX + sidechain-ducked BGM (`-14 LUFS`, 48kHz stereo AAC) onto both MP4s and run automatic `ffprobe` verification:

```bash
python <skill-dir>/scripts/master_and_export.py \
  --project-dir ./<project-dir> \
  --subtitled-in ./<project-dir>/out/subtitled_muted.mp4 \
  --subtitled-out ./<slug>_有声字幕版.mp4 \
  --clean-in ./<project-dir>/out/clean_muted.mp4 \
  --clean-out ./<slug>_无字幕版.mp4 \
  --srt-file ./<slug>.srt \
  --cues-json ./<project-dir>/cues.json
```
*(Add `--bgm-file path/to/music.mp3` for custom BGM, or `--mute-clean` if the user wants `<slug>_无字幕版.mp4` to be completely muted.)*

Confirm all three files exist, are non-empty, and report their clickable paths and `ffprobe` specs to the user.
