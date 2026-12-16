#!/usr/bin/env python3
"""Generate Chinese TTS voiceover (edge-tts), millisecond-accurate .srt subtitles,
and Remotion src/timeline.json from a rensheng-fuben story.json.

Supports:
- Exact mobixiong/rensheng-fuben schema: {title, style_preset, aspect_ratio, intro_template, shots: [{id, voiceover, subtitle_chunks, ...}]}
- WordBoundary / SentenceBoundary speech-aligned timestamps
- Default 9:16 (1080x1920), plus 16:9 (1920x1080) and 1:1 (1440x1440)
- Optional intro fast-cut template offset (page_flip / unfold / horizontal_feather / vertical_feather / staircase_mask)
"""

import argparse
import asyncio
import json
import math
import re
import subprocess
from pathlib import Path


IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp")


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=nw=1:nk=1",
            str(path),
        ]
    )
    return float(out.decode().strip())


def split_caption(text: str, max_len: int = 16) -> list[str]:
    parts = [s.strip() for s in re.split(r"(?<=[，。；：！？,.;!?])", text) if s.strip()]
    out: list[str] = []
    cur = ""
    for p in parts:
        if len(cur) + len(p) > max_len and cur:
            out.append(cur)
            cur = p
        else:
            cur += p
    if cur:
        out.append(cur)
    return out or [text]


def strip_punct(s: str) -> str:
    return re.sub(r"[\s，。；：！？、,.!?;:\-\"'\u201c\u201d\u2018\u2019（）()【】\[\]]+", "", s)


def fmt_srt_time(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000)))
    h = ms_total // 3600000
    ms_total %= 3600000
    m = ms_total // 60000
    ms_total %= 60000
    s = ms_total // 1000
    ms = ms_total % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def resolve_size(aspect: str) -> tuple[int, int]:
    a = (aspect or "9:16").strip()
    if a in ("16:9", "16 / 9"):
        return 1920, 1080
    if a in ("1:1", "1 / 1"):
        return 1440, 1440
    return 1080, 1920


async def synth_scene(text: str, out_path: Path, voice: str, rate: str) -> list[dict]:
    import edge_tts

    for attempt in range(4):
        try:
            comm = edge_tts.Communicate(text, voice, rate=rate)
            boundaries: list[dict] = []
            with open(out_path, "wb") as audio_file:
                async for chunk in comm.stream():
                    ctype = chunk.get("type")
                    if ctype == "audio":
                        audio_file.write(chunk["data"])
                    elif ctype in ("WordBoundary", "SentenceBoundary"):
                        offset_sec = float(chunk["offset"]) / 10_000_000.0
                        dur_sec = float(chunk["duration"]) / 10_000_000.0
                        boundaries.append(
                            {
                                "type": ctype,
                                "text": chunk.get("text", ""),
                                "start": offset_sec,
                                "end": offset_sec + dur_sec,
                            }
                        )
            return boundaries
        except Exception as exc:
            print(f"TTS retry {out_path.name} (attempt {attempt + 1}): {exc}", flush=True)
            if attempt == 3:
                raise
            await asyncio.sleep(1.0)
    return []


async def synth_all(shots: list[dict], audio_dir: Path, voice: str, rate: str) -> list[list[dict]]:
    all_bounds: list[list[dict]] = []
    for idx, sh in enumerate(shots, 1):
        sid = int(sh.get("id", idx))
        key = sh.get("key") or f"shot_{sid:03d}"
        out_path = audio_dir / f"{key}.mp3"
        vo = (sh.get("voiceover") or sh.get("text") or "").strip()
        bounds = await synth_scene(vo, out_path, voice, rate)
        all_bounds.append(bounds)
    return all_bounds


