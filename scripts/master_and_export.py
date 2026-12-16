#!/usr/bin/env python3
"""Master voiceover + Freesound SFX + sidechain-ducked BGM (-14 LUFS)
and losslessly export BOTH subtitled and clean no-subtitle MP4 deliverables + verify all 3 outputs."""

import argparse
import json
import math
import struct
import subprocess
import wave
from pathlib import Path


def make_cinema_bgm(total_sec: float, out_wav: Path, bpm: float = 96.0) -> Path:
    """Generate a subtle dark-cinematic pulse BGM when no custom BGM file is supplied."""
    sr = 44100
    dur = total_sec + 0.8
    n = int(sr * dur)
    beat_sec = 60.0 / bpm
    # Minor cinematic progression (A minor -> F -> C -> G)
    bass_notes = [55.0, 43.65, 65.41, 49.0]
    pad_chords = [
        (220.0, 261.63, 329.63),
        (174.61, 220.0, 261.63),
        (130.81, 196.0, 261.63),
        (196.0, 246.94, 293.66),
    ]
    out = []
    for i in range(n):
        t = i / sr
        beat = t / beat_sec
        bar = int(beat // 4) % len(bass_notes)
        b_in = beat % 1.0

        # Deep cinema heartbeat pulse
        sub_f = 40.0 + 36.0 * math.exp(-b_in * 12.0)
        pulse = math.sin(2 * math.pi * sub_f * (b_in * beat_sec)) * math.exp(-b_in * 6.5) * 0.24

        # Warm evolving string pad
        bf = bass_notes[bar]
        bass = (math.sin(2 * math.pi * bf * t) + 0.3 * math.sin(2 * math.pi * bf * 2 * t)) * 0.14
        chord = pad_chords[bar]
        shimmer = sum(math.sin(2 * math.pi * f * t) for f in chord) * 0.045

        env = min(1.0, t / 1.5) * min(1.0, max(0.0, (dur - t) / 1.8))
        out.append((pulse + bass + shimmer) * env)

    with wave.open(str(out_wav), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(
            b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s)) * 32767)) for s in out)
        )
    return out_wav


