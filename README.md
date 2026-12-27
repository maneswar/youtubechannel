# Katha Studio
Private review workflow for original Telugu entertainment. The static dashboard runs in a browser. Serve this folder on localhost with Python 3 using python -m http.server 8000 --bind 127.0.0.1 and open http://localhost:8000. Keep all media outside the server directory.

Import a daily story JSON and review the ten production handoffs. The daily ChatGPT task is managed separately. No always-on agents, paid API calls, uploads or automatic publish are enabled by this repository. Review decisions are local exports only.

See guide.txt for media layout and editorial checks. Use Python 3.10+, FFmpeg and ffprobe. Run python smoke.py to test both formats offline. Silent drafts require audio review. Production length and audiovisual quality require separate review.
