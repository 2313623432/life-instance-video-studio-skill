#!/usr/bin/env python3
"""Image-only storyboard asset fetcher/generator for Life-Instance Video Studio.

Supports fallback modes when Google Flow MCP (Nano Banana 3 free image generation) is not used:
  1. --mode stock  : Auto-download royalty-free HD images (Pexels -> Pixabay -> Wikimedia Commons zero-key)
  2. --mode api    : Generate storyboard images via user's own API (OpenAI-compatible / Gemini Imagen / custom JSON API)
                     Automatically prepends prompts/image_style.md (极简大白脸风格锚定词) to every shot!
  3. --mode local  : Auto-bind existing local images in public/media/ (or --local-dir) to shots

Supports --shot-ids "1,3,5" for single/selected shot redraw (单张重抽) and automatic retries!
"""

import argparse
import base64
import json
import os
import re
import shutil
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


USER_AGENT = "LifeInstanceVideoStudio/2.0 (+https://github.com/2313623432/life-instance-video-studio-skill)"
IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp")


def http_json(url: str, headers: dict[str, str] | None = None, payload: dict | None = None, timeout: int = 90) -> Any:
    hdrs = {"User-Agent": USER_AGENT}
    if headers:
        hdrs.update(headers)
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        hdrs.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=data, headers=hdrs, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_file(url: str, dest: Path, headers: dict[str, str] | None = None, timeout: int = 90) -> Path:
    hdrs = {"User-Agent": USER_AGENT}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(req, timeout=timeout) as resp, open(dest, "wb") as f:
        shutil.copyfileobj(resp, f)
    return dest


def get_nested(obj: Any, dotted_path: str) -> Any:
    cur = obj
    for part in dotted_path.split("."):
        if isinstance(cur, list):
            cur = cur[int(part)]
        elif isinstance(cur, dict):
            cur = cur.get(part)
        else:
            return None
        if cur is None:
            return None
    return cur


def load_image_style_anchor() -> str:
    style_path = Path(__file__).resolve().parent.parent / "prompts" / "image_style.md"
    if style_path.exists():
        return style_path.read_text(encoding="utf-8").strip()
    return ""


# ---------------- STOCK IMAGE MODE (Pexels / Pixabay / Wikimedia Commons) ----------------

def fetch_pexels_photo(query: str, out_base: Path, orientation: str, api_key: str) -> Path | None:
    q = urllib.parse.quote(query)
    p_url = f"https://api.pexels.com/v1/search?query={q}&orientation={orientation}&per_page=5"
    try:
        data = http_json(p_url, headers={"Authorization": api_key})
        photos = data.get("photos") or []
        if photos:
            src = photos[0].get("src", {})
            link = src.get("large2x") or src.get("original") or src.get("large")
            if link:
                return download_file(link, out_base.with_suffix(".jpg"))
    except Exception as exc:
        print(f"  [Pexels] {exc}", flush=True)
    return None


def fetch_pixabay_photo(query: str, out_base: Path, orientation: str, api_key: str) -> Path | None:
    q = urllib.parse.quote(query)
    p_orient = "vertical" if orientation == "portrait" else "horizontal"
    p_url = f"https://pixabay.com/api/?key={api_key}&q={q}&orientation={p_orient}&image_type=photo&per_page=5"
    try:
        data = http_json(p_url)
        hits = data.get("hits") or []
        if hits:
            link = hits[0].get("largeImageURL") or hits[0].get("webformatURL")
            if link:
                return download_file(link, out_base.with_suffix(".jpg"))
    except Exception as exc:
        print(f"  [Pixabay] {exc}", flush=True)
    return None


def fetch_wikimedia_photo(query: str, out_base: Path) -> Path | None:
    q = urllib.parse.quote(query)
    url = (
        "https://commons.wikimedia.org/w/api.php?"
        f"action=query&generator=search&gsrsearch={q}&gsrnamespace=6&gsrlimit=8"
        "&prop=imageinfo&iiprop=url|mime|size&iiurlwidth=1920&format=json"
    )
    try:
        data = http_json(url)
        pages = (data.get("query") or {}).get("pages") or {}
        for _, page in pages.items():
            infos = page.get("imageinfo") or []
            if not infos:
                continue
            info = infos[0]
            mime = info.get("mime", "")
            if mime not in ("image/jpeg", "image/png", "image/webp"):
                continue
            if info.get("width", 0) < 800:
                continue
            link = info.get("thumburl") or info.get("url")
            ext = ".png" if mime == "image/png" else ".jpg"
            if link:
                return download_file(link, out_base.with_suffix(ext))
    except Exception as exc:
        print(f"  [Wikimedia] {exc}", flush=True)
    return None


