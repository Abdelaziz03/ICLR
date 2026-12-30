"""Collect source footage according to config.SOURCE_MODE.

local   -> files you already have in LOCAL_SOURCE_DIR
archive -> public-domain items from the Internet Archive
pexels  -> free stock clips from the Pexels video API
"""
import json
import re
from pathlib import Path

import requests

import config

VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}
DOWNLOAD_DIR = config.WORK_DIR / "downloads"


def slugify(text: str) -> str:
    text = re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_").lower()
    return text[:60] or "clip"


def _download(url: str, dest: Path, headers: dict | None = None) -> Path:
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    with requests.get(url, headers=headers, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(chunk_size=1 << 20):
                f.write(chunk)
    tmp.rename(dest)
    return dest


def local_sources() -> list[Path]:
    d = Path(config.LOCAL_SOURCE_DIR)
    return sorted(p for p in d.iterdir() if p.suffix.lower() in VIDEO_EXT) if d.exists() else []


def archive_sources() -> list[Path]:
    out = []
    for ident in config.ARCHIVE_ITEMS:
        meta = requests.get(f"https://archive.org/metadata/{ident}", timeout=30).json()
        files = [f for f in meta.get("files", []) if f.get("name", "").lower().endswith(".mp4")]
        if not files:
            print(f"[archive] {ident}: no mp4 file, skipped")
            continue
        best = max(files, key=lambda f: int(f.get("size", 0) or 0))
        dest = DOWNLOAD_DIR / f"{slugify(ident)}.mp4"
        print(f"[archive] {ident}: {best['name']} ({int(best.get('size', 0)) // 1_000_000} MB)")
        out.append(_download(f"https://archive.org/download/{ident}/{best['name']}", dest))
        (dest.with_suffix(".json")).write_text(json.dumps(
            {"source": f"https://archive.org/details/{ident}", "title": meta.get("metadata", {}).get("title", ident)},
            indent=2))
    return out


def pexels_sources() -> list[Path]:
    out = []
    headers = {"Authorization": config.PEXELS_API_KEY}
    for query in config.PEXELS_QUERIES:
        r = requests.get("https://api.pexels.com/videos/search",
                         params={"query": query, "per_page": config.PEXELS_PER_QUERY, "orientation": "portrait"},
                         headers=headers, timeout=30)
        r.raise_for_status()
        for video in r.json().get("videos", []):
            files = [f for f in video.get("video_files", []) if f.get("file_type") == "video/mp4"]
            if not files:
                continue
            best = max(files, key=lambda f: (f.get("height") or 0))
            dest = DOWNLOAD_DIR / f"pexels_{slugify(query)}_{video['id']}.mp4"
            print(f"[pexels] {query}: video {video['id']} {best.get('width')}x{best.get('height')}")
            out.append(_download(best["link"], dest))
            dest.with_suffix(".json").write_text(json.dumps(
                {"source": video.get("url", ""), "title": query.title()}, indent=2))
    return out


def collect() -> list[Path]:
    mode = config.SOURCE_MODE
    if mode == "local":
        return local_sources()
    if mode == "archive":
        return archive_sources()
    if mode == "pexels":
        return pexels_sources()
    raise SystemExit(f"Unknown SOURCE_MODE {mode!r}")


def source_meta(path: Path) -> dict:
    """Title + attribution for a source file (sidecar json if present, else filename)."""
    side = path.with_suffix(".json")
    if side.exists():
        try:
            return json.loads(side.read_text())
        except json.JSONDecodeError:
            pass
    return {"title": path.stem.replace("_", " ").replace("-", " ").strip().title(), "source": path.name}
