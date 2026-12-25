# Vaani

Vaani is a browser-based voice translation application that allows two people speaking different languages to communicate through their phones.

## Functional requirements

- Support Telugu (te-IN), Hindi (hi-IN), and English (en-IN).
- Exactly two participants per room.
- Only one participant speaks at a time using push-to-talk.
- Convert speech into text, translate it, and convert translated text into speech.
- Display original and translated transcripts.

## Technology stack

- Backend: Python, FastAPI, Uvicorn with one worker.
- Database: SQLAlchemy 2 async with aiosqlite.
- Configuration: pydantic-settings.
- AI provider: Sarvam AI using the sarvamai Python SDK.
- Frontend: plain HTML, CSS, and JavaScript ES modules served by FastAPI.
- Backend testing: pytest.
- JavaScript testing: node --test.

## Security requirements

- Keep API keys on the backend.
- Never expose API keys to the browser.
- Never print, log, or commit the contents of .env.
- Automated tests must never call the real Sarvam API.

## Planned project structure

- app/main.py
- app/core/
- app/db/
- app/api/
- app/services/
- app/static/
- tests/
- tests/js/
- docs/

## Development rules

- Implement the project incrementally.
- Use conventional commits.
- Test each implementation stage before proceeding.
- Use port 8000 for local development.
- Document how to run and verify each stage.
- Do not assume a persistent development server across Codex cloud tasks.
- Preserve existing repository files unless changes are necessary.
- Explain every file created or modified and why each change is necessary in beginner-friendly language.
- Wait for the user's approval before starting the next implementation stage.