def fetch_stock_image(query: str, out_base: Path, orientation: str) -> Path | None:
    pexels_key = os.environ.get("PEXELS_API_KEY", "").strip()
    pixabay_key = os.environ.get("PIXABAY_API_KEY", "").strip()
    if pexels_key:
        res = fetch_pexels_photo(query, out_base, orientation, pexels_key)
        if res:
            return res
    if pixabay_key:
        res = fetch_pixabay_photo(query, out_base, orientation, pixabay_key)
        if res:
            return res
    clean_q = re.sub(r"[^a-zA-Z0-9\s]", " ", query)
    words = [w for w in clean_q.split() if len(w) > 2][:4]
    short_q = " ".join(words) or "modern city office night"
    return fetch_wikimedia_photo(short_q, out_base)


# ---------------- OWN IMAGE API MODE (OpenAI / Gemini / Custom) ----------------

def generate_openai_image(prompt: str, out_base: Path, cfg: dict, aspect: str) -> Path:
    api_key = os.environ.get(cfg.get("api_key_env", "OPENAI_API_KEY"), "").strip()
    if not api_key:
        raise RuntimeError(f"Missing environment variable: {cfg.get('api_key_env', 'OPENAI_API_KEY')}")
    base_url = (os.environ.get("OPENAI_BASE_URL") or cfg.get("base_url") or "https://api.openai.com/v1").rstrip("/")
    model = cfg.get("model", "gpt-image-1")
    if aspect == "16:9":
        default_size = "1792x1024" if model == "dall-e-3" else "1536x1024"
    elif aspect == "1:1":
        default_size = "1024x1024"
    else:
        default_size = "1024x1792" if model == "dall-e-3" else "1024x1536"
    size = cfg.get("size", default_size)

    payload: dict[str, Any] = {"model": model, "prompt": prompt, "size": size, "n": 1}
    data = http_json(
        f"{base_url}/images/generations",
        headers={"Authorization": f"Bearer {api_key}"},
        payload=payload,
        timeout=120,
    )
    item = (data.get("data") or [{}])[0]
    if item.get("b64_json"):
        dest = out_base.with_suffix(".png")
        dest.write_bytes(base64.b64decode(item["b64_json"]))
        return dest
    if item.get("url"):
        return download_file(item["url"], out_base.with_suffix(".png"))
    raise RuntimeError(f"Unexpected OpenAI image response: {data}")


def generate_gemini_imagen(prompt: str, out_base: Path, cfg: dict, aspect: str) -> Path:
    api_key = os.environ.get(cfg.get("api_key_env", "GEMINI_API_KEY"), "").strip()
    if not api_key:
        raise RuntimeError(f"Missing environment variable: {cfg.get('api_key_env', 'GEMINI_API_KEY')}")
    model = cfg.get("model", "imagen-3.0-generate-002")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:predict?key={api_key}"
    payload = {
        "instances": [{"prompt": prompt}],
        "parameters": {"sampleCount": 1, "aspectRatio": aspect},
    }
    data = http_json(url, payload=payload, timeout=120)
    preds = data.get("predictions") or []
    if not preds or not preds[0].get("bytesBase64Encoded"):
        raise RuntimeError(f"Unexpected Gemini Imagen response: {data}")
    dest = out_base.with_suffix(".png")
    dest.write_bytes(base64.b64decode(preds[0]["bytesBase64Encoded"]))
    return dest