def ffprobe_summary(path: Path) -> str:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate",
        "-of",
        "json",
        str(path),
    ]
    raw = subprocess.check_output(cmd).decode("utf-8")
    info = json.loads(raw)
    dur = float(info.get("format", {}).get("duration", 0))
    size_mb = int(info.get("format", {}).get("size", 0)) / (1024 * 1024)
    streams = info.get("streams", [])
    v_str = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_str = next((s for s in streams if s.get("codec_type") == "audio"), None)
    v_desc = f"{v_str['codec_name']} {v_str['width']}x{v_str['height']} @{v_str['r_frame_rate']}" if v_str else "no-video"
    a_desc = f"{a_str['codec_name']} {a_str.get('sample_rate', '?')}Hz" if a_str else "muted"
    return f"{path.name}: {dur:.2f}s | {size_mb:.2f} MB | {v_desc} | {a_desc}"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Master audio (-14 LUFS) and export subtitled + clean no-subtitle MP4 deliverables."
    )
    parser.add_argument("--project-dir", required=True, help="Remotion project directory.")
    parser.add_argument("--subtitled-in", required=True, help="Input muted subtitled MP4.")
    parser.add_argument("--subtitled-out", required=True, help="Output Deliverable #1 (with subtitles + mastered audio).")
    parser.add_argument("--clean-in", help="Input muted clean (no-subtitle) MP4.")
    parser.add_argument("--clean-out", help="Output Deliverable #2 (no subtitles).")
    parser.add_argument("--mute-clean", action="store_true", help="Keep Deliverable #2 muted instead of muxing mastered audio.")
    parser.add_argument("--srt-file", help="Optional path to Deliverable #3 (.srt) for final verification report.")
    parser.add_argument("--cues-json", help="Optional JSON array of {'file': '...', 'time': sec, 'gain': 0.4, 'trim': 0.8}.")
    parser.add_argument("--bgm-file", help="Optional custom BGM audio file (mp3/wav). Auto-synthesized if omitted.")
    parser.add_argument("--bgm-volume", type=float, default=0.14, help="BGM volume before sidechain ducking.")
    args = parser.parse_args()

    project = Path(args.project_dir).expanduser().resolve()
    out_dir = project / "out"
    out_dir.mkdir(parents=True, exist_ok=True)
    tl = json.loads((project / "src" / "timeline.json").read_text(encoding="utf-8-sig"))
    fps = tl["fps"]
    total_sec = tl["totalFrames"] / fps

    # 1. Master voiceover track
    vo_inputs, vo_filters, vo_labels = [], [], []
    for idx, s in enumerate(tl["scenes"]):
        vo_inputs += ["-i", str(project / "public" / s["audioFile"])]
        ms = int(round((s["startFrame"] / fps) * 1000))
        lbl = f"v{idx}"
        vo_filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[{lbl}]")
        vo_labels.append(f"[{lbl}]")

    vo_wav = out_dir / "master_vo.wav"
    vo_chain = (
        ";".join(vo_filters)
        + f";{''.join(vo_labels)}amix=inputs={len(vo_labels)}:normalize=0,"
        + "highpass=f=85,equalizer=f=240:t=q:w=1.2:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2.6,"
        + "equalizer=f=7500:t=q:w=1.5:g=1.0,acompressor=threshold=-18dB:ratio=3:attack=8:release=120:makeup=2.2,"
        + f"apad=whole_dur={total_sec:.3f},atrim=0:{total_sec:.3f},alimiter=limit=0.95[vo]"
    )
    subprocess.run(
        ["ffmpeg", "-y", *vo_inputs, "-filter_complex", vo_chain, "-map", "[vo]", "-ar", "48000", "-ac", "2", str(vo_wav)],
        check=True,
    )

    # 2. Optional Freesound SFX track
    sfx_wav = out_dir / "master_sfx.wav"
    cues = json.loads(Path(args.cues_json).read_text(encoding="utf-8")) if args.cues_json else []
    if cues:
        sfx_inputs, sfx_filters, sfx_labels = [], [], []
        for idx, cue in enumerate(cues):
            p = Path(cue["file"])
            if not p.is_absolute():
                p = project / "public" / p
            if not p.exists():
                continue
            sfx_inputs += ["-i", str(p)]
            ms = max(0, int(round(float(cue["time"]) * 1000)))
            trim_s = float(cue.get("trim", 0.9))
            gain = float(cue.get("gain", 0.4))
            fade_st = max(0.05, trim_s - 0.16)
            lbl = f"s{len(sfx_labels)}"
            sfx_filters.append(
                f"[{len(sfx_labels)}:a]aresample=48000,aformat=channel_layouts=stereo,"
                f"atrim=0:{trim_s:.2f},afade=t=out:st={fade_st:.2f}:d=0.16,"
                f"volume={gain:.2f},adelay={ms}|{ms}[{lbl}]"
            )
            sfx_labels.append(f"[{lbl}]")
        if sfx_labels:
            sfx_chain = (
                ";".join(sfx_filters)
                + f";{''.join(sfx_labels)}amix=inputs={len(sfx_labels)}:normalize=0,"
                + f"apad=whole_dur={total_sec:.3f},atrim=0:{total_sec:.3f},alimiter=limit=0.92[sfx]"
            )
            subprocess.run(
                ["ffmpeg", "-y", *sfx_inputs, "-filter_complex", sfx_chain, "-map", "[sfx]", "-ar", "48000", "-ac", "2", str(sfx_wav)],
                check=True,
            )
        else:
            subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={total_sec:.3f}", str(sfx_wav)], check=True)
    else:
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={total_sec:.3f}", str(sfx_wav)], check=True)

    # 3. Sidechain-ducked BGM + broadcast -14 LUFS mastering
    if args.bgm_file and Path(args.bgm_file).exists():
        bgm_src = Path(args.bgm_file).expanduser().resolve()
        bgm_input_args = ["-stream_loop", "-1", "-i", str(bgm_src)]
    else:
        bgm_wav = make_cinema_bgm(total_sec, out_dir / "master_bgm.wav")
        bgm_input_args = ["-i", str(bgm_wav)]

    final_m4a = out_dir / "master_audio.m4a"
    mix_filter = (
        "[0:a]asplit=2[vo_main][vo_sc];"
        f"[2:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total_sec:.3f},"
        f"afade=t=in:st=0:d=1.2,afade=t=out:st={max(0.1, total_sec - 1.5):.2f}:d=1.5,"
        f"volume={args.bgm_volume:.2f}[bgm_raw];"
        "[bgm_raw][vo_sc]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=260[bgm_duck];"
        "[vo_main][1:a][bgm_duck]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[out]"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(vo_wav),
            "-i",
            str(sfx_wav),
            *bgm_input_args,
            "-filter_complex",
            mix_filter,
            "-map",
            "[out]",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            str(final_m4a),
        ],
        check=True,
    )

    # 4. Lossless video remux -> Deliverable #1 (Subtitled + Audio)
    sub_out = Path(args.subtitled_out).expanduser().resolve()
    sub_out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(Path(args.subtitled_in).expanduser().resolve()),
            "-i",
            str(final_m4a),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "copy",
            "-shortest",
            "-movflags",
            "+faststart",
            str(sub_out),
        ],
        check=True,
    )

    # 5. Deliverable #2 (No-subtitle MP4)
    clean_out_path = None
    if args.clean_in and args.clean_out:
        clean_out_path = Path(args.clean_out).expanduser().resolve()
        clean_out_path.parent.mkdir(parents=True, exist_ok=True)
        if args.mute_clean:
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-i",
                    str(Path(args.clean_in).expanduser().resolve()),
                    "-map",
                    "0:v:0",
                    "-c:v",
                    "copy",
                    "-an",
                    "-movflags",
                    "+faststart",
                    str(clean_out_path),
                ],
                check=True,
            )
        else:
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-i",
                    str(Path(args.clean_in).expanduser().resolve()),
                    "-i",
                    str(final_m4a),
                    "-map",
                    "0:v:0",
                    "-map",
                    "1:a:0",
                    "-c:v",
                    "copy",
                    "-c:a",
                    "copy",
                    "-shortest",
                    "-movflags",
                    "+faststart",
                    str(clean_out_path),
                ],
                check=True,
            )

    print("\n=== 3-File Delivery Verification ===")
    print("1.", ffprobe_summary(sub_out))
    if clean_out_path and clean_out_path.exists():
        print("2.", ffprobe_summary(clean_out_path))
    if args.srt_file and Path(args.srt_file).exists():
        srt_p = Path(args.srt_file).expanduser().resolve()
        cue_count = sum(1 for line in srt_p.read_text(encoding="utf-8").splitlines() if "-->" in line)
        print(f"3. {srt_p.name}: UTF-8 SRT | {cue_count} cues | {srt_p.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
