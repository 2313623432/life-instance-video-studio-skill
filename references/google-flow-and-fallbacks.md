# Google Flow MCP (0-Credit 2K Images) & Multi-Source Fallback Guide

`life-instance-video-studio` is an **Image-to-Video** workflow (matching `mobixiong/rensheng-fuben`). It generates consistent **极简大白脸 (minimalist white-faced cartoon)** storyboard images and animates them in Remotion.

---

## Tier 1 (Preferred · 0 Credits): Google Flow MCP (`flow`)

Google Flow MCP ([GTAI-1/flow-mcp](https://github.com/GTAI-1/flow-mcp)) uses **Nano Banana 3** for `type: "image"`, which costs **0 credits (FREE)** and outputs crisp 2K illustrations!

### Exact MCP Call Sequence

1. **Check Session**: Call `flow_status`.
   - If `inProject: false`, call `flow_new_project`.
2. **Build Each Image Prompt**:
   - Combine `prompts/image_style.md` (verbatim style & 极简大白脸 character anchor) + each shot's optimized `image_prompt` (`prompts/image_prompt_improve.md`).
   - Enforce mid/wide framing (character <= 1/3 of frame), interspersed pure-environment empty shots (空镜), and **zero readable text/logos/watermarks**.
3. **Generate All Storyboard Images in Batches (`type: "image"`, 0 credits)**:
   ```json
   {
     "project": "LifeInstance_Topic",
     "scenes": [
       {
         "type": "image",
         "aspect_ratio": "9:16",
         "reference_images": ["<abs-path>/assets/references/protagonist-dabailian-ref.jpg"],
         "prompt": "<style anchor + shot 1 visual description, no text>"
       },
       {
         "type": "image",
         "aspect_ratio": "9:16",
         "reference_previous": true,
         "prompt": "<style anchor + shot 2 visual description, no text>"
       }
     ]
   }
   ```
4. **Wait & Auto-Retry Failed Shots**:
   - Call `flow_wait` until `finished: true`.
   - If any shot fails or violates safety filters, rewrite that shot's prompt using `prompts/image_prompt_improve.md` and call `flow_retry` (or regenerate that single shot).
5. **Place into Project**:
   - Copy downloaded images to `<project-dir>/public/media/shot_001.png`, `shot_002.png`, ...

---

## Tier 2: Auto-Install `flow-mcp` OR Auto-Download Stock Images

When `flow_status` is unavailable:

### Option B1: One-Click Install `flow-mcp`
```bash
python <skill-dir>/scripts/setup_flow_mcp.py
```
Clones `GTAI-1/flow-mcp`, builds it, registers it in `~/.gemini/antigravity/mcp_config.json`, and prints the one-time `npm run login` command.

### Option B2: Auto-Download Royalty-Free Stock Images (`--mode stock`)
```bash
python <skill-dir>/scripts/fetch_assets.py \
  --project-dir ./my-project \
  --story-json ./my-project/story.json \
  --mode stock
```
Fallback chain: **Pexels** (`PEXELS_API_KEY`) → **Pixabay** (`PIXABAY_API_KEY`) → **Wikimedia Commons** (zero API key required).

---

## Tier 3: Use Your Own Image API (`--mode api`)

Automatically prepends `prompts/image_style.md` to every shot and supports **single-shot redraw (`--shot-ids "2,5"`)** + automatic retries:

```bash
# OpenAI-compatible Images API (gpt-image-1 / dall-e-3 / Flux / SiliconFlow / NewAPI)
export OPENAI_API_KEY="sk-..."
export OPENAI_BASE_URL="https://api.openai.com/v1"
python <skill-dir>/scripts/fetch_assets.py --project-dir ./my-project --story-json ./my-project/story.json --mode api --provider openai

# Google Gemini Imagen API
export GEMINI_API_KEY="AIza..."
python <skill-dir>/scripts/fetch_assets.py --project-dir ./my-project --story-json ./my-project/story.json --mode api --provider gemini

# Custom JSON API
python <skill-dir>/scripts/fetch_assets.py --project-dir ./my-project --story-json ./my-project/story.json --mode api --provider custom --api-config ./my-project/api_config.json
```
