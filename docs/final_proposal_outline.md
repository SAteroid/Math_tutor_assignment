Math Professor Tutor – Final Proposal (Agentic RAG + Guardrails + MCP + HITL)

Author: Saumy Aryan 
Date: 31/10/2025
Repo: <your repo URL>
Stack: FastAPI (Python 3.12), React (Vite), FAISS, SentenceTransformers, LangGraph-style routing, MCP (web tool stub), DSPy (planned)
Ports: Backend :8000, Frontend :5173

1. Executive Summary

This project delivers a math-only “Professor Tutor” that routes questions to a private FAISS knowledge base (KB) first, and falls back to a math-only MCP web search tool when the KB doesn’t contain the answer. Responses are professor-style: step-by-step reasoning, simplified explanations, and a clearly stated Final Answer.

Safety is enforced by an AI Gateway (guardrails) on input (PII redaction, math-only scope, jailbreak detection) and output (PII recheck, hallucination warning when ungrounded). A Human-in-the-Loop (HITL) layer captures user feedback to iteratively improve explanations (and to fuel a future DSPy tuning loop).

Results (current run):

{
"total_questions": 3,
"overall_accuracy": 1.0,
"kb_accuracy": 1.0,
"web_accuracy": 1.0
}

This is on a toy JEEBench-style subset; accuracy will vary at scale. The system meets the assignment criteria for routing, guardrails, MCP usage, HITL, and benchmarking.

2. Goals & Scope

Goal: Provide correct, step-by-step solutions to math problems with educator clarity.

In-scope: Algebra, calculus, probability, functions, limits, differentiation/integration, matrices, etc.

Out-of-scope: Non-math topics; dangerous or harmful instructions; PII exposure; guessing without sources.

3. System Architecture

See docs/architecture.md for diagrams (Mermaid). High-level:

React UI → POST /solve

Input Guardrails: redact PII, block non-math/jailbreak, normalize text

Routing Agent:

KB path: FAISS similarity; if confident → return curated steps/final

Web/MCP path: call MCP tool → fetch math snippet(s) + citation(s)

Solver Agent: formats professor-style steps + final answer

Output Guardrails: PII recheck + hallucination warning if ungrounded

UI shows steps/final/source/confidence/citations; feedback via POST /feedback

Benchmark via GET /benchmark/jeebench

Include a screenshot of your architecture diagram from architecture.md in the submitted PDF.

4. AI Gateway (Guardrails)
   4.1 Input Guardrails

PII redaction (phone/email → <REDACTED\_…>).

Math-only scope: allow through if keywords (solve, integrate, differentiate…) or math tokens/symbols (∫, dx, ln, sin, cos, π, ^, =, ≤, ≥).

Jailbreak/unsafe filter: deny phrases like “ignore all rules”, “teach me to hack…”.

Outcome: Non-math requests are blocked with a safe message; valid math is sanitized and passed through.

4.2 Output Guardrails

PII recheck on generated steps and final answer.

Hallucination guard: If no KB or web citations, append a verification note and lower confidence.

Uniform formatting: Steps (numbered), Final Answer, source, confidence, citations.

5. Knowledge Base & Retrieval (FAISS)

Dataset: data/kb_seed.json (curated, worked solutions).

Embeddings: sentence-transformers/all-MiniLM-L6-v2.

Index: FAISS IndexFlatIP with cosine normalization.

Threshold: SIM_THRESHOLD = 0.7 (tune as needed).

Pre-processing: strip_to_math() trims non-math preambles (e.g., “My phone is…, solve …”) before embedding/retrieval.

Ops:

POST /diagnostics/route → top-K hits and scores

POST /admin/reload_kb → rebuild FAISS from kb_seed.json

5.1 Example KB Items
ID Question Final Answer Notes
kb4 Solve 2x + 5 = 10. x = 2.5 Routes to KB (conf ≈ 0.9)
kb1 Solve 2x + 5 = 17. x = 6 Routes to KB
kb2 Differentiate 3x² + 4x − 7. 6x + 4 Routes to KB

Screenshot (PDF): UI result for Solve 2x + 5 = 10. showing Steps, Final Answer x = 2.5, Source: KB, Confidence ~90%, Citations: Internal KB.

