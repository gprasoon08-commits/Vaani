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
The database URL and token lifetime (7200 seconds, or two hours) are for
later stages. No database or Sarvam account is needed for this check.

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

Expect three passing tests. They use an in-memory web client, a temporary
database path and a test secret. They need no running server or API key.
