# Google Flow MCP & Multi-Source Fallback Asset Guide

This skill uses a **3-tier asset acquisition architecture** so every user can generate high-consistency **极简大白脸 (minimalist white-faced cartoon)** videos whether or not they have Google Flow MCP installed.

---

## Tier 1 (Preferred): Google Flow MCP (`flow`)

Google Flow MCP ([GTAI-1/flow-mcp](https://github.com/GTAI-1/flow-mcp)) drives `flow.google.com` using your own Google account's daily Flow credits (50 free credits/day; Pro plans unlock more credits + free 1080p upscaled downloads).

### Exact MCP Call Sequence

1. **Check Session**:
   - Call `flow_status`
   - Verify logged-in status, plan, and remaining credits.
2. **Create Project**:
   - Call `flow_new_project` with a descriptive project name (e.g. `LifeInstance_RideShare`).
3. **Lock the 极简大白脸 Protagonist (FREE — 0 credits)**:
   - Call `flow_character`:
     - `name`: `"Protagonist"`
     - `image`: `<absolute-path-to-skill>/assets/references/protagonist-dabailian-ref.jpg`
     - `look`: `"A minimalist 2D cartoon protagonist with an oversized pure-white filled circular head, thick clean black ink outline, two small solid black oval eyes, expressive simple black eyebrow strokes and short curved mouth, no nose, no hair, wearing a dark charcoal cel-shaded zip-up jacket over a white collar, simple rounded white hands."`
4. **Queue Scene Generation**:
   - Always calculate and report estimated credits to the user before spending!
   - Video pricing reference in Flow:
     - `Omni 1.2 Flash` (720p): ~3 credits/sec up to 10s (30 credits for 10s), 360p is 1/3 cost.
     - `Veo 3.1 - Lite`: ~10 credits/clip.
     - **Images (`type: "image"`, Nano Banana 3)**: **0 credits (FREE!)** — great for zero-cost high-consistency storyboards animated with Ken Burns in Remotion!
   - Call `flow_generate`:
     ```json
     {
       "project": "LifeInstance_RideShare",
       "scenes": [
         {
           "type": "video",
           "model": "Veo 3.1 - Lite",
           "aspect_ratio": "16:9",
           "on_screen_text": false,
           "reference_images": ["asset:Protagonist"],
           "download_quality": "upscaled",
           "max_credits": 25,
           "prompt": "<100% verbatim reference-contract English prompt>"
         }
       ]
     }
     ```
5. **Wait & Download**:
   - Call `flow_wait` repeatedly until `finished: true`.
   - If any clip needs 1080p download later, call `flow_download` with `quality: "upscaled"`.
   - Copy downloaded files into `<project-dir>/public/media/scene1.mp4`, `scene2.mp4`, etc.

---

## Tier 2: Auto-Install `flow-mcp` OR Auto-Download Stock Media

When `flow_status` is unavailable (Flow MCP not installed):

### Option B1: One-Click Install `flow-mcp`
```bash
python <skill-dir>/scripts/setup_flow_mcp.py
```
- Clones `https://github.com/GTAI-1/flow-mcp.git` into `~/flow-mcp` (outside OneDrive/Desktop).
- Runs `npm install && npm run build`.
- Automatically merges the `flow` entry into `~/.gemini/antigravity/mcp_config.json`.
- Prompts the user to run `npm run login` once in Chrome and reload MCP servers.

### Option B2: Auto-Download Royalty-Free Stock Media (`--mode stock`)
```bash
python <skill-dir>/scripts/fetch_assets.py \
  --project-dir ./my-life-instance \
  --script-json ./my-life-instance/script.json \
  --mode stock
```
Fallback chain inside `--mode stock`:
1. **Pexels HD Video / Photo** (if `PEXELS_API_KEY` is set — free key from pexels.com/api)
2. **Pixabay HD Video / Photo** (if `PIXABAY_API_KEY` is set — free key from pixabay.com/api/docs)
3. **Wikimedia Commons High-Res Photo** (zero API key required — always works out of the box!)

---

## Tier 3: Bring Your Own API (`--mode api`)

Supports generating scene visuals directly with your own API keys while still reusing the **100% verbatim reference prompts**:

### 1. OpenAI-Compatible Image API (OpenAI / Flux / SiliconFlow / OneAPI / NewAPI)
```bash
export OPENAI_API_KEY="sk-..."
# Optional custom relay:
export OPENAI_BASE_URL="https://api.openai.com/v1"

python <skill-dir>/scripts/fetch_assets.py \
  --project-dir ./my-life-instance \
  --script-json ./my-life-instance/script.json \
  --mode api --provider openai
```

### 2. Google Gemini Imagen API
```bash
export GEMINI_API_KEY="AIza..."

python <skill-dir>/scripts/fetch_assets.py \
  --project-dir ./my-life-instance \
  --script-json ./my-life-instance/script.json \
  --mode api --provider gemini
```

### 3. Custom JSON API (Kling / Jimeng / Runway / Luma / Volcengine)
Edit `api_config.json` (copied from `api_config.example.json`) and run:
```bash
export CUSTOM_MEDIA_API_KEY="..."

python <skill-dir>/scripts/fetch_assets.py \
  --project-dir ./my-life-instance \
  --script-json ./my-life-instance/script.json \
  --mode api --provider custom --api-config ./my-life-instance/api_config.json
```
