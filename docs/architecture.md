# Math Professor Agent – Architecture

## High-level flow
- React UI calls FastAPI `/solve`.
- Input Guardrails (AI Gateway) enforce math-only, PII redaction, jailbreak checks.
- Router Agent:
  - tries FAISS KB first; if confident → KB branch,
  - else calls MCP web-search tool → Web/MCP branch.
- Solver Agent formats professor-style steps + final answer.
- Output Guardrails recheck PII + add hallucination warning if ungrounded.
- UI can POST `/feedback` (Human-in-the-Loop). Benchmark at `/benchmark/jeebench`.


flowchart LR
  A[React UI] -->|POST /solve| B[FastAPI API]
  B --> C[[Input Guardrails<br/>PII redact • Math-only • Jailbreak]]
  C -- blocked --> R([Safe refusal])
  C -- pass --> D[Router Agent (LangGraph-like)]

  D -- KB hit --> E[(FAISS Vector Store)]
  E --> F[Solver Agent<br/>(Math professor)]

  D -- KB miss --> G[[MCP Web Search Tool]]
  G --> F

  F --> H[[Output Guardrails<br/>PII recheck • Hallucination notice]]
  H -->|JSON| A

  A -->|POST /feedback| I[(feedback_log.jsonl)]
  I -. offline .-> J[[DSPy tuning loop]]

  A -->|GET /benchmark/jeebench| K[[Benchmark Runner<br/>JEEBench subset]]
