# shorts_factory

A one-folder pipeline that turns footage you have the rights to into vertical
shorts (title card, burned-in captions, optional AI narration) and posts them to
YouTube Shorts and TikTok through the official APIs.

Every setting is a constant in `config.py`. There are no environment variables
and no command-line flags.

```
python run.py produce      # cut new shorts into out/
python run.py upload       # post what is in out/ and not yet uploaded
python run.py              # both
python run.py auth         # one-time YouTube login
python run.py tiktok-auth  # one-time TikTok login
```

## What this does not do (read this first)

- **It does not create accounts.** YouTube needs a Google account with phone
  verification; TikTok needs the app and a phone number. Make both yourself.
- **It does not get you monetized.** Both platforms approve that by hand after
  you cross their thresholds (table below). No code can skip that.
- **It does not move money.** Platforms pay into a bank account you register
  with them. The Revolut steps are below; you do them in the AdSense and
  TikTok apps, not here.
- **It does not download other people's videos.** Re-uploading movies,
  documentaries or other creators' viral clips gets Content ID claims (the
  revenue goes to the owner), copyright strikes (three delete the channel) and
  rejection under YouTube's reused-content rule. TikTok mutes or removes them.
  Use your own footage, public-domain film, or stock licensed for commercial use.

## Setup

1. Python 3.10+ and `ffmpeg` on the PATH. Then `pip install -r requirements.txt`.
2. Footage. Set `SOURCE_MODE` in `config.py`:
   - `local`: put your own files in `sources/`.
   - `archive`: Internet Archive items listed in `ARCHIVE_ITEMS`. Check the
     licence on each item's page first.
   - `pexels`: free stock clips. Get a key at pexels.com/api, paste it into
     `PEXELS_API_KEY`, set `PEXELS_QUERIES`.
3. Optional narration. Set `VOICEOVER = True` and drop one `.txt` per short into
   `scripts/` (the filename is the title). The text is spoken with a neural voice
   and gets word-timed captions. A sample script is included.
4. Optional captions for un-narrated clips: `pip install faster-whisper`. The
   first run downloads the model named in `WHISPER_MODEL`.
5. YouTube:
   1. console.cloud.google.com: new project, enable **YouTube Data API v3**.
   2. OAuth consent screen: External, add your own Google account as a test user.
   3. Credentials: OAuth client ID, type **Desktop app**, download the JSON,
      save it as `shorts_factory/client_secret.json`.
   4. `python run.py auth` once. A browser opens; the token is cached in
      `youtube_token.json`.
   5. Google's docs say uploads from an API project that has not passed the
      YouTube API compliance audit can be locked to private. If your uploads
      come out private, request the audit from the API's quota page, or upload
      the files in `out/` by hand in YouTube Studio in the meantime.
   6. Quota: one upload costs 1,600 of the project's 10,000 daily units, so
      about 6 uploads a day. `YOUTUBE_MAX_UPLOADS_PER_RUN` keeps you under it.
6. TikTok:
   1. developers.tiktok.com: create an app, add **Login Kit** and
      **Content Posting API**, request the `video.publish` scope, register the
      redirect URI you put in `TIKTOK_REDIRECT_URI`.
   2. Paste the client key and secret into `config.py`, run
      `python run.py tiktok-auth`, follow the printed steps.
   3. Until TikTok audits the app, posts can only be `SELF_ONLY` (private to
      you). Set `TIKTOK_PRIVACY = "PUBLIC_TO_EVERYONE"` after the audit passes.
7. Schedule it. Example crontab for three runs a day:

   ```
   0 9,15,21 * * * cd /path/to/shorts_factory && /usr/bin/python3 run.py >> run.log 2>&1
   ```

Each short gets a `.json` sidecar in `out/` with its title, description, tags
and the URLs it was posted to. `state.json` remembers which cuts were made so a
rerun never repeats one.

## Monetization thresholds (verify on the official pages, they change)

| Platform | Program | Requirements |
| --- | --- | --- |
| YouTube | Partner Program, ad revenue | 1,000 subscribers and either 4,000 public watch hours in 12 months or 10 million public Shorts views in 90 days. No active strikes, 2-step verification, an AdSense for YouTube account, an eligible country. Reused or mass-produced content is rejected. |
| YouTube | Partner Program, fan funding only | 500 subscribers, 3 public uploads in 90 days, and either 3,000 watch hours or 3 million Shorts views. |
| TikTok | Creator Rewards Program | 18+, 10,000 followers, 100,000 video views in the last 30 days, original videos longer than 1 minute, personal account in good standing, and you live in a supported country (US, UK, France, Germany, Japan, South Korea, Brazil at the time of writing). |

Shorts pay a small fraction of what long-form video pays per view. Treat the
first months as audience building, not income.

## Getting paid into Revolut

**YouTube (through AdSense).**

1. Monetization is approved and the channel is linked to an AdSense account.
2. In the Revolut app open the account, tap **Details**, and copy the IBAN and
   BIC (EUR), or account number and sort code (GBP), or routing and account
   number (USD).
3. AdSense: **Payments > Payments info > Add payment method > Bank transfer**.
   Enter the Revolut details. The account holder name must match your AdSense
   payee name exactly.
4. Google requires the bank to be in the same country as your AdSense payee
   address. A Revolut account that carries a Lithuanian IBAN will be refused if
   your address is elsewhere. Use a Revolut local IBAN for your country if
   Revolut offers one there; otherwise use another bank.
5. Complete the address PIN (mailed postcard) and the tax form in AdSense.
6. AdSense pays between the 21st and 26th of each month once the balance has
   passed the threshold for your currency (100 USD, 70 EUR, 60 GBP or the local
   equivalent). Bank transfers can take up to 15 working days to land.

**TikTok (Creator Rewards).**

1. In the TikTok app: **Profile > Menu > TikTok Studio > Creator Rewards >
   Balance > Withdraw**.
2. Choose the payout method offered in your country. Where bank transfer is
   offered, enter the Revolut IBAN and BIC. Where only PayPal is offered, link a
   PayPal account that pays out to your Revolut card or IBAN.

## Secrets

You asked for everything hardcoded, so the credential fields live in
`config.py`. The downloaded `client_secret.json` and the token files are in
`.gitignore`. If you paste real keys into `config.py`, do not push that file to
a public repository, and rotate any key that leaks.

## Files

| File | Role |
| --- | --- |
| `config.py` | every setting |
| `sources.py` | finds or downloads footage (local, Internet Archive, Pexels) |
| `produce.py` | ffmpeg: 9:16 framing, blur-pad for landscape, title, captions, loudness |
| `captions.py` | SRT writing, optional whisper transcription |
| `voiceover.py` | edge-tts narration with word timings |
| `upload_youtube.py` | YouTube Data API v3 resumable upload |
| `upload_tiktok.py` | TikTok Content Posting API direct post, login helper |
| `run.py` | commands, state, upload limits |
