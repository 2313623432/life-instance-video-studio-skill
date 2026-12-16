#!/usr/bin/env python3
"""Fast broadcast-grade FFmpeg renderer for Life-Instance Image-to-Video projects.

Renders:
  1. Clean no-subtitle video (smooth Ken Burns motion per 2K storyboard image + fast-cut intro montage)
  2. Subtitled video (burns exact .srt with bold white + thick black outline matching 极简大白脸 style)
  3. Calls master_and_export.py to mux -14 LUFS mastered voiceover + SFX + ducked BGM onto BOTH deliverables
"""

import argparse
import json
import subprocess
from pathlib import Path


def run(cmd: list[str], cwd: Path | None = None):
    print(">>>", " ".join(cmd[:10]), "..." if len(cmd) > 10 else "", flush=True)
    subprocess.run(cmd, cwd=str(cwd) if cwd else None, check=True)


def render_clip(img_path: Path, out_mp4: Path, dur_sec: float, width: int, height: int, fps: int, idx: int):
    frames = max(1, int(round(dur_sec * fps)))
    # Alternate subtle zoom-in vs zoom-out for smooth cinematic Ken Burns without jitter
    if idx % 2 == 0:
        z_expr = f"1.0+0.07*on/{frames}"
    else:
        z_expr = f"1.07-0.07*on/{frames}"
    vf = (
        f"scale={width * 2}:{height * 2}:force_original_aspect_ratio=increase,"
        f"crop={width * 2}:{height * 2},"
        f"zoompan=z='{z_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={width}x{height}:fps={fps},"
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


def render_intro_montage(img_paths: list[Path], out_mp4: Path, total_dur: float, width: int, height: int, fps: int):
    usable = img_paths[: min(6, len(img_paths))]
    seg_dur = total_dur / max(1, len(usable))
    tmp_dir = out_mp4.parent / "intro_segs"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    seg_files: list[Path] = []
    for i, img in enumerate(usable):
        seg = tmp_dir / f"intro_{i:02d}.mp4"
        vf = (
            f"scale={width}:{height}:force_original_aspect_ratio=increase,"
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


def escape_srt_filter_path(p: Path) -> str:
    # Escape Windows drive colon and backslashes for ffmpeg subtitles filter
    s = p.resolve().as_posix()
    return s.replace(":", "\\:").replace("'", "\\'")


def main() -> int:
    parser = argparse.ArgumentParser(description="Fast FFmpeg Image-to-Video renderer + 3-file exporter.")
    parser.add_argument("--project-dir", required=True)
    parser.add_argument("--srt-file", required=True)
    parser.add_argument("--subtitled-out", required=True)
    parser.add_argument("--clean-out", required=True)
    parser.add_argument("--cues-json")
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
    if intro_frames > 0:
        intro_imgs = [
            project / "public" / s["mediaFile"]
            for s in tl["scenes"]
            if s.get("mediaFile") and (project / "public" / s["mediaFile"]).exists()
        ]
        if intro_imgs:
            intro_mp4 = clips_dir / "000_intro.mp4"
            render_intro_montage(intro_imgs, intro_mp4, intro_frames / fps, width, height, fps)
            concat_items.append(intro_mp4)

    # 2. Render each shot clip with smooth Ken Burns
    for idx, sc in enumerate(tl["scenes"]):
        img_path = project / "public" / sc["mediaFile"]
        clip_mp4 = clips_dir / f"{idx + 1:03d}_{sc['key']}.mp4"
        dur_sec = sc["durationFrames"] / fps
        render_clip(img_path, clip_mp4, dur_sec, width, height, fps, idx)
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
    # PlayRes-friendly ASS override matching 极简大白脸 bold white + thick black stroke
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

    # 5. Master audio (-14 LUFS) and remux onto BOTH deliverables via master_and_export.py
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
    if args.cues_json:
        master_cmd += ["--cues-json", args.cues_json]
    if args.bgm_file:
        master_cmd += ["--bgm-file", args.bgm_file]
    if args.mute_clean:
        master_cmd += ["--mute-clean"]

    run(master_cmd)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
