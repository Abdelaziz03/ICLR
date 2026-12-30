"""Upload finished shorts to YouTube with the Data API v3 (resumable upload)."""
import random
import time
from pathlib import Path

import config

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
RETRIABLE_STATUS = {500, 502, 503, 504}


def get_service():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    token_file = Path(config.YOUTUBE_TOKEN_FILE)
    creds = Credentials.from_authorized_user_file(str(token_file), SCOPES) if token_file.exists() else None
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            secrets = Path(config.YOUTUBE_CLIENT_SECRETS_FILE)
            if not secrets.exists():
                raise SystemExit(
                    f"Missing {secrets}. Create an OAuth client (Desktop app) in Google Cloud console "
                    "with the YouTube Data API v3 enabled and download its JSON to that path.")
            flow = InstalledAppFlow.from_client_secrets_file(str(secrets), SCOPES)
            creds = flow.run_local_server(port=0)  # opens a browser once; token is cached afterwards
        token_file.write_text(creds.to_json())
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def upload(service, video: Path, title: str, description: str, tags: list[str]) -> str:
    """Returns the new video id. Retries transient server errors with backoff."""
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload

    body = {
        "snippet": {
            "title": title[:100],
            "description": description[:5000],
            "tags": tags[:30],
            "categoryId": config.YOUTUBE_CATEGORY_ID,
            "defaultLanguage": config.LANGUAGE,
        },
        "status": {"privacyStatus": config.YOUTUBE_PRIVACY, "selfDeclaredMadeForKids": False},
    }
    media = MediaFileUpload(str(video), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    request = service.videos().insert(part="snippet,status", body=body, media_body=media)

    response, attempt = None, 0
    while response is None:
        try:
            status, response = request.next_chunk()
            if status:
                print(f"  {video.name}: {int(status.progress() * 100)}%")
        except HttpError as e:
            if e.resp.status in RETRIABLE_STATUS and attempt < 6:
                attempt += 1
                wait = (2 ** attempt) + random.random()
                print(f"  server error {e.resp.status}, retry in {wait:.0f}s")
                time.sleep(wait)
                continue
            raise
    return response["id"]