def generate_custom_api(prompt: str, out_base: Path, cfg: dict, aspect: str) -> Path:
    endpoint = cfg.get("endpoint")
    if not endpoint:
        raise RuntimeError("Custom API config requires 'endpoint'.")
    api_key = os.environ.get(cfg.get("api_key_env", "CUSTOM_MEDIA_API_KEY"), "").strip()
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    payload = {"model": cfg.get("model", ""), "prompt": prompt, "aspect_ratio": aspect}
    data = http_json(endpoint, headers=headers, payload=payload, timeout=150)

    b64_val = get_nested(data, cfg.get("response_b64_field", "data.0.b64_json"))
    if b64_val:
        dest = out_base.with_suffix(".png")
        dest.write_bytes(base64.b64decode(b64_val))
        return dest

    url_val = get_nested(data, cfg.get("response_url_field", "data.0.url"))
    if url_val:
        return download_file(str(url_val), out_base.with_suffix(".png"))

    raise RuntimeError(f"Could not extract image URL or base64 from custom API response: {data}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch or generate storyboard images for Life-Instance shots.")
    parser.add_argument("--project-dir", required=True, help="Remotion project directory.")
    parser.add_argument("--story-json", required=True, help="Path to story.json.")
    parser.add_argument("--mode", choices=["stock", "api", "local"], required=True, help="Image acquisition mode.")
    parser.add_argument("--provider", choices=["openai", "gemini", "custom"], default="openai", help="API provider for --mode api.")
    parser.add_argument("--api-config", help="Optional JSON config file for --mode api.")
    parser.add_argument("--local-dir", help="Optional local image directory for --mode local.")
    parser.add_argument("--shot-ids", help="Optional comma-separated shot IDs to redraw (e.g. '2,5').")
    parser.add_argument("--retries", type=int, default=2, help="Auto retries per failed shot.")
    parser.add_argument("--overwrite", action="store_true", help="Re-generate even if image already exists.")
    args = parser.parse_args()

    project = Path(args.project_dir).expanduser().resolve()
    media_dir = project / "public" / "media"
    media_dir.mkdir(parents=True, exist_ok=True)

    story_path = Path(args.story_json).expanduser().resolve()
    story_data = json.loads(story_path.read_text(encoding="utf-8"))
    shots = story_data.get("shots") or story_data.get("scenes") or []
    aspect = story_data.get("aspect_ratio", "9:16")
    orientation = "landscape" if aspect == "16:9" else "portrait"

    target_ids: set[int] | None = None
    if args.shot_ids:
        target_ids = {int(x.strip()) for x in args.shot_ids.split(",") if x.strip()}

    style_anchor = load_image_style_anchor()
    api_cfg_all: dict = {}
    if args.api_config:
        api_cfg_all = json.loads(Path(args.api_config).read_text(encoding="utf-8"))
    provider_cfg = api_cfg_all.get(args.provider, {})

    local_files: list[Path] = []
    if args.mode == "local":
        src_dir = Path(args.local_dir).expanduser().resolve() if args.local_dir else media_dir
        local_files = sorted([p for p in src_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS])

    for i, sh in enumerate(shots, 1):
        sid = int(sh.get("id", i))
        if target_ids is not None and sid not in target_ids:
            continue
        key = sh.get("key") or f"shot_{sid:03d}"
        out_base = media_dir / key

        existing = next((p for p in media_dir.glob(f"{key}.*") if p.suffix.lower() in IMAGE_EXTS), None)
        if existing and not args.overwrite and target_ids is None:
            sh["mediaFile"] = f"media/{existing.name}"
            print(f"[{key}] Using existing image: {existing.name}", flush=True)
            continue

        result: Path | None = None
        for attempt in range(args.retries + 1):
            try:
                if args.mode == "local":
                    if i - 1 < len(local_files):
                        src = local_files[i - 1]
                        dst = out_base.with_suffix(src.suffix.lower())
                        if src.resolve() != dst.resolve():
                            shutil.copy2(src, dst)
                        result = dst
                elif args.mode == "stock":
                    query = sh.get("stock_query") or sh.get("image_prompt") or sh.get("visual") or "modern city scene"
                    print(f"[{key}] Searching stock image (attempt {attempt + 1})...", flush=True)
                    result = fetch_stock_image(query, out_base, orientation)
                elif args.mode == "api":
                    raw_prompt = sh.get("image_prompt") or sh.get("visual") or sh.get("voiceover")
                    full_prompt = f"{style_anchor}\n\n当前分镜画面：{raw_prompt}\n严禁出现任何可读文字、Logo或水印。" if style_anchor else raw_prompt
                    print(f"[{key}] Generating image via {args.provider} API (attempt {attempt + 1})...", flush=True)
                    if args.provider == "openai":
                        result = generate_openai_image(full_prompt, out_base, provider_cfg, aspect)
                    elif args.provider == "gemini":
                        result = generate_gemini_imagen(full_prompt, out_base, provider_cfg, aspect)
                    elif args.provider == "custom":
                        result = generate_custom_api(full_prompt, out_base, provider_cfg, aspect)
                if result and result.exists():
                    break
            except Exception as exc:
                print(f"[{key}] Attempt {attempt + 1} failed: {exc}", flush=True)
                time.sleep(1.5)

        if result and result.exists():
            sh["mediaFile"] = f"media/{result.name}"
            print(f"[{key}] Saved -> {sh['mediaFile']}", flush=True)
        else:
            print(f"[{key}] WARNING: Image acquisition failed.", flush=True)

    story_path.write_text(json.dumps(story_data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Updated {story_path} with image paths.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
