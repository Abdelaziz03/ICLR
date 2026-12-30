"""Turn a source video into vertical 9:16 shorts with ffmpeg.

Pipeline per clip: seek -> scale/crop (or blur-pad for landscape) -> title
overlay -> burned captions -> loudness-normalized AAC audio -> H.264 mp4.
"""
import json
import subprocess
import textwrap
from pathlib import Path

import config
from sources import slugify, source_meta


def probe(path: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
        capture_output=True, text=True, check=True).stdout
    info = json.loads(out)
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    audio = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    if video is None:
        raise ValueError(f"{path}: no video stream")
    return {
        "duration": float(info["format"].get("duration") or video.get("duration") or 0),
        "width": int(video["width"]),
        "height": int(video["height"]),
        "has_audio": audio is not None,
    }


def pick_offsets(duration: float, clip_seconds: float, n: int) -> list[float]:
    """n evenly spaced start times inside the usable window of the source."""
    start = min(config.SKIP_HEAD_SECONDS, duration * 0.1)
    end = duration - min(config.SKIP_TAIL_SECONDS, duration * 0.1)
    usable = end - start - clip_seconds
    if usable <= 0:
        return [max(0.0, (duration - clip_seconds) / 2)]
    if n == 1:
        return [start + usable / 2]
    step = usable / (n - 1)
    return [round(start + i * step, 2) for i in range(n)]


def _video_chain(width: int, height: int) -> str:
    W, H = config.OUTPUT_W, config.OUTPUT_H
    if width / height >= W / H - 0.01:
        # landscape or square: blurred, darkened copy fills the frame, sharp copy centred on top
        return (
            f"[0:v]split=2[bg][fg];"
            f"[bg]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"gblur=sigma=28,eq=brightness=-0.1[bgb];"
            f"[fg]scale={W}:-2[fgs];"
            f"[bgb][fgs]overlay=(W-w)/2:(H-h)/2[v0]"
        )
    # portrait: scale to cover and centre-crop
    return f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}[v0]"


def _title_chain(title_file: str) -> str:
    return (
        f"drawtext=fontfile='{config.TITLE_FONT}':textfile='{title_file}':"
        f"fontsize={config.TITLE_FONT_SIZE}:fontcolor=white:borderw=5:bordercolor=black@0.9:"
        f"line_spacing=10:x=(w-text_w)/2:y={config.TITLE_Y}"
    )


def render(source: Path, offset: float, clip_seconds: float, out_mp4: Path, title: str,
           srt: Path | None = None, voice_mp3: Path | None = None) -> Path:
    """Render one short. srt / voice_mp3 must be plain filenames inside out_mp4.parent (no spaces)."""
    info = probe(source)
    work = out_mp4.parent
    work.mkdir(parents=True, exist_ok=True)

    chain = [_video_chain(info["width"], info["height"])]
    last = "v0"
    if config.TITLE_OVERLAY and title:
        title_file = work / (out_mp4.stem + "_title.txt")
        title_file.write_text("\n".join(textwrap.wrap(title, config.TITLE_WRAP_CHARS)), encoding="utf-8")
        chain.append(f"[{last}]{_title_chain(title_file.name)}[v1]")
        last = "v1"
    if srt is not None:
        chain.append(f"[{last}]subtitles=filename='{srt.name}':force_style='{config.CAPTION_STYLE}'[v2]")
        last = "v2"
    chain.append(f"[{last}]fps={config.FPS},format=yuv420p[vout]")

    inputs = ["-ss", f"{offset:.2f}", "-t", f"{clip_seconds:.2f}", "-i", str(source)]
    loud = f"loudnorm=I={config.LOUDNESS_LUFS}:TP=-1.5:LRA=11"
    if voice_mp3 is not None:
        inputs += ["-i", voice_mp3.name]
        if info["has_audio"] and config.BACKGROUND_AUDIO_VOLUME > 0:
            chain.append(
                f"[0:a]volume={config.BACKGROUND_AUDIO_VOLUME}[bg];"
                f"[bg][1:a]amix=inputs=2:duration=longest:dropout_transition=0:normalize=0,{loud}[aout]")
        else:
            chain.append(f"[1:a]{loud}[aout]")
    elif info["has_audio"]:
        chain.append(f"[0:a]{loud}[aout]")
    else:
        inputs += ["-f", "lavfi", "-t", f"{clip_seconds:.2f}", "-i", "anullsrc=r=48000:cl=stereo"]
        chain.append("[1:a]anull[aout]")

    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs,
           "-filter_complex", ";".join(chain), "-map", "[vout]", "-map", "[aout]",
           "-c:v", "libx264", "-preset", "medium", "-crf", str(config.CRF),
           "-c:a", "aac", "-b:a", config.AUDIO_BITRATE, "-ar", "48000",
           "-t", f"{clip_seconds:.2f}", "-movflags", "+faststart", out_mp4.name]
    subprocess.run(cmd, cwd=work, check=True)
    (work / (out_mp4.stem + "_title.txt")).unlink(missing_ok=True)
    return out_mp4


