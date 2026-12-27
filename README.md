# Katha Studio • Telugu entertainment

## First run, no subscription needed to open the dashboard
Use one instance only. Install Docker, clone this repository and work inside it. Create a local .env file using a password manager or editor. Keep credentials out of chat, source control and screenshots.

    STUDIO_PASSWORD=replace-with-your-own-random-32-character-password
    DAILY=no
    MAX_VIDEO_SECONDS_DAY=40
    MAX_VIDEO_SECONDS_MONTH=40

    docker build -t katha .
    docker run --rm -p 127.0.0.1:8000:8000 --env-file .env -v katha-data:/data -e DATA_DIR=/data katha

Open http://127.0.0.1:8000 with username owner and your password. Alternatively use Python 3.12, FFmpeg and ffprobe, pip install -r requirements.txt, set the environment variables in your shell and run uvicorn server:app --host 127.0.0.1 --port 8000. Do not serve the repository as a public directory.

## Optional always-on hosting
Render dashboard > New > Blueprint > connect this repository. Review the paid Standard web instance and 20 GB disk before accepting. Use HTTPS only. Read the generated STUDIO_PASSWORD privately in Environment. The backend serves desk.html at the root. This is separate from the earlier static ChatGPT Site and its scheduled task. Never deploy more than one worker against a disk. Use a private access gateway before wider team use.

## Pilot
1. Set OPENAI_API_KEY and SARVAM_API_KEY in your server environment. Restart with the same volume. Presence indicators do not check balances. Click Create script & voice once for Short, choosing audience carefully. This consumes API credits. The story is generated in 10-second blocks, with a Telugu/English script and one synthetic Sarvam voice. Test every line. The audience and originality steps assess the brief and recent titles, not live web trends or a full copyright search.
2. Only after audio review, configure RUNWAYML_API_SECRET for the developer API. Restart with the same disk. Authorize the 40s draft once. Gen-4.5 makes 4 independent ten-second shots at 720p; FFmpeg scales to a 1080p canvas. Characters may vary. No guarantee of continuity, acting, lip-sync, captions, music or publication quality. Review the full video manually. See guide.txt.
3. Limits count attempted video seconds, including failed requests, not money. No automatic retry. Do not clear the data directory to reset limits. Set provider spending controls separately. Planning and speech are not capped by the video setting. A 900s episode requires higher limits and at least 9 GB free before rendering. Monitor disk space, archive media and preserve job.json records. Interrupted jobs are held. Edits mark the job for revision; use Create revised script & voice to start a new job with the previous lines and requested changes, which costs credits. No automatic rerenders.
4. DAILY=yes enables one new short and episode planning job per IST date at/after 06:00 including the current day on startup. They consume script and speech credits. Video requires approval each time. Set DAILY=no to stop new scheduling. Existing ChatGPT daily briefs are separate; pause those if duplicating. Optional TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID send stage completion and hold notices; configure only your own chat.
5. Producer reviews text and technical checks. Check actual audiovisual quality, rights, realistic AI disclosure and audience yourself. Approval records the SHA-256 on disk. To upload privately only, install google-auth-oauthlib google-api-python-client httpx locally, enable YouTube Data API v3 and save your desktop OAuth file as client_secret.json. Run python youtube.py https://your-own-service-origin, select the approved ID and verify the receiving Google channel. Never paste credentials into chat. Check for previous uploads before rerunning. Publish manually in Studio.

## Tests and boundaries
python verify.py uses mocked generation and renderer calls for the lifecycle. python smoke.py tests real FFmpeg with one-second fixtures. No real provider or YouTube success is implied. The legacy index.html and app.js support manual JSON review only. The service has no automatic link to that page.