def align_chunks_to_boundaries(
    chunks: list[str],
    boundaries: list[dict],
    scene_start_sec: float,
    audio_dur: float,
) -> list[tuple[float, float, str]]:
    word_events = [b for b in boundaries if b["type"] == "WordBoundary" and strip_punct(b["text"])]
    if word_events:
        char_times: list[tuple[float, float]] = []
        for ev in word_events:
            clean = strip_punct(ev["text"])
            n = max(1, len(clean))
            span = max(0.01, ev["end"] - ev["start"])
            for ci in range(n):
                c_start = ev["start"] + span * (ci / n)
                c_end = ev["start"] + span * ((ci + 1) / n)
                char_times.append((c_start, c_end))

        total_chunk_chars = sum(max(1, len(strip_punct(c))) for c in chunks)
        if char_times and abs(len(char_times) - total_chunk_chars) <= max(6, int(total_chunk_chars * 0.25)):
            results: list[tuple[float, float, str]] = []
            cursor_idx = 0
            for ci, chunk in enumerate(chunks):
                clen = max(1, len(strip_punct(chunk)))
                start_idx = min(cursor_idx, len(char_times) - 1)
                end_idx = (
                    len(char_times) - 1
                    if ci == len(chunks) - 1
                    else min(len(char_times) - 1, start_idx + clen - 1)
                )
                s_t = scene_start_sec + char_times[start_idx][0]
                e_t = scene_start_sec + char_times[end_idx][1]
                if ci == len(chunks) - 1:
                    e_t = max(e_t, scene_start_sec + min(audio_dur, char_times[-1][1] + 0.08))
                if results and s_t < results[-1][1]:
                    s_t = results[-1][1]
                e_t = max(e_t, s_t + 0.2)
                results.append((s_t, e_t, chunk))
                cursor_idx = end_idx + 1
            return results

    total_chars = max(1, sum(len(c) for c in chunks))
    cursor = scene_start_sec
    results = []
    for ci, chunk in enumerate(chunks):
        span = audio_dur * (len(chunk) / total_chars)
        end = scene_start_sec + audio_dur if ci == len(chunks) - 1 else cursor + span
        results.append((cursor, end, chunk))
        cursor = end
    return results


