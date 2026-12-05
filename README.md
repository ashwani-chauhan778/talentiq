# TalentIQ AI
Candidate-facing resume comparison and learning coach. Not a hiring decision system.

## Windows quick start
Install Python 3.11 and Node.js 22. Extract this archive into a new folder, open PowerShell there, and run `powershell -ExecutionPolicy Bypass -File .\start.ps1`. Open http://127.0.0.1:8000/app/ (API docs: /docs). First installation requires internet. The default quick start uses explicitly labelled TF-IDF lexical similarity, not a transformer.

## Enable semantic matching
From the project root after installation: `backend\venv\Scripts\python.exe -m pip install -r backend\requirements-ai.txt`. Set `$env:MATCH_MODE='transformer'` and rerun start.ps1. First inference downloads MiniLM. No API key needed.

## Enable generative coaching
Install and start Ollama separately on your machine, pull a model (e.g. `ollama pull llama3.2`), then set `$env:OLLAMA_MODEL='llama3.2'` before starting the app. Coach retrieves relevant report evidence with TF-IDF and sends it to the local Ollama service. Without Ollama it returns retrieved evidence, not generated text. No raw resume is sent by the normal coach UI. Do not include sensitive data in questions or saved reports.

## Docker
`docker compose up --build`, then open /app/ at localhost:8000. Default lexical mode; persistent SQLite volume. Docker setup is local-only; Ollama on host is not wired into the container.

## Tests
From root: `backend\venv\Scripts\python.exe -m pytest -q`. CI configuration is provided. Tests cover DOCX matching, gap integration, retrieval, unsupported files and account/report lifecycle. Frontend, transformer, Ollama and Docker require separate integration verification.

## Architecture
React/Vite -> FastAPI -> resume parser, spaCy phrase matcher, JD analyzer, MiniLM or TF-IDF, gap analyzer -> report -> retrieval coach -> optional local Ollama. SQLite stores account credentials (scrypt salted hashes), hashed expiring bearer tokens and user-saved reports. Tokens are held in browser memory. No automatic resume persistence.

## Limitations and deployment
Local prototype only. No OCR, no calibrated matching, no verified proficiency, no automated hiring decisions. Public deployment requires TLS, rate limiting, request size enforcement at proxy, resource isolation for document parsing, session revocation, stronger schema validation, privacy review, accessibility and bias evaluation. Do not expose this service to the public as-is. SQLite replaces the earlier proposed PostgreSQL for easy local setup. Learning estimates are heuristic. No cloud deployment has been performed.

## Public portfolio demo on Render
Push the repository contents to GitHub, then create a Render Blueprint from that
repository. The included `render.yaml` provisions a free Docker web service
with `/health` as its health check. Open the service URL and select
**Try sample analysis**. This mode disables uploads, registration, report saving
and coaching. It shows one synthetic resume and uses lexical matching.
Do not disable `TALENTIQ_PUBLIC_DEMO` on an internet-facing service. Free
services can cold-start after inactivity.
