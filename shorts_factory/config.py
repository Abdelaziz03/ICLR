"""
Every setting of the pipeline lives in this file. Nothing is read from
environment variables or command-line flags. Edit the constants, save, run.

Fill in the PASTE_... values before enabling an uploader.
"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
WORK_DIR = BASE_DIR / "work"          # downloads and intermediate files
OUT_DIR = BASE_DIR / "out"            # finished shorts (+ one .json sidecar each)
STATE_FILE = BASE_DIR / "state.json"  # what was produced / uploaded already

# ---------------------------------------------------------------------------
# Channel identity (used in titles, descriptions, hashtags)
# ---------------------------------------------------------------------------
CHANNEL_NAME = "Forgotten Reels"
NICHE = "public-domain cinema and history"
LANGUAGE = "en"
DEFAULT_HASHTAGS = ["#shorts", "#history", "#cinema", "#documentary", "#didyouknow"]
TITLE_TEMPLATE = "{title} (part {n}) #Shorts"      # {title} {n}
DESCRIPTION_TEMPLATE = (
    "{title}\n\n"
    "Part {n} from the {channel} archive.\n"
    "Source: {source}\n\n"
    "{hashtags}"
)

# ---------------------------------------------------------------------------
# Footage sources
# Only use footage you own or footage licensed for commercial reuse.
# Re-uploading movies, documentaries or other creators' clips you do not have
# rights to gets Content ID claims, strikes and demonetization.
# ---------------------------------------------------------------------------
SOURCE_MODE = "local"                 # "local" | "archive" | "pexels"

# local: drop your own .mp4/.mov/.mkv/.webm files in this folder
LOCAL_SOURCE_DIR = BASE_DIR / "sources"

# archive: Internet Archive identifiers. Check the licence on each item page
# (archive.org/details/<identifier>) before using it.
ARCHIVE_ITEMS = [
    "night_of_the_living_dead",         # 1968, public domain (US)
    "Charade1963",                      # 1963, public domain (US)
    "his_girl_friday",                  # 1940, public domain (US)
    "Plan_9_from_Outer_Space_1959",     # 1959, public domain (US)
]

# pexels: free stock footage, commercial use allowed, no attribution required
PEXELS_API_KEY = "PASTE_PEXELS_API_KEY"
PEXELS_QUERIES = ["storm at sea", "city timelapse night", "mountain drone"]
PEXELS_PER_QUERY = 3

# ---------------------------------------------------------------------------
# Clip production
# ---------------------------------------------------------------------------
CLIP_SECONDS = 45                     # YouTube Shorts: <= 180 s; TikTok rewards: >= 60 s
CLIPS_PER_SOURCE = 3                  # evenly spaced cuts per source file
SKIP_HEAD_SECONDS = 90                # skip title cards / intros
SKIP_TAIL_SECONDS = 120               # skip end credits
OUTPUT_W, OUTPUT_H = 1080, 1920
FPS = 30
CRF = 20                              # lower = better quality, bigger file
AUDIO_BITRATE = "192k"
LOUDNESS_LUFS = -14                   # platform target loudness

TITLE_OVERLAY = True                  # burn the title into the top of the frame
TITLE_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
TITLE_FONT_SIZE = 70
TITLE_Y = 200                         # px from top
TITLE_WRAP_CHARS = 20

# ---------------------------------------------------------------------------
# Voiceover (optional). When True each .txt in SCRIPTS_DIR becomes one short:
# the text is narrated with a neural voice over a clip from a source file,
# with word-timed captions. The filename (minus .txt) is the title.
# ---------------------------------------------------------------------------
VOICEOVER = False
SCRIPTS_DIR = BASE_DIR / "scripts"
VOICE = "en-US-GuyNeural"             # `edge-tts --list-voices` for more
VOICE_RATE = "+8%"
BACKGROUND_AUDIO_VOLUME = 0.12        # source audio under the voice (0 = mute)

# ---------------------------------------------------------------------------
# Captions
# "auto": voiceover mode -> word-timed from the TTS engine (no model needed)
#         clip mode      -> whisper transcription of the original audio
# "none": no captions
# ---------------------------------------------------------------------------
CAPTIONS = "auto"
WHISPER_MODEL = "small"               # tiny | base | small | medium | large-v3
CAPTION_WORDS_PER_CUE = 4
# libass lays SRT captions out on a 384x288 grid and scales it to the frame,
# so FontSize=15 is ~100 px and MarginV=52 is ~350 px from the bottom at 1080x1920.
CAPTION_STYLE = (
    "FontName=DejaVu Sans,FontSize=15,Bold=1,"
    "PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
    "Outline=2,Shadow=0,Alignment=2,MarginV=52,MarginL=20,MarginR=20"
)

# ---------------------------------------------------------------------------
# YouTube (Data API v3). One upload costs 1,600 of the 10,000 daily quota
# units, so at most 6 uploads per day per Google Cloud project.
# ---------------------------------------------------------------------------
YOUTUBE_ENABLED = True
YOUTUBE_CLIENT_SECRETS_FILE = BASE_DIR / "client_secret.json"   # from Google Cloud console
YOUTUBE_TOKEN_FILE = BASE_DIR / "youtube_token.json"            # written after first login
YOUTUBE_PRIVACY = "public"            # "public" | "unlisted" | "private"
YOUTUBE_CATEGORY_ID = "24"            # 24 Entertainment, 27 Education, 28 Science & Tech, 22 People & Blogs
YOUTUBE_MAX_UPLOADS_PER_RUN = 3

# ---------------------------------------------------------------------------
# TikTok (Content Posting API, direct post). Needs a TikTok for Developers app
# with the Content Posting API product. Until the app passes TikTok's audit,
# posts can only be SELF_ONLY (private).
# ---------------------------------------------------------------------------
TIKTOK_ENABLED = False
TIKTOK_CLIENT_KEY = "PASTE_TIKTOK_CLIENT_KEY"
TIKTOK_CLIENT_SECRET = "PASTE_TIKTOK_CLIENT_SECRET"
TIKTOK_REDIRECT_URI = "https://example.com/tiktok/callback"  # must match the app's registered redirect URI
TIKTOK_REFRESH_TOKEN = "PASTE_TIKTOK_REFRESH_TOKEN"   # or leave as is and run `python run.py tiktok-auth` once
TIKTOK_TOKEN_FILE = BASE_DIR / "tiktok_token.json"     # cached access token
TIKTOK_PRIVACY = "SELF_ONLY"          # SELF_ONLY | MUTUAL_FOLLOW_FRIENDS | FOLLOWER_OF_CREATOR | PUBLIC_TO_EVERYONE
TIKTOK_MAX_UPLOADS_PER_RUN = 3

# ---------------------------------------------------------------------------
# Run limits
# ---------------------------------------------------------------------------
MAX_CLIPS_PER_RUN = 6                 # produced per `run.py produce`
