"""Entry point.

    python run.py produce   # cut new shorts into out/
    python run.py upload    # push not-yet-uploaded shorts to the enabled platforms
    python run.py all       # both (default)
    python run.py auth         # one-time YouTube login, caches the token
    python run.py tiktok-auth  # one-time TikTok login, caches the tokens

Everything else is set in config.py.
"""
import json
import sys
from pathlib import Path

import config
import produce
import sources


def load_state() -> dict:
    p = Path(config.STATE_FILE)
    return json.loads(p.read_text()) if p.exists() else {"produced": []}


def save_state(state: dict) -> None:
    Path(config.STATE_FILE).write_text(json.dumps(state, indent=2))


def cmd_produce() -> None:
    state = load_state()
    done = set(state["produced"])
    out_dir = Path(config.OUT_DIR)
    out_dir.mkdir(parents=True, exist_ok=True)
    files = sources.collect()
    if not files:
        raise SystemExit(f"No source footage found for SOURCE_MODE={config.SOURCE_MODE!r}")
    made = 0

    if config.VOICEOVER:
        from voiceover import load_scripts
        scripts = load_scripts()
        if not scripts:
            raise SystemExit(f"VOICEOVER is on but {config.SCRIPTS_DIR} has no .txt scripts")
        for n, (title, text) in enumerate(scripts, 1):
            key = f"voice:{title}"
            if key in done or made >= config.MAX_CLIPS_PER_RUN:
                continue
            src = files[(n - 1) % len(files)]
            info = produce.probe(src)
            offset = produce.pick_offsets(info["duration"], config.CLIP_SECONDS, 1)[0]
            print(f"[produce] voiceover {title!r} over {src.name} @ {offset}s")
            rec = produce.produce_voiceover_mode(src, n, offset, title, text, out_dir)
            print(f"          -> {rec['file']}")
            state["produced"].append(key)
            save_state(state)
            made += 1
    else:
        for src in files:
            info = produce.probe(src)
            for n, offset in enumerate(produce.pick_offsets(info["duration"], config.CLIP_SECONDS,
                                                            config.CLIPS_PER_SOURCE), 1):
                key = f"clip:{src.name}:{offset}"
                if key in done or made >= config.MAX_CLIPS_PER_RUN:
                    continue
                print(f"[produce] {src.name} part {n} @ {offset}s")
                rec = produce.produce_clip_mode(src, n, offset, out_dir)
                print(f"          -> {rec['file']}")
                state["produced"].append(key)
                save_state(state)
                made += 1
    print(f"[produce] {made} new short(s) in {out_dir}")


def pending() -> list[Path]:
    return sorted(Path(config.OUT_DIR).glob("*.json"))


def cmd_upload() -> None:
    sidecars = pending()
    if not sidecars:
        print("[upload] nothing in out/; run `python run.py produce` first")
        return
    yt_done = tt_done = 0
    yt = None
    for side in sidecars:
        rec = json.loads(side.read_text())
        video = Path(rec["file"])
        if not video.exists():
            continue
        if config.YOUTUBE_ENABLED and "youtube" not in rec["uploads"] and yt_done < config.YOUTUBE_MAX_UPLOADS_PER_RUN:
            import upload_youtube
            yt = yt or upload_youtube.get_service()
            print(f"[youtube] uploading {video.name}")
            vid = upload_youtube.upload(yt, video, rec["title"], rec["description"], rec["tags"])
            rec["uploads"]["youtube"] = f"https://youtube.com/shorts/{vid}"
            side.write_text(json.dumps(rec, indent=2))
            print(f"[youtube] {rec['uploads']['youtube']}")
            yt_done += 1
        if config.TIKTOK_ENABLED and "tiktok" not in rec["uploads"] and tt_done < config.TIKTOK_MAX_UPLOADS_PER_RUN:
            import upload_tiktok
            print(f"[tiktok] uploading {video.name}")
            caption = f"{rec['title']} {' '.join(config.DEFAULT_HASHTAGS)}"
            pid = upload_tiktok.upload(video, caption)
            rec["uploads"]["tiktok"] = pid
            side.write_text(json.dumps(rec, indent=2))
            print(f"[tiktok] published (publish_id {pid})")
            tt_done += 1
    print(f"[upload] youtube: {yt_done}, tiktok: {tt_done}")


def main(argv: list[str]) -> None:
    cmd = argv[1] if len(argv) > 1 else "all"
    if cmd == "produce":
        cmd_produce()
    elif cmd == "upload":
        cmd_upload()
    elif cmd == "all":
        cmd_produce()
        cmd_upload()
    elif cmd == "auth":
        import upload_youtube
        upload_youtube.get_service()
        print(f"[youtube] token saved to {config.YOUTUBE_TOKEN_FILE}")
    elif cmd == "tiktok-auth":
        import upload_tiktok
        upload_tiktok.authorize()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
