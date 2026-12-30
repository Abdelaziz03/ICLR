"""SRT helpers and (optional) whisper transcription of a clip's own audio."""
from pathlib import Path

import config


def fmt_ts(seconds: float) -> str:
    seconds = max(0.0, seconds)
    ms = int(round((seconds - int(seconds)) * 1000))
    s = int(seconds)
    return f"{s // 3600:02d}:{(s % 3600) // 60:02d}:{s % 60:02d},{ms:03d}"


def write_srt(cues: list[tuple[float, float, str]], path: Path) -> Path:
    """cues: list of (start_s, end_s, text)."""
    lines = []
    for i, (start, end, text) in enumerate(cues, 1):
        lines += [str(i), f"{fmt_ts(start)} --> {fmt_ts(end)}", text.strip(), ""]
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def group_words(words: list[tuple[float, float, str]], per_cue: int | None = None) -> list[tuple[float, float, str]]:
    """Turn word timings into short cues (per_cue words each), caption style for shorts."""
    per_cue = per_cue or config.CAPTION_WORDS_PER_CUE
    cues = []
    for i in range(0, len(words), per_cue):
        chunk = words[i:i + per_cue]
        cues.append((chunk[0][0], chunk[-1][1], " ".join(w for _, _, w in chunk)))
    return cues


def whisper_words(media: Path) -> list[tuple[float, float, str]] | None:
    """Word timings via faster-whisper, falling back to openai-whisper. None if neither is installed."""
    try:
        from faster_whisper import WhisperModel  # type: ignore
        model = WhisperModel(config.WHISPER_MODEL, device="auto", compute_type="int8")
        segments, _ = model.transcribe(str(media), language=config.LANGUAGE, word_timestamps=True, vad_filter=True)
        words = []
        for seg in segments:
            for w in seg.words or []:
                words.append((w.start, w.end, w.word.strip()))
        return words
    except ImportError:
        pass
    try:
        import whisper  # type: ignore
        model = whisper.load_model(config.WHISPER_MODEL)
        result = model.transcribe(str(media), language=config.LANGUAGE, word_timestamps=True)
        words = []
        for seg in result["segments"]:
            for w in seg.get("words", []):
                words.append((w["start"], w["end"], w["word"].strip()))
        return words
    except ImportError:
        return None


def srt_from_audio(media: Path, srt_path: Path) -> Path | None:
    words = whisper_words(media)
    if not words:
        print("[captions] no whisper backend installed (pip install faster-whisper); skipping captions")
        return None
    return write_srt(group_words(words), srt_path)
