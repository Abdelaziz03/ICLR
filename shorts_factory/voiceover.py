"""Narrate a script with a neural voice (edge-tts) and return audio + word-timed SRT."""
import asyncio
from pathlib import Path

import config
from captions import group_words, write_srt

TICKS_PER_SECOND = 10_000_000  # edge-tts reports offsets in 100 ns ticks


async def _synth(text: str, mp3_path: Path) -> list[tuple[float, float, str]]:
    import edge_tts

    communicate = edge_tts.Communicate(text, config.VOICE, rate=config.VOICE_RATE, boundary="WordBoundary")
    words = []
    with open(mp3_path, "wb") as f:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start = chunk["offset"] / TICKS_PER_SECOND
                end = (chunk["offset"] + chunk["duration"]) / TICKS_PER_SECOND
                words.append((start, end, chunk["text"]))
    return words


def synthesize(text: str, mp3_path: Path, srt_path: Path) -> tuple[Path, Path]:
    """Write mp3 narration and an SRT with CAPTION_WORDS_PER_CUE words per cue."""
    mp3_path.parent.mkdir(parents=True, exist_ok=True)
    words = asyncio.run(_synth(text, mp3_path))
    if not words:
        raise RuntimeError("edge-tts returned no word boundaries")
    write_srt(group_words(words), srt_path)
    return mp3_path, srt_path


def load_scripts() -> list[tuple[str, str]]:
    """(title, text) for every .txt in SCRIPTS_DIR."""
    d = Path(config.SCRIPTS_DIR)
    if not d.exists():
        return []
    out = []
    for p in sorted(d.glob("*.txt")):
        text = p.read_text(encoding="utf-8").strip()
        if text:
            out.append((p.stem.replace("_", " ").strip(), text))
    return out
