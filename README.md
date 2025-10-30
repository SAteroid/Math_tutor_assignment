# Math Professor Tutor — Agentic RAG (FAISS) + Guardrails + MCP + HITL

A **math-only** tutoring agent (FastAPI backend + React frontend) that:

1. consults a FAISS knowledge base first (SentenceTransformers → cosine),
2. falls back to a math-only MCP web-search stub,
3. answers like a patient professor (numbered steps + clear **Final Answer**),
4. enforces input/output guardrails (PII redaction, jailbreak filters, hallucination warnings), and
5. captures human feedback (HITL) for continuous improvement.

> Ports: **Backend** `:8000`, **Frontend** `:5173`

---

## Quick links

* Backend: `math-agent/backend`
* Frontend: `math-agent/frontend`
* KB data: `data/kb_seed.json`
* Feedback log: `backend/feedback/feedback_log.jsonl`
* Swagger UI: `http://localhost:8000/docs`

---

# Features

* **KB-first RAG**: SentenceTransformers + FAISS with configurable `SIM_THRESHOLD`.
* **MCP web fallback**: math-only search stub returning snippets + citations (pluggable).
* **Guardrails**: middleware enforces math-only scope, PII redaction, jailbreak checks, output recheck.
* **Professor-style responses**: numbered step-by-step reasoning + `Final Answer`.
* **HITL**: `/feedback` stores reviewer-friendly JSONL for DSPy tuning later.
* **Benchmarking**: JEE-style evaluation and diagnostics endpoints.

---

# Repo layout

```
math-agent/
  backend/
    main.py
    router_graph.py
    solver_agent.py
    requirements.txt
    guardrails/
      pii.py  policy.py  gateway_middleware.py
    retrieval/
      embedder.py  vector_store.py  retriever.py
    web_mcp/
      mcp_client.py
    feedback/
      feedback_agent.py  feedback_log.jsonl
    benchmark/
      jee_benchmark.py
  data/
    kb_seed.json
  benchmark/
    jee_math.json
  frontend/
    src/
      main.jsx App.jsx api.js
  docs/
    architecture.md final_proposal_outline.md
  README.md
```

---

# Requirements

* Python 3.12
* Node 18+ / npm
* `faiss-cpu` (or FAISS build for your platform)
* `sentence-transformers`
* FastAPI, Uvicorn
* (Optional) SymPy for symbolic verification

Backend dependencies: `backend/requirements.txt`

---

# Setup & Quickstart

Backend:

```bash
cd math-agent/backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# optional: create backend/.env to override defaults
uvicorn main:app --reload --host 0.0.0.0 --port 8000
# Swagger: http://localhost:8000/docs
```

Frontend:

```bash
cd math-agent/frontend
npm install
npm run dev   # http://localhost:5173
```

---

# Configuration (`backend/.env` - optional)

```
EMBED_MODEL=sentence-transformers/all-MiniLM-L6-v2
SIM_THRESHOLD=0.7
API_HOST=0.0.0.0
API_PORT=8000
CORS_ALLOW_ORIGINS=*
```

`SIM_THRESHOLD` controls whether KB answer is trusted (higher → stricter).

---

# API (examples)

### POST /solve

Request:

```json
{ "question": "Compute ∫0^{π/2} ln(sin x) dx." }
```

Response:

```json
{
  "answer_steps": ["1. ...", "2. ...", "3. ..."],
  "final_answer": "-(π/2) ln 2",
  "source": "kb",            // or "web_fallback"
  "confidence": 0.92,
  "citations": []
}
```

cURL:

```bash
curl -X POST http://localhost:8000/solve \
  -H "Content-Type: application/json" \
  -d '{"question":"Compute ∫0^{π/2} ln(sin x) dx."}'
```

### POST /feedback

Request:

```json
{
  "question": "...",
  "our_answer": "...",
  "student_feedback": "step 2 unclear",
  "correct_final_answer": "..."
}
```

Response:

```json
{ "status": "ok" }
```

Stored in: `backend/feedback/feedback_log.jsonl`

### Admin / Diagnostics

* `POST /admin/reload_kb` — rebuild FAISS from `data/kb_seed.json`.
* `POST /diagnostics/route` — simulate routing with `{ "threshold": 0.7 }` → returns hits.

---

# Guardrails & Safety

* **Input**: math-only scope, PII detection & redaction, jailbreak filters (middleware).
* **Output**: PII recheck; hallucination warning appended when confidence is low or provenance weak.
* **Implementation**: `backend/guardrails/gateway_middleware.py` + `policy.py`

---

# Development notes & tips

* Start with a small KB and `SIM_THRESHOLD=0.5` for easier testing; raise to `0.7+` for production.
* Use `POST /diagnostics/route` to inspect top FAISS hits and tune chunking/threshold.
* Add unit tests for retriever similarity, guardrail filters, and feedback logging.
* Consider SymPy integration to verify symbolic results & compute alternate derivations.

---

# Roadmap

* Plug a real MCP search (Serper/Tavily), ranking & dedupe.
* Curate larger KB, chunk steps, add subject tagging.
* Integrate SymPy for verification.
* DSPy automated tuning loop with human reviewer approval.

---

# Contributing

1. Fork & branch from `main`.
2. Keep PRs focused and test-covered (esp. guardrails & retriever).
3. Update `docs/architecture.md` for design changes.

---

# License

Suggested: **MIT**. Add a `LICENSE` file with your chosen terms.

---

# Acknowledgements

FAISS • SentenceTransformers • LangGraph patterns • MCP concepts • DSPy (planned)

---

