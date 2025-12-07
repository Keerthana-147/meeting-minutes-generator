# AI Meeting Minutes Generator (Demo)

This repository contains a minimal, runnable demo of an **AI Meeting Minutes Generator**:
- FastAPI backend (handles audio upload, transcription, summary)
- Streamlit frontend (upload audio, view transcript & summary)
- PostgreSQL database
- Dockerized with `docker-compose`

## How to run (recommended)

1. Copy `.env.template` to `.env` and set `OPENAI_API_KEY` if you want real transcriptions & summaries.
2. Run:
```bash
docker-compose up --build
```

- Streamlit UI: http://localhost:8501
- FastAPI docs: http://localhost:8000/docs

## Notes
- If `OPENAI_API_KEY` is **not** provided, the app uses placeholder transcription and a simple heuristic summarizer so you can test the flow.
- Audio files uploaded in the UI are stored inside `backend/data/audio/` in the container.
