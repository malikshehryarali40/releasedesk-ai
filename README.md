# ReleaseDesk AI
A source-grounded software-delivery policy assistant for small software houses. This is an **Option B** project for the AI Engineering Bootcamp activity manual (adapted from the supplied Mini-RAG-API starter structure). All bundled policy documents are fictional; no company or customer information is included.

## Live API
- [Swagger UI](https://releasedesk-ai-production.up.railway.app/docs)
- [Health](https://releasedesk-ai-production.up.railway.app/health)
- [Live Streamlit frontend](https://releasedesk-ai.streamlit.app/) — Streamlit Community Cloud, connected to Railway.

## Architecture
Streamlit web frontend (app.py) → HTTPS FastAPI/Pydantic → TF-IDF sparse vectors + cosine retrieval → grounded extractive answer with source passages. An optional Gemini synthesis mode uses the same retrieved passages. The API loads 4 Markdown documents at startup (16 sections) and is read-only by default. Relevance is a ranking score, not a calibrated confidence probability.

## Run locally (macOS/Linux)
```sh
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
pytest -v
uvicorn main:app --reload
```
Windows: use `.venv\Scripts\activate.bat` in CMD. Open http://127.0.0.1:8000/docs; in a second terminal from project root run `python3 -m http.server 5500 --directory frontend` and open http://127.0.0.1:5500. The default keyless mode uses real vector retrieval and returns exact evidence rather than inventing an answer.

To enable optional Gemini locally, install `pip install -r requirements-gemini.txt`, set ENABLE_GEMINI=true and GEMINI_API_KEY in backend/.env, and restart. Model configured with CHAT_MODEL. Gemini synthesis is optional and must be tested with your own key; no key is included. Do not enable it for an unrestricted public endpoint without appropriate rate limits and budget controls.

## API contract
- GET / — service metadata
- GET /health — readiness, number of docs and chunks, answer engine
- GET /documents — document titles and chunk counts
- POST /ask — validated JSON: {"question":"When should we roll back a release?","top_k":3}; returns answer, source sections, ranked scores, mode and status
- POST /documents (201), POST /upload (201), DELETE /documents/{title} (200) — administrator-only in controlled environments. The default public demo disables them (403). Set ADMIN_KEY in local .env and supply X-Admin-Key; never commit/share the key. Only use public or invented inputs. Changes are in-memory and disappear on restart.
- malformed input → 422; invalid file → 400; too large → 413; missing document → 404; provider unavailable → 502.

## Deployment
Create a public GitHub repository and upload source, not `.env` or virtual environments. Railway: import the repository, set service root directory to `backend`, Dockerfile builder, start command `uvicorn main:app --host 0.0.0.0 --port $PORT`. The Dockerfile already sets this command. Generate a public HTTPS domain and verify /health and /docs. Keep ENABLE_GEMINI=false and ADMIN_KEY unset for the cost-free read-only AI workflow. Hosting itself may consume trial/free credits. Do not upgrade without approval.

The published frontend is Streamlit Community Cloud (Option B, chosen after Vercel verification was blocked). Import the same public repo, branch main, root file app.py, Python 3.12, no secrets. For local frontend against live API run `pip install -r requirements.txt && streamlit run app.py` from root. The optional HTML client remains in frontend/ for local testing or alternative static hosting. For Vercel: import the same repository, root directory `frontend`, framework Other, no build command. Before deploying, update DEFAULT_API in frontend/index.html to your actual Railway URL, or connect manually in the UI. Set ALLOWED_ORIGINS at Railway to the exact production frontend origin(s) after deployment (for local development use localhost and 127.0.0.1 origins or *). Netlify can also host the frontend folder. Test live frontend → Railway /ask on a phone. See DEPLOYMENT.md and submission checklist.

## AI limitations and safeguards
The keyless model uses corpus-learned TF-IDF weights and a small terminology map; it is not a neural LLM or semantic embedding service. It extracts the highest-ranked matching passage, may mis-rank paraphrased or mixed-topic questions, and abstains on weak matches. No tool execution or operational actions. Gemini mode is optional, has grounding instructions, but can still hallucinate and should be reviewed. User questions are not stored; public mode is read-only, no customer data or credential collection. CORS is not authentication. Admin writes are disabled by default and are not a multi-tenant document store. Do not upload private documents. No production guarantees.

## Tests and submission
Automated API tests and evaluation scripts in backend/tests. Postman collection includes read-only success/failure requests, run with base_url set to local or live backend. See evidence/ for 24 passing unit tests, 23/24 retrieval benchmark cases, seven passing live Railway HTTPS tests, and Streamlit frontend validation. LinkedIn text is a draft for the student to personalize and post after public links are verified; no social post has been made. 