def discover_image(project: Path, key: str, sid: int, existing_rel: str | None) -> str:
    if existing_rel:
        p = project / "public" / existing_rel
        if p.exists():
            return existing_rel.replace("\\", "/")

    media_dir = project / "public" / "media"
    if media_dir.exists():
        candidates = [key, f"shot_{sid:03d}", f"scene{sid}", f"{sid:02d}", f"{sid:03d}", f"{sid}"]
        for name in candidates:
            for ext in IMAGE_EXTS:
                cand = media_dir / f"{name}{ext}"
                if cand.exists():
                    return f"media/{cand.name}"
    return ""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate TTS voiceover, accurate .srt, and timeline.json.")
    parser.add_argument("--project-dir", required=True, help="Remotion project directory.")
    parser.add_argument("--story-json", required=True, help="Path to story.json (mobixiong/rensheng-fuben schema).")
    parser.add_argument("--out-srt", required=True, help="Output .srt subtitle path.")
    parser.add_argument("--voice", default="zh-CN-YunxiNeural", help="edge-tts voice name.")
    parser.add_argument("--rate", default="+6%", help="Base speaking rate (e.g. +0%%, +6%%, +12%%).")
    parser.add_argument("--max-seconds", type=float, default=0.0, help="Optional hard duration cap (0 = natural pace).")
    parser.add_argument("--pad", type=float, default=0.18, help="Pause between shots in seconds.")
    parser.add_argument("--fps", type=int, default=30, help="Timeline FPS (default 30).")
    parser.add_argument("--max-line-chars", type=int, default=16, help="Max characters per subtitle line when auto-splitting.")
    args = parser.parse_args()

    project = Path(args.project_dir).expanduser().resolve()
    audio_dir = project / "public" / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    raw = json.loads(Path(args.story_json).read_text(encoding="utf-8"))
    shots = raw.get("shots") or raw.get("scenes") or []
    if not shots:
        raise ValueError("story.json must contain a non-empty 'shots' list.")

    aspect = raw.get("aspect_ratio", "9:16")
    width, height = resolve_size(aspect)
    fps = int(raw.get("fps", args.fps))
    intro_template = raw.get("intro_template", "none")
    intro_frames = int(raw.get("intro_duration_frames", 45 if intro_template != "none" else 0))

    candidate_rates = [args.rate]
    if args.max_seconds > 0:
        for r in ("+12%", "+18%", "+25%", "+32%", "+40%"):
            if r not in candidate_rates:
                candidate_rates.append(r)

    durs: list[float] = []
    all_bounds: list[list[dict]] = []
    chosen_rate = args.rate

    for rate in candidate_rates:
        all_bounds = asyncio.run(synth_all(shots, audio_dir, args.voice, rate))
        durs = []
        for i, sh in enumerate(shots, 1):
            sid = int(sh.get("id", i))
            key = sh.get("key") or f"shot_{sid:03d}"
            durs.append(probe_duration(audio_dir / f"{key}.mp3"))
        total = (intro_frames / fps) + sum(d + args.pad for d in durs)
        print(f"rate={rate} shots={len(durs)} total={round(total, 2)}s", flush=True)
        chosen_rate = rate
        if args.max_seconds <= 0 or total <= args.max_seconds:
            break

    tl_scenes = []
    subtitles = []
    srt_lines: list[str] = []
    start_frame = intro_frames
    sub_idx = 1

    for i, (sh, dur, bounds) in enumerate(zip(shots, durs, all_bounds), 1):
        sid = int(sh.get("id", i))
        key = sh.get("key") or f"shot_{sid:03d}"
        vo = (sh.get("voiceover") or sh.get("text") or "").strip()
        extra = 0.8 if i == len(shots) else 0.0
        dur_frames = int(math.ceil((dur + args.pad + extra) * fps))
        scene_start_sec = start_frame / fps

        media_file = discover_image(project, key, sid, sh.get("mediaFile"))
        highlights = sh.get("highlightWords") or []

        tl_scenes.append(
            {
                "id": sid,
                "key": key,
                "punch": sh.get("punch") or "",
                "voiceover": vo,
                "visual": sh.get("visual") or "",
                "imagePrompt": sh.get("image_prompt") or "",
                "videoPrompt": sh.get("video_prompt") or "",
                "audioFile": f"audio/{key}.mp3",
                "mediaFile": media_file,
                "startFrame": start_frame,
                "durationFrames": dur_frames,
                "audioDurationSec": round(dur, 3),
                "transitionIn": sh.get("transitionIn") or ("none" if i == 1 else "lightDissolve"),
                "highlightWords": highlights,
            }
        )

        # Prefer natural subtitle_chunks from copy_to_story.md when supplied
        raw_chunks = sh.get("subtitle_chunks")
        if isinstance(raw_chunks, list) and any(str(c).strip() for c in raw_chunks):
            chunks = [str(c).strip() for c in raw_chunks if str(c).strip()]
        else:
            chunks = split_caption(vo, max_len=args.max_line_chars)

        aligned = align_chunks_to_boundaries(chunks, bounds, scene_start_sec, dur)
        for s_t, e_t, text_line in aligned:
            sf = int(round(s_t * fps))
            ef = max(sf + 1, int(round(e_t * fps)))
            subtitles.append(
                {
                    "index": sub_idx,
                    "startFrame": sf,
                    "endFrame": ef,
                    "startSec": round(s_t, 3),
                    "endSec": round(e_t, 3),
                    "text": text_line,
                    "highlights": highlights,
                }
            )
            srt_lines.extend(
                [
                    str(sub_idx),
                    f"{fmt_srt_time(s_t)} --> {fmt_srt_time(e_t)}",
                    text_line,
                    "",
                ]
            )
            sub_idx += 1

        start_frame += dur_frames

    timeline = {
        "fps": fps,
        "width": width,
        "height": height,
        "totalFrames": start_frame,
        "rate": chosen_rate,
        "voice": args.voice,
        "meta": {
            "title": raw.get("title") or "人生副本",
            "stylePreset": raw.get("style_preset") or "",
            "introTemplate": intro_template,
            "introDurationFrames": intro_frames,
            "accentColor": "#FFD666",
        },
        "scenes": tl_scenes,
        "subtitles": subtitles,
    }

    tl_path = project / "src" / "timeline.json"
    tl_path.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")

    out_srt = Path(args.out_srt).expanduser().resolve()
    out_srt.parent.mkdir(parents=True, exist_ok=True)
    out_srt.write_text("\n".join(srt_lines), encoding="utf-8")

    print(f"Wrote timeline: {tl_path} ({start_frame} frames / {start_frame / fps:.2f}s @ {fps}fps, {width}x{height})")
    print(f"Wrote accurate SRT: {out_srt} ({sub_idx - 1} cues)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
