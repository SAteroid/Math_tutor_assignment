from typing import Dict, Any
from retrieval.retriever import retrieve_from_kb, is_confident_match
from web_mcp.mcp_client import mcp_web_search
from solver_agent import solve_with_context
import re

_MATH_PROMPT = re.compile(
    r"(solve|compute|evaluate|find|integral|integrate|differentiate|derivative|limit)[:\-\s]*",
    re.IGNORECASE
)

def strip_to_math(q: str) -> str:
    # If a math verb appears, keep what comes after it, otherwise keep q
    m = _MATH_PROMPT.search(q)
    if m:
        return q[m.end():].strip()
    # Fallback: if there is an equation or integral, keep from first math symbol
    sym = re.search(r"(∫|=|≤|≥|\^|sin|cos|tan|ln|log|lim|π)", q, re.IGNORECASE)
    if sym:
        return q[sym.start():].strip()
    return q


async def solve_question(question: str) -> Dict[str, Any]:
    math_query = strip_to_math(question)  # ⬅️ use this for retrieval

    # 1) Try KB with math-only query
    kb_hits = retrieve_from_kb(math_query, k=3)
    if is_confident_match(kb_hits):
        bundle = {"question": question, "evidence": kb_hits, "source": "KB"}
        return solve_with_context(bundle)

    # 2) Web/MCP with original question (helps the stub parser too)
    snippets = mcp_web_search(question)
    if snippets:
        bundle = {"question": question, "evidence": snippets, "source": "Web/MCP"}
        return solve_with_context(bundle)

    # 3) Honest fallback
    return {
        "answer_steps": (
            "I could not find a verified solution in my internal knowledge base "
            "or via the allowed math-only web/MCP search. "
            "Please provide the official steps or textbook solution, and I can learn from that."
        ),
        "final_answer": "N/A",
        "source": "Web/MCP",
        "confidence": 0.2,
        "citations": []
    }