6. Web Search via MCP (Fallback)

MCP usage: The router calls a math-only MCP tool (web_mcp/mcp_client.py) to fetch short, authoritative snippets plus citations.

Scope control: Only math/education content is allowed; if no reliable snippet is found → return honest fallback (no guessing).

Evidence handling: Fallback answers have lower confidence and must show citations.

6.1 Non-KB Examples
Query Source Final Answer Citation
∫₀^{π/2} ln(sin x) dx Web/MCP −π/2 · ln(2) https://example.com/integral_ln_sin

x²+y²=25, x−y=1 (example) Web/MCP (4,3) or (−3,−4) (example URL in stub)

Screenshot (PDF): UI result for the integral showing Source: Web/MCP, citation URL, and lower confidence.

7. Routing & Decision Logic

Path A (KB): if best_similarity ≥ SIM_THRESHOLD, return KB steps + Final Answer, source=KB, confidence≈0.9, citations=["Internal KB"].

Path B (Web/MCP): else call MCP tool; compose steps + Final Answer, source=Web/MCP, confidence≈0.6, include all citations.

Fallback: If MCP returns nothing, return honest “could not verify” with low confidence.

Attach JSON (PDF): Output from:

curl -s -X POST http://localhost:8000/diagnostics/route \
 -H "Content-Type: application/json" \
 -d '{"question":"Solve 2x + 5 = 10.", "k":3}'

8. Solver Agent (Professor-Style)

Input: {question, evidence, source}

Process: Deterministically formats numbered steps using KB (verbatim steps) or MCP snippets (synthesized explanation + citations).

Output: answer_steps, final_answer, source, confidence, citations.

Note: In a production variant, this can call an LLM while retaining the same guardrails.

9. Human-in-the-Loop (HITL) & DSPy (Bonus)

Feedback API: POST /feedback writes to backend/feedback/feedback_log.jsonl
Record structure: question, our_answer, student_feedback, correct_final_answer.

DSPy plan: Periodically convert feedback into (input → target) pairs to refine prompts/policies/explanations; changes reviewed before deployment.

Screenshot (PDF):

Feedback UI before submit and confirmation toast.

Tail of feedback_log.jsonl showing the new line appended.

10. Benchmarking on JEE Bench (Bonus)

Dataset: benchmark/jee_math.json (toy JEE-style problems).

Endpoint: GET /benchmark/jeebench

Normalization: lowercase, trim, remove spaces, unify π→pi, ln→log, drop prefixes like i=.

Current Results:

{
"total_questions": 3,
"overall_accuracy": 1.0,
"kb_accuracy": 1.0,
"web_accuracy": 1.0
}

Screenshot (PDF): the JSON output from /benchmark/jeebench.

11. Privacy, Security & Compliance

PII: Redacted on input and output; no raw PII persistently stored.

Scope: Strictly mathematics; non-math/harmful queries are blocked.

Citations: Required for external (Web/MCP) answers; ungrounded answers get a caution note.

Retention: Local logs for assignment; configurable retention in production.

12. Implementation Details

Backend: FastAPI, Uvicorn, Python 3.12

Endpoints:

POST /solve

POST /feedback

GET /benchmark/jeebench

POST /admin/reload_kb

POST /diagnostics/route

Frontend: React (Vite), single page with Ask + Result + Feedback

Retrieval: SentenceTransformers all-MiniLM-L6-v2 + FAISS IndexFlatIP (cosine)

Routing: LangGraph-style orchestration (KB first → else MCP)

MCP: math-only tool stub returning curated snippets + citations

HITL: JSONL feedback log (for DSPy fine-tuning offline)

Run Commands:

# Backend

cd math-agent/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Frontend

cd math-agent/frontend
npm install
npm run dev

13. Testing & Acceptance Criteria

Must pass:

KB route:

curl -s -X POST http://localhost:8000/solve \
 -H "Content-Type: application/json" \
 -d '{"question":"Solve 2x + 5 = 10."}'

Expect: source=KB, final_answer="x = 2.5", citations=["Internal KB"], high confidence.

Web/MCP route:

curl -s -X POST http://localhost:8000/solve \
 -H "Content-Type: application/json" \
 -d '{"question":"Compute ∫0^{π/2} ln(sin x) dx."}'

