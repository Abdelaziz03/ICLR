"""Upload finished shorts to TikTok with the Content Posting API (direct post, FILE_UPLOAD)."""
import json
import time
from pathlib import Path

import requests

import config

API = "https://open.tiktokapis.com/v2"
MIN_CHUNK, MAX_CHUNK = 5 * 1024 * 1024, 64 * 1024 * 1024


def access_token() -> str:
    """Access tokens last 24 h; refresh from the stored refresh token when needed."""
    cache = Path(config.TIKTOK_TOKEN_FILE)
    if cache.exists():
        data = json.loads(cache.read_text())
        if data.get("expires_at", 0) > time.time() + 120:
            return data["access_token"]
    refresh = config.TIKTOK_REFRESH_TOKEN
    if cache.exists():
        refresh = json.loads(cache.read_text()).get("refresh_token", refresh)
    r = requests.post(f"{API}/oauth/token/", data={
        "client_key": config.TIKTOK_CLIENT_KEY, "client_secret": config.TIKTOK_CLIENT_SECRET,
        "grant_type": "refresh_token", "refresh_token": refresh,
    }, headers={"Content-Type": "application/x-www-form-urlencoded"}, timeout=30)
    r.raise_for_status()
    data = r.json()
    if "access_token" not in data:
        raise SystemExit(f"TikTok token refresh failed: {data}")
    data["expires_at"] = time.time() + int(data.get("expires_in", 86400))
    cache.write_text(json.dumps(data, indent=2))
    return data["access_token"]


def authorize() -> None:
    """One-time login: prints the consent URL, exchanges the pasted code, caches the tokens."""
    import urllib.parse
    params = {"client_key": config.TIKTOK_CLIENT_KEY, "scope": "user.info.basic,video.publish",
              "response_type": "code", "redirect_uri": config.TIKTOK_REDIRECT_URI, "state": "shorts_factory"}
    print("1. Open this URL in a browser logged into the TikTok account:\n")
    print("   https://www.tiktok.com/v2/auth/authorize/?" + urllib.parse.urlencode(params))
    print("\n2. Approve. You land on the redirect URI with ?code=... in the address bar.")
    pasted = input("3. Paste the full redirected URL (or just the code): ").strip()
    code = urllib.parse.parse_qs(urllib.parse.urlparse(pasted).query).get("code", [pasted])[0]
    r = requests.post(f"{API}/oauth/token/", data={
        "client_key": config.TIKTOK_CLIENT_KEY, "client_secret": config.TIKTOK_CLIENT_SECRET,
        "code": code, "grant_type": "authorization_code", "redirect_uri": config.TIKTOK_REDIRECT_URI,
    }, headers={"Content-Type": "application/x-www-form-urlencoded"}, timeout=30)
    data = r.json()
    if "access_token" not in data:
        raise SystemExit(f"TikTok authorization failed: {data}")
    data["expires_at"] = time.time() + int(data.get("expires_in", 86400))
    Path(config.TIKTOK_TOKEN_FILE).write_text(json.dumps(data, indent=2))
    print(f"Tokens saved to {config.TIKTOK_TOKEN_FILE} (open_id {data.get('open_id')})")


def _chunks(size: int) -> tuple[int, int]:
    """(chunk_size, total_chunk_count) per TikTok's rules: 5-64 MB chunks, small files in one piece."""
    if size <= MAX_CHUNK:
        return size, 1
    chunk = 10 * 1024 * 1024
    return chunk, size // chunk  # last chunk absorbs the remainder


def upload(video: Path, caption: str) -> str:
    """Returns the publish_id once TikTok reports PUBLISH_COMPLETE."""
    token = access_token()
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8"}
    size = video.stat().st_size
    chunk_size, total = _chunks(size)

    init = requests.post(f"{API}/post/publish/video/init/", headers=headers, json={
        "post_info": {
            "title": caption[:2200],
            "privacy_level": config.TIKTOK_PRIVACY,
            "disable_duet": False, "disable_comment": False, "disable_stitch": False,
            "video_cover_timestamp_ms": 1000,
        },
        "source_info": {"source": "FILE_UPLOAD", "video_size": size,
                        "chunk_size": chunk_size, "total_chunk_count": total},
    }, timeout=30).json()
    if init.get("error", {}).get("code") not in (None, "ok"):
        raise SystemExit(f"TikTok init failed: {init['error']}")
    publish_id, upload_url = init["data"]["publish_id"], init["data"]["upload_url"]

    with open(video, "rb") as f:
        for i in range(total):
            start = i * chunk_size
            end = size - 1 if i == total - 1 else start + chunk_size - 1
            f.seek(start)
            data = f.read(end - start + 1)
            r = requests.put(upload_url, data=data, headers={
                "Content-Type": "video/mp4", "Content-Length": str(len(data)),
                "Content-Range": f"bytes {start}-{end}/{size}"}, timeout=300)
            if r.status_code not in (200, 201, 206):
                raise SystemExit(f"TikTok chunk {i} upload failed: {r.status_code} {r.text[:200]}")
            print(f"  {video.name}: chunk {i + 1}/{total}")

    for _ in range(60):
        st = requests.post(f"{API}/post/publish/status/fetch/", headers=headers,
                           json={"publish_id": publish_id}, timeout=30).json()
        status = st.get("data", {}).get("status")
        if status == "PUBLISH_COMPLETE":
            return publish_id
        if status == "FAILED":
            raise SystemExit(f"TikTok publish failed: {st['data'].get('fail_reason')}")
        time.sleep(5)
    raise SystemExit(f"TikTok publish {publish_id} still processing; check the app later")
