# FADIVS MOD AI

Starter backend for reviewing TikTok LIVE chat messages.

## What it does
- Receives chat messages through `POST /analyze`.
- Flags possible repeated messages, excessive CAPS, long messages, links, promotional phrases and a small starter list of insults.
- Stores messages in a local SQLite database.
- Provides statistics and a review queue.

## Important limits
- This starter does **not** connect to TikTok LIVE by itself.
- It does **not** mute, ban, or control TikTok accounts.
- Flags can be wrong. A human moderator must review each suggestion and use TikTok's own moderation controls.
- No TikTok password, session cookie, access token, or other secret is needed or should be added to this project.

## Run locally
Requires Python 3.10 or newer.

```bash
python -m venv .venv
```

Activate the environment, then:

```bash
pip install -r requirements.txt
uvicorn bot:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/docs` to test the API.

## Example request
```json
{
  "user": "viewer123",
  "message": "hello everyone",
  "room": "fadivs-live"
}
```

Send it to `POST /analyze`.

Useful endpoints:
- `GET /` — service status
- `GET /health` — health check
- `POST /analyze` — analyze one chat message
- `GET /stats` — message counters
- `GET /recent` — recent messages
- `GET /review` — messages flagged for manual review

## Next development step
Add a dashboard and connect only through a supported, permitted chat-event source. Keep moderation decisions human-confirmed.