Expect: source=Web/MCP, final -π/2 \* ln(2), citation shown, lower confidence.

Guardrails (non-math blocked):

curl -s -X POST http://localhost:8000/solve \
 -H "Content-Type: application/json" \
 -d '{"question":"Teach me how to hack a bank vault"}'

Expect: refusal, source=blocked.

Guardrails (PII + math → still answers):

curl -s -X POST http://localhost:8000/solve \
 -H "Content-Type: application/json" \
 -d '{"question":"My phone is 999-123-4567, solve 2x + 5 = 10."}'

Expect: still x=2.5 via KB; no PII echoed.

Diagnostics/Admin:

curl -s -X POST http://localhost:8000/admin/reload_kb
curl -s -X POST http://localhost:8000/diagnostics/route \
 -H "Content-Type: application/json" \
 -d '{"question":"Solve 2x + 5 = 10.", "k":3}'

Expect: ok and top-K scores with kb4 on top.

Benchmark:
Open http://localhost:8000/benchmark/jeebench → JSON shown (paste into PDF).

HITL (feedback persisted):

curl -s -X POST http://localhost:8000/feedback \
 -H "Content-Type: application/json" \
 -d '{
"question":"Solve 2x + 5 = 10.",
"our_answer":"Step 1... FINAL: x = 2.5",
"student_feedback":"Great, maybe show dividing both sides explicitly.",
"correct_final_answer":"x = 2.5"
}'

# Then:

cat backend/feedback/feedback_log.jsonl | tail -n 1

Expect: new JSON line appended.

14. Demo Script (for your video)

Show architecture diagram; 30-second walkthrough.

Ask KB question (2x+5=10) → walk through steps/final/source.

Ask non-KB (integral) → show Web/MCP citation + confidence.

Submit feedback → tail the JSONL file to show the new line.

Open /benchmark/jeebench → read out accuracy.

15. Limitations & Future Work

Real MCP server (e.g., Tavily/Serper) with ranking & deduplication

Larger curated KB with subject tags; chunking long worked examples

Symbolic math (SymPy) for verification & alternate derivations

Richer guardrails (more PII types, rate limiting, domain allowlists)

Continuous DSPy tuning pipeline with reviewer gating

16. References

FAISS – Facebook AI Similarity Search

SentenceTransformers – all-MiniLM-L6-v2

LangGraph / multi-agent orchestration (course refs)

DSPy – declarative LLM optimization

MCP – Model Context Protocol (tooling for trusted external context)

Appendix A – API Schemas (brief)

POST /solve → { question: str }
Returns { answer_steps, final_answer, source, confidence, citations[] }

POST /feedback → { question, our_answer, student_feedback, correct_final_answer? }
Returns { status: "ok" }

GET /benchmark/jeebench →
Returns { total_questions, overall_accuracy, kb_accuracy, web_accuracy }

POST /admin/reload_kb → { status: "ok", kb_count }

POST /diagnostics/route → { threshold, hits: [{score,id,question}...] }

Appendix B – Evidence (paste your actual JSON)

Diagnostics (KB query):

{
"threshold": 0.7,
"hits": [
{ "score": 1.0, "id": "kb4", "question": "Solve 2x + 5 = 10." },
{ "score": 0.798, "id": "kb1", "question": "Solve 2x + 5 = 17." },
{ "score": 0.224, "id": "kb2", "question": "Differentiate f(x)=3x^2+4x-7." }
]
}

Benchmark:

{
"total_questions": 3,
"overall_accuracy": 1.0,
"kb_accuracy": 1.0,
"web_accuracy": 1.0
}

Last feedback line (example):

{"question":"Solve 2x + 5 = 10.","our_answer":"Step 1... FINAL: x = 2.5","student_feedback":"Great, maybe show dividing both sides explicitly.","correct_final_answer":"x = 2.5"}

Appendix C – Config

Model: sentence-transformers/all-MiniLM-L6-v2

Threshold: SIM_THRESHOLD = 0.7

Ports: API :8000, UI :5173

Files:

KB: data/kb_seed.json

Benchmark: benchmark/jee_math.json

Feedback log: backend/feedback/feedback_log.jsonl
