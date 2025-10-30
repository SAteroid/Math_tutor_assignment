from fastapi import FastAPI, Request, HTTPException 
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from fastapi.middleware.cors import CORSMiddleware

from retrieval.retriever import retrieve_from_kb, SIM_THRESHOLD
from retrieval.vector_store import vector_store
from benchmark.jee_benchmark import run_jeebench_eval_async

# backend/main.py (replace the old line) 
from guardrails.gateway_middleware import gateway_input_check, gateway_output_check
from router_graph import solve_question
from feedback.feedback_agent import store_feedback

app = FastAPI(
    title="Math Professor Agent",
    description="Agentic-RAG Math Tutor with FAISS KB, MCP Web Search, Guardrails, and Human Feedback",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # in production lock this down
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SolveRequest(BaseModel):
    question: str

class SolveResponse(BaseModel):
    answer_steps: str
    final_answer: str
    source: str
    confidence: float
    citations: List[str]

@app.post("/solve", response_model=SolveResponse)
async def solve_endpoint(req: SolveRequest, request: Request):
    # 1. INPUT GUARDRAILS
    guard_res = gateway_input_check(req.question, request)
    if guard_res["blocked"]:
        return SolveResponse(
            answer_steps=guard_res["message"],
            final_answer="N/A",
            source="blocked",
            confidence=0.0,
            citations=[]
        )

    sanitized_q = guard_res["sanitized_question"]

    # 2. SOLVE VIA ROUTER
    draft_answer = await solve_question(sanitized_q)

    # 3. OUTPUT GUARDRAILS
    checked = gateway_output_check(draft_answer)

    return SolveResponse(**checked)

class FeedbackRequest(BaseModel):
    question: str
    our_answer: str
    student_feedback: str
    correct_final_answer: Optional[str] = None

@app.post("/feedback")
async def feedback_endpoint(req: FeedbackRequest):
    store_feedback(
        question=req.question,
        our_answer=req.our_answer,
        student_feedback=req.student_feedback,
        correct_final=req.correct_final_answer
    )
    return {
        "status": "ok",
        "msg": "Thanks, your feedback helps improve the math tutor."
    }

@app.get("/benchmark/jeebench")
async def benchmark_endpoint():
    return await run_jeebench_eval_async()


class RouteDiagRequest(BaseModel):
    question: str
    k: int = 3
  
@app.post("/admin/reload_kb")
def admin_reload_kb():
    try:
        vector_store.reload_kb()
        return {"status": "ok", "kb_count": len(vector_store.records)}
    except Exception as e:
        import traceback; traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"reload_kb failed: {e}")

@app.post("/diagnostics/route")
def diagnostics_route(req: RouteDiagRequest):
    hits = retrieve_from_kb(req.question, k=req.k)
    return {
        "threshold": SIM_THRESHOLD,
        "hits": [
            {"score": round(h["score"], 3), "id": h["id"], "question": h["question"]}
            for h in hits
        ]
    }

 