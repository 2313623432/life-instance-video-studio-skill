#!/usr/bin/env python3
"""Fast broadcast-grade FFmpeg renderer for Life-Instance Image-to-Video projects.

Features:
  - Enforces `--max-shot-sec` (default 5.0s): automatically splits longer scenes into <=5s
    visually distinct camera framings (Wide -> Punch-in Left Focal -> Opposite Detail/Reaction)
    so the picture ALWAYS changes at least every 5 seconds!
  - Opening fast-cut montage (first 1.5s rapid 6-image flash-cut) + automatic synced SFX cues
    (paper-flip / camera-shutter / fast-whoosh + cinematic impact boom at 1.5s)!
  - Burns exact .srt with bold white + thick black outline matching 极简大白脸 style
  - Calls master_and_export.py to mux -14 LUFS mastered voiceover + SFX + ducked BGM onto BOTH deliverables
"""

import argparse
import json
import math
import subprocess
from pathlib import Path


def run(cmd: list[str], cwd: Path | None = None):
    print(">>>", " ".join(cmd[:10]), "..." if len(cmd) > 10 else "", flush=True)
    subprocess.run(cmd, cwd=str(cwd) if cwd else None, check=True)


def render_subshot(
    img_path: Path,
    out_mp4: Path,
    dur_sec: float,
    width: int,
    height: int,
    fps: int,
    shot_idx: int,
    sub_idx: int,
):
    frames = max(1, int(round(dur_sec * fps)))
    # Distinct camera framing per sub-shot so every <=5s cut is unmistakably dynamic!
    variant = (shot_idx + sub_idx) % 4
    if sub_idx == 0:
        # Wide establishing slow push-in or pull-out
        if shot_idx % 2 == 0:
            z_expr = f"1.0+0.09*on/{frames}"
        else:
            z_expr = f"1.09-0.09*on/{frames}"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih/2-(ih/zoom/2)"
    elif variant == 1:
        # Punch-in upper-left focal close-up (protagonist / expression)
        z_expr = f"1.32+0.10*on/{frames}"
        x_expr = "iw*0.36-(iw/zoom/2)"
        y_expr = "ih*0.42-(ih/zoom/2)"
    elif variant == 2:
        # Punch-in upper-right reaction / detail pull-back
        z_expr = f"1.40-0.10*on/{frames}"
        x_expr = "iw*0.64-(iw/zoom/2)"
        y_expr = "ih*0.44-(ih/zoom/2)"
    else:
        # Dramatic center-high push-in
        z_expr = f"1.26+0.12*on/{frames}"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih*0.38-(ih/zoom/2)"

    vf = (
        f"scale={width * 2}:{height * 2}:force_original_aspect_ratio=increase,"
        f"crop={width * 2}:{height * 2},"
        f"zoompan=z='{z_expr}':x='max(0,min(iw-iw/zoom,{x_expr}))':y='max(0,min(ih-ih/zoom,{y_expr}))':d={frames}:s={width}x{height}:fps={fps},"
        f"format=yuv420p"
    )
    run(
        [
            "ffmpeg",
            "-y",
            "-loop",
            "1",
            "-i",
            str(img_path),
            "-vf",
            vf,
            "-t",
            f"{dur_sec:.3f}",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "20",
            "-pix_fmt",
            "yuv420p",
            "-an",
            str(out_mp4),
        ]
    )


def render_intro_montage(
    img_paths: list[Path],
    out_mp4: Path,
    total_dur: float,
    width: int,
    height: int,
    fps: int,
) -> list[float]:
    usable = img_paths[: min(6, len(img_paths))]
    seg_dur = total_dur / max(1, len(usable))
    tmp_dir = out_mp4.parent / "intro_segs"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    seg_files: list[Path] = []
    cut_times: list[float] = []
    for i, img in enumerate(usable):
        cut_times.append(round(i * seg_dur, 3))
        seg = tmp_dir / f"intro_{i:02d}.mp4"
        # Slight alternating scale punch for crisp fast-cut energy
        scale_factor = 1.06 if i % 2 == 0 else 1.12
        sw = int(round(width * scale_factor))
        sh = int(round(height * scale_factor))
        vf = (
            f"scale={sw}:{sh}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},setsar=1,format=yuv420p"
        )
        run(
            [
                "ffmpeg",
                "-y",
                "-loop",
                "1",
                "-i",
                str(img),
                "-vf",
                vf,
                "-t",
                f"{seg_dur:.3f}",
                "-r",
                str(fps),
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "20",
                "-pix_fmt",
                "yuv420p",
                "-an",
                str(seg),
            ]
        )
        seg_files.append(seg)

    concat_txt = tmp_dir / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in seg_files), encoding="utf-8")
    run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_txt),
            "-c",
            "copy",
            str(out_mp4),
        ]
    )
    return cut_times


def build_auto_sfx_cues(
    project: Path,
    intro_cut_times: list[float],
    intro_end_sec: float,
    scene_start_secs: list[float],
) -> Path | None:
    sfx_dir = project / "public" / "audio" / "freesound"
    if not sfx_dir.exists():
        return None

    def find_sfx(keywords: list[str]) -> str | None:
        for p in sorted(sfx_dir.iterdir()):
            name = p.name.lower()
            if any(k in name for k in keywords):
                return f"audio/freesound/{p.name}"
        return None

    flip = find_sfx(["paper-flip", "flip"])
    shutter = find_sfx(["shutter", "click"])
    whoosh = find_sfx(["fastwhoosh", "quick-woosh", "whoosh", "woosh"])
    impact = find_sfx(["impact", "boom"])
    chime = find_sfx(["victory", "chime"])

    cues: list[dict] = []
    # 1. Opening fast-cut montage SFX on EVERY cut + impact hit at montage end
    for idx, t in enumerate(intro_cut_times):
        f = flip if (idx % 2 == 0 and flip) else (shutter or whoosh or flip)
        if f:
            cues.append({"file": f, "time": t, "gain": 0.62, "trim": 0.30})
    if impact and intro_end_sec > 0:
        cues.append({"file": impact, "time": max(0.0, intro_end_sec - 0.08), "gain": 0.55, "trim": 1.4})

    # 2. Crisp transition whoosh on every scene switch
    for idx, t in enumerate(scene_start_secs[1:], 1):
        if whoosh:
            cues.append({"file": whoosh, "time": max(0.0, t - 0.12), "gain": 0.32, "trim": 0.45})
        if idx in (len(scene_start_secs) - 1, len(scene_start_secs) - 4) and chime:
            cues.append({"file": chime, "time": t, "gain": 0.28, "trim": 1.0})

    if not cues:
        return None
    out_path = project / "cues_auto.json"
    out_path.write_text(json.dumps(cues, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Generated {len(cues)} synced SFX cues -> {out_path}", flush=True)
    return out_path


def escape_srt_filter_path(p: Path) -> str:
    s = p.resolve().as_posix()
    return s.replace(":", "\\:").replace("'", "\\'")


def main() -> int:
    parser = argparse.ArgumentParser(description="Fast FFmpeg Image-to-Video renderer + 3-file exporter.")
    parser.add_argument("--project-dir", required=True)
    parser.add_argument("--srt-file", required=True)
    parser.add_argument("--subtitled-out", required=True)
    parser.add_argument("--clean-out", required=True)
    parser.add_argument("--max-shot-sec", type=float, default=5.0, help="Max seconds before forcing a visual cut (default 5.0s).")
    parser.add_argument("--cues-json", help="Optional custom cues.json; auto-generated from public/audio/freesound if omitted.")
    parser.add_argument("--bgm-file")
    parser.add_argument("--mute-clean", action="store_true")
    args = parser.parse_args()

    project = Path(args.project_dir).expanduser().resolve()
    tl = json.loads((project / "src" / "timeline.json").read_text(encoding="utf-8-sig"))
    fps = int(tl["fps"])
    width = int(tl["width"])
    height = int(tl["height"])

    clips_dir = project / "out" / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)
    concat_items: list[Path] = []

    # 1. Optional intro fast-cut montage
    intro_frames = int(tl.get("meta", {}).get("introDurationFrames", 0))
    intro_cut_times: list[float] = []
    intro_dur = intro_frames / fps
    if intro_frames > 0:
        intro_imgs = [
            project / "public" / s["mediaFile"]
            for s in tl["scenes"]
            if s.get("mediaFile") and (project / "public" / s["mediaFile"]).exists()
        ]
        if intro_imgs:
            intro_mp4 = clips_dir / "000_intro.mp4"
            intro_cut_times = render_intro_montage(intro_imgs, intro_mp4, intro_dur, width, height, fps)
            concat_items.append(intro_mp4)

    # 2. Render each shot, auto-splitting any shot > max_shot_sec into <=5s dynamic camera cuts
    scene_start_secs: list[float] = []
    for idx, sc in enumerate(tl["scenes"]):
        img_path = project / "public" / sc["mediaFile"]
        dur_sec = sc["durationFrames"] / fps
        scene_start_secs.append(sc["startFrame"] / fps)

        n_parts = max(1, int(math.ceil(dur_sec / max(1.0, args.max_shot_sec))))
        sub_dur = dur_sec / n_parts
        for sub_idx in range(n_parts):
            clip_mp4 = clips_dir / f"{idx + 1:03d}_{sc['key']}_p{sub_idx + 1}.mp4"
            render_subshot(img_path, clip_mp4, sub_dur, width, height, fps, idx, sub_idx)
            concat_items.append(clip_mp4)

    # 3. Concatenate into clean_muted.mp4
    clean_muted = project / "out" / "clean_muted.mp4"
    concat_txt = clips_dir / "all_concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in concat_items), encoding="utf-8")
    run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_txt),
            "-c",
            "copy",
            str(clean_muted),
        ]
    )

    # 4. Burn bold white-with-black-outline subtitles -> subtitled_muted.mp4
    sub_muted = project / "out" / "subtitled_muted.mp4"
    srt_escaped = escape_srt_filter_path(Path(args.srt_file))
    font_size = 18 if height > width else 22
    margin_v = 56 if height > width else 24
    force_style = (
        f"FontName=Microsoft YaHei,FontSize={font_size},Bold=1,"
        f"PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BackColour=&H64000000,"
        f"BorderStyle=1,Outline=2.5,Shadow=1,Alignment=2,MarginV={margin_v},MarginL=24,MarginR=24"
    )
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(clean_muted),
            "-vf",
            f"subtitles='{srt_escaped}':charenc=UTF-8:force_style='{force_style}'",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "20",
            "-pix_fmt",
            "yuv420p",
            "-an",
            str(sub_muted),
        ]
    )

    # 5. Auto-build synced SFX cues if not supplied
    cues_path = args.cues_json
    if not cues_path:
        auto_cues = build_auto_sfx_cues(project, intro_cut_times, intro_dur, scene_start_secs)
        if auto_cues:
            cues_path = str(auto_cues)

    # 6. Master audio (-14 LUFS) and remux onto BOTH deliverables via master_and_export.py
    master_script = Path(__file__).resolve().parent / "master_and_export.py"
    master_cmd = [
        "python",
        str(master_script),
        "--project-dir",
        str(project),
        "--subtitled-in",
        str(sub_muted),
        "--subtitled-out",
        str(Path(args.subtitled_out).expanduser().resolve()),
        "--clean-in",
        str(clean_muted),
        "--clean-out",
        str(Path(args.clean_out).expanduser().resolve()),
        "--srt-file",
        str(Path(args.srt_file).expanduser().resolve()),
    ]
    if cues_path:
        master_cmd += ["--cues-json", cues_path]
    if args.bgm_file:
        master_cmd += ["--bgm-file", args.bgm_file]
    if args.mute_clean:
        master_cmd += ["--mute-clean"]

    run(master_cmd)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
