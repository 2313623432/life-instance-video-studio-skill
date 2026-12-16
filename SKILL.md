---
name: life-instance-video-studio
description: >-
  Antigravity out-of-the-box skill adapted 100% from mobixiong/rensheng-fuben
  ("带你体验100种人生副本"). Reuses all 16 verbatim prompts in prompts/ (topic
  ideation, 10 narrative genres including default 8-level immersive second-person
  script, copy-to-storyboard JSON splitting, and minimalist white-faced cartoon
  极简大白脸 image style & prompt optimizer). Pure Image-to-Video workflow:
  generates 2K storyboard images via Google Flow MCP (Nano Banana 3, 0 credits)
  with fallbacks to auto-install flow-mcp, auto-download stock images, or user's
  own Image API; renders with 5 original intro fast-cut templates, Edge TTS,
  accurate WordBoundary SRT, and -14 LUFS mastering; ALWAYS outputs 3 files:
  (1) subtitled MP4, (2) clean no-subtitle MP4, and (3) accurate .srt file.
  Use when the user asks to make a 人生副本视频, 大白脸动画视频, or 体验100种人生副本.
---

# Life Instance Video Studio (「带你体验100种人生副本」全自动 Skill)

Based 100% on [mobixiong/rensheng-fuben](https://github.com/mobixiong/rensheng-fuben) — an **Image-to-Video** (图文分镜 → 配音字幕 → 动效成片) workflow for **极简大白脸「人生副本」** videos, upgraded for **Antigravity** out-of-the-box execution with **Google Flow MCP (0-credit 2K image generation)** and guaranteed **3-file delivery**.

---

## Mandatory 3 Deliverables (NEVER Overwrite Existing Videos)

Every run MUST export three uniquely named files using `<slug>` derived from the topic:

1. **`<slug>_有声字幕版.mp4`** — Complete 1080p H.264 MP4 (default `1080×1920` 9:16, optional `1920×1080` 16:9 or `1440×1440` 1:1) with burned-in bold white-with-black-outline subtitles + `-14 LUFS` mastered voiceover, SFX, and sidechain-ducked BGM.
2. **`<slug>_无字幕版.mp4`** — Clean 1080p H.264 MP4 **without burned-in subtitles** (retains mastered audio by default; pass `--mute-clean` for silent video).
3. **`<slug>.srt`** — Millisecond-accurate UTF-8 `.srt` subtitle file aligned via `edge-tts` WordBoundary timestamps and natural `subtitle_chunks`.

---

## 100% Verbatim Prompt Library (`prompts/` from `mobixiong/rensheng-fuben`)

You MUST read and strictly follow the exact verbatim prompts bundled in `./prompts/` at each stage — **never invent replacement templates**:

| Stage | Verbatim Prompt File | Purpose |
|---|---|---|
| **选题策划** | [prompts/theme_ideas.md](./prompts/theme_ideas.md) | 空输入或粗略方向 → 自动生成 6 条高冲突候选选题方向 JSON |
| **主题收敛** | [prompts/theme_plan.md](./prompts/theme_plan.md) | 粗略方向 → 收敛为明确 `topic` + 120–260 字 `intro` 主题介绍 |
| **默认剧本** | [prompts/prompt.txt](./prompts/prompt.txt) | **默认现实向 8 关卡（Level 1–8）第二人称沉浸式口播文案**（3500–4500 字） |
| **现实题材** | [prompts/copy_reality_breakout.md](./prompts/copy_reality_breakout.md)<br>[prompts/copy_reality_burnout_support.md](./prompts/copy_reality_burnout_support.md)<br>[prompts/copy_reality_stop_loss.md](./prompts/copy_reality_stop_loss.md) | 现实破局 / 倦怠互助 / 现实止损 3 套口播剧本提示词 |
| **幻想题材** | [prompts/copy_fantasy_cyberpunk.md](./prompts/copy_fantasy_cyberpunk.md)<br>[prompts/copy_fantasy_otherworld.md](./prompts/copy_fantasy_otherworld.md)<br>[prompts/copy_fantasy_weird_rules.md](./prompts/copy_fantasy_weird_rules.md)<br>[prompts/copy_fantasy_wuxia.md](./prompts/copy_fantasy_wuxia.md)<br>[prompts/copy_fantasy_zombie.md](./prompts/copy_fantasy_zombie.md)<br>[prompts/copy_xianxia.md](./prompts/copy_xianxia.md) | 赛博朋克 / 异世界 / 规则怪谈 / 武侠 / 末日丧尸 / 仙侠 6 套口播剧本提示词 |
| **口播拆分镜** | [prompts/copy_to_story.md](./prompts/copy_to_story.md) | 完整口播 → 严格 JSON 分镜（支持粗/平衡/细粒度 + `subtitle_chunks`） |
| **直出分镜** | [prompts/story_shots.md](./prompts/story_shots.md) | 仅用主题跳过长口播、直接生成短版分镜 JSON |
| **画风与大白脸锚定** | [prompts/image_style.md](./prompts/image_style.md) | **核心视觉与极简大白脸主角锚定词**（赛璐璐粗黑描边 + 无脸圆形白色光头 + 禁止大特写 + 穿插空镜） |
| **提示词优化** | [prompts/image_prompt_improve.md](./prompts/image_prompt_improve.md) | 单张图片提示词合规优化与稳定性增强（40–90 中文字） |

Visual reference anchor: [assets/references/protagonist-dabailian-ref.jpg](./assets/references/protagonist-dabailian-ref.jpg).

---

## 6-Stage End-to-End Image-to-Video Workflow

> **CRITICAL**: This is strictly an **Image-to-Video** pipeline (matching `mobixiong/rensheng-fuben`). Do NOT offer or run per-shot AI video generation (`type: "video"`). Generate high-consistency 2D cel-shaded **storyboard images** (`type: "image"`), then animate and assemble them with Remotion + FFmpeg.

### Stage 0 (Optional) — Topic Ideation (Empty / Abstract Input)
- If the user gives no topic or only abstract constraints (e.g. `"猎奇，温馨"`, `"县城宝妈"`), read `prompts/theme_ideas.md` to generate 6 candidate directions, or `prompts/theme_plan.md` to refine into `{topic, intro}`.

### Stage 1 — Generate Editable「人生副本」Script (Human-in-the-Loop Gate #1)
1. Pick the matching script prompt from `prompts/` (default: `prompts/prompt.txt`, or one of the 9 genre prompts `prompts/copy_*.md`; if the user explicitly asks for a short 1-minute demo rather than a 3500–4500 char long video, note the adapted length while keeping the exact second-person Level 1–8 immersive style and realism rules).
2. Read the chosen prompt file **verbatim** and write the complete second-person script starting with `"带你体验100种人生副本。今天我们要体验的是【主题】。"`.
3. Save to `<project-dir>/script.md` and present it clearly to the user.
4. **MANDATORY PAUSE FOR REVISION（二次修改关卡）**：询问用户是否满意剧本、是否需要修改情节/字数/风格/画幅（默认 `9:16` 竖屏，可选 `16:9` 横屏或 `1:1`）及开头模板（`page_flip` 翻页快切 / `unfold` 展开快切 / `horizontal_feather` 横向羽化 / `vertical_feather` 纵向羽化 / `staircase_mask` 阶梯遮罩 / `none`）。**未经确认，不要进入生图阶段。**

### Stage 2 — Split Script into Storyboard JSON (`story.json`)
1. Read [prompts/copy_to_story.md](./prompts/copy_to_story.md) **verbatim** (or `prompts/story_shots.md` if skipping long copy).
2. Split the confirmed script into `story.json` matching the exact schema:
   ```json
   {
     "title": "标题",
     "aspect_ratio": "9:16",
     "intro_template": "page_flip",
     "style_preset": "中国网络科普动画风格，赛璐璐着色，粗黑描边，2D平面动画分镜风格，高饱和色调，戏剧性电影感打光，高对比度阴影，景别以中景和全景为主，穿插空镜，角色与背景环境比例均衡。",
     "shots": [
       {
         "id": 1,
         "voiceover": "...",
         "visual": "...",
         "punch": "...",
         "image_prompt": "...",
         "video_prompt": "...",
         "subtitle_chunks": ["...", "..."]
       }
     ]
   }
   ```
3. Optimize each shot's `image_prompt` using [prompts/image_prompt_improve.md](./prompts/image_prompt_improve.md) (40–90 Chinese chars, zero readable text/logos/blood, safe metaphor wording).

### Stage 3 — Generate Storyboard Images (Google Flow MCP Free 2K → Fallbacks)
Consult [references/google-flow-and-fallbacks.md](./references/google-flow-and-fallbacks.md) for exact parameters.

#### Path A (Preferred · 0 Credits) — Google Flow MCP (`flow`)
1. Call `flow_status` to check login & project state. If `inProject: false`, call `flow_new_project`.
2. Combine [prompts/image_style.md](./prompts/image_style.md) (translated/kept faithful to the exact 极简大白脸 + 中国网络科普动画赛璐璐粗黑描边 anchor, mid/wide shots, character <= 1/3 frame, interspersed empty-scene shots, NO readable text) with each shot's `image_prompt`.
3. Call `flow_generate` with **`type: "image"`** (Nano Banana 3 — **0 credits, free 2K!**), `aspect_ratio` (`"9:16"` or `"16:9"`), `reference_images: ["<abs-path>/assets/references/protagonist-dabailian-ref.jpg"]` on shot 1, and `reference_previous: true` on subsequent shots for ultra-consistent style!
4. Poll `flow_wait` until `finished: true`. If any shot fails, rewrite its prompt with `prompts/image_prompt_improve.md` and call `flow_retry` (supports single-shot redraw / 单张重抽).
5. Copy generated images into `<project-dir>/public/media/shot_001.png`, `shot_002.png`, ...

#### Path B (When Google Flow MCP Is Unavailable) — User Chooses Fallback
- **Option B1 (Auto-Install `flow-mcp`)**: `python <skill-dir>/scripts/setup_flow_mcp.py`
- **Option B2 (Auto-Download Stock Images)**:
  ```bash
  python <skill-dir>/scripts/fetch_assets.py --project-dir ./<project-dir> --story-json ./<project-dir>/story.json --mode stock
  ```
- **Option B3 (Use Your Own Image API)**:
  ```bash
  python <skill-dir>/scripts/fetch_assets.py --project-dir ./<project-dir> --story-json ./<project-dir>/story.json --mode api --provider openai
  # Supports --provider openai / gemini / custom, plus --shot-ids "2,5" for single-shot redraw!
  ```
- **Option B4 (Local Images)**: Place images in `public/media/` and run `--mode local`.

### Stage 4 — Bootstrap Remotion Project + Edge TTS Voiceover & Millisecond SRT
```bash
python <skill-dir>/scripts/init_project.py ./<project-dir>
cd ./<project-dir>
pnpm install   # or npm install

python <skill-dir>/scripts/gen_voiceover_and_srt.py \
  --project-dir ./<project-dir> \
  --story-json ./<project-dir>/story.json \
  --out-srt ./<slug>.srt \
  --voice zh-CN-YunxiNeural \
  --fps 30
```
This writes `src/timeline.json` and **Deliverable #3 (`<slug>.srt`)**.

### Stage 5 — Optional Freesound SFX, Visual QA & Dual Remotion Render
1. Optional SFX: `python <skill-dir>/scripts/sfx.py freesound "<query>" --license cc0` → `cues.json`.
2. Visual QA: `pnpm exec tsc --noEmit` + `pnpm exec remotion still src/index.ts LifeInstanceMain out/qa_1.png --frame=60`.
3. Render both streams from the single composition:
   ```bash
   pnpm exec remotion render src/index.ts LifeInstanceMain out/subtitled_muted.mp4 \
     --codec=h264 --pixel-format=yuv420p --concurrency=4 --muted --props='{"showSubtitles":true}'

   pnpm exec remotion render src/index.ts LifeInstanceMain out/clean_muted.mp4 \
     --codec=h264 --pixel-format=yuv420p --concurrency=4 --muted --props='{"showSubtitles":false}'
   ```

### Stage 6 — `-14 LUFS` Audio Mastering & Verified 3-File Export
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
Verify all 3 deliverables via the printed `ffprobe` report and deliver clickable links to the user.
