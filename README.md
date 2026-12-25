# Vaani
AI-powered multilingual voice translation application.

## Stage 1 — Run the status page on Windows

Use Python 3.12 and open **Command Prompt** in the Vaani folder that
contains this README. The commands below use Command Prompt syntax.

### First-time setup

Create a private Python environment for this project, activate it, and
install both the application and test packages.

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements-dev.txt
if not exist .env copy .env.example .env
```

The last command creates a local settings file without replacing an existing
one. Leave both secrets blank for Stage 1. Never share or commit .env.
Settings come from .env, with Windows environment variables taking priority.
The token lifetime (7200 seconds, or two hours) is for
later stages. SQLite is created automatically. No Sarvam account is needed.

### Start and verify

In each new Command Prompt, activate the environment again before starting
the server. Start a fresh server in each cloud task too.

```bat
.venv\Scripts\activate.bat
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1
```

Uvicorn listens on your computer and sends requests to the FastAPI
application named `app` in `app/main.py`. FastAPI chooses the matching route.

1. Open http://127.0.0.1:8000/ in a browser. Look for Vaani, Under construction,
   and a green Server is running message.
2. Visit http://127.0.0.1:8000/api/health to see `{"status":"ok"}` directly.
3. Follow the API documentation link to http://127.0.0.1:8000/docs to try the endpoint.

Each time the page loads, its JavaScript asks the same server for
`GET /api/health`. A successful response with status `ok` turns the message
green. A failed request, unexpected response or five-second timeout shows
Server not reachable in red. Refresh to check again. If the server is
already stopped, the browser cannot load the page itself.

### Run the tests

Press Ctrl+C in the server window to stop Uvicorn. Then run:

```bat
python -m pytest -q
```

The suite covers the status page, health endpoint and database. They use an in-memory web client, a temporary
database path and a test secret. They need no running server or API key.

## Stage 2 — Verify the SQLite database

Run the same one-worker Uvicorn command above from the repository root.
FastAPI now prepares the database before accepting requests and releases
the engine on shutdown. With the default settings, a local file named
`vaani.db` appears. Keep this file private and out of Git.

After checking the homepage and health endpoint, press Ctrl+C and run
these commands in the activated environment. The first opens the default
database read-only and lists its tables.

```bat
python -c "import sqlite3; db=sqlite3.connect('file:vaani.db?mode=ro', uri=True); print(db.execute('SELECT name FROM sqlite_master WHERE type=? ORDER BY name', ('table',)).fetchall()); db.close()"
python -m pytest -q
```

Expect messages, participants, rooms and turn_events. Tests use temporary
files. No real speech or translation service is involved.

- Rooms group a conversation under a unique code. Participants belong to a room.
- Messages store both texts and link to the speaker and room. The optional
  turn_events log can record who started or stopped speaking.
- A session groups database operations. Commit to save changes. Awaiting
  SQLite calls lets the server handle other work while it waits. NullPool
  closes returned connections. SQLite still allows only one writer at a time.
- Use timezone-aware timestamps. The database stores UTC and treats existing
  timestamps without a timezone as UTC.
- Back up existing data before upgrades. Startup creates missing tables and
  adds missing closed_at, status and rejoin_key_hash columns. Rooms default
  to open unless a closing time exists. Other missing required fields stop
  startup for manual migration. Existing column types and constraints are
  not rewritten.

## Stage 3 — Text translation

Run `python -m pytest -q` in the activated environment for offline checks.
The automated tests use fakes and an in-memory HTTP transport. No Sarvam
account is needed for these tests or for the health endpoint.

For an optional **live** check, set SARVAM_API_KEY privately in your local
.env file and run the following from the project root in Windows CMD:

```bat
.venv\Scripts\activate.bat
python -X utf8 -m scripts.manual_translation
```

This sends six sample translations to Sarvam and may consume credits.
Look for one result per direction between Telugu, Hindi and English.
Review the meaning in each language. The script exits with a nonzero code
if configuration is missing or any request fails. Keep the key off the
frontend and out of Git.

The backend creates a shared asynchronous SDK client on first use. Each
request uses sarvam-translate:v1 in formal mode with a 15-second timeout.
SDK retries can make overall waiting time longer. Supported codes are
te-IN, hi-IN and en-IN. Input above 2,000 characters is rejected. Blank
text and same-language text pass through unchanged after validation.
Provider errors expose a short message and status code. No translation
route or speech processing is included in this stage.