def build_metadata(title: str, n: int, source_label: str) -> dict:
    hashtags = " ".join(config.DEFAULT_HASHTAGS)
    full_title = config.TITLE_TEMPLATE.format(title=title, n=n)[:100]
    description = config.DESCRIPTION_TEMPLATE.format(
        title=title, n=n, channel=config.CHANNEL_NAME, source=source_label, hashtags=hashtags)[:5000]
    tags = [h.lstrip("#") for h in config.DEFAULT_HASHTAGS] + [config.NICHE] + title.lower().split()[:8]
    return {"title": full_title, "description": description, "tags": list(dict.fromkeys(tags))[:30]}


def produce_clip_mode(source: Path, n: int, offset: float, out_dir: Path) -> dict:
    """One short cut straight from the source audio/video (captions via whisper if available)."""
    meta = source_meta(source)
    stem = f"{slugify(meta['title'])}_{n:02d}"
    out_mp4 = out_dir / f"{stem}.mp4"
    srt = None
    if config.CAPTIONS == "auto":
        from captions import srt_from_audio
        raw = out_dir / f"{stem}_raw.wav"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{offset:.2f}",
                        "-t", f"{config.CLIP_SECONDS:.2f}", "-i", str(source), "-vn", "-ac", "1", "-ar", "16000",
                        str(raw)], check=False)
        if raw.exists() and raw.stat().st_size > 0:
            srt = srt_from_audio(raw, out_dir / f"{stem}.srt")
            raw.unlink(missing_ok=True)
    render(source, offset, config.CLIP_SECONDS, out_mp4, meta["title"], srt=srt)
    record = {**build_metadata(meta["title"], n, meta.get("source", source.name)),
              "file": str(out_mp4), "source": str(source), "offset": offset, "mode": "clip", "uploads": {}}
    out_mp4.with_suffix(".json").write_text(json.dumps(record, indent=2))
    return record


def produce_voiceover_mode(source: Path, n: int, offset: float, title: str, script: str, out_dir: Path) -> dict:
    """One narrated short: the script is spoken over footage from `source`, with word-timed captions."""
    from voiceover import synthesize
    stem = f"{slugify(title)}_{n:02d}"
    out_mp4 = out_dir / f"{stem}.mp4"
    mp3, srt = synthesize(script, out_dir / f"{stem}_voice.mp3", out_dir / f"{stem}.srt")
    voice_len = probe_audio_duration(mp3)
    clip_seconds = min(voice_len + 0.8, 180.0)
    if config.CAPTIONS != "auto":
        srt = None
    render(source, offset, clip_seconds, out_mp4, title, srt=srt, voice_mp3=mp3)
    meta = source_meta(source)
    record = {**build_metadata(title, n, meta.get("source", source.name)),
              "file": str(out_mp4), "source": str(source), "offset": offset, "mode": "voiceover", "uploads": {}}
    out_mp4.with_suffix(".json").write_text(json.dumps(record, indent=2))
    return record


def probe_audio_duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", str(path)], capture_output=True, text=True, check=True).stdout
    return float(out.strip())
