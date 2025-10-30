import os, json, re
from typing import Dict, Any
from router_graph import solve_question

BENCH_PATH = os.path.abspath(
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "benchmark", "jee_math.json")
)

def _normalize(s: str) -> str:
    if not s:
        return ""
    s = s.strip().lower()
    # remove common prefixes like "i =", "answer =", etc.
    s = re.sub(r"^\s*(i|ans|answer)\s*=\s*", "", s)
    # remove spaces
    s = s.replace(" ", "")
    # unify pi symbol
    s = s.replace("π", "pi")
    # optional: normalize logs
    s = s.replace("ln", "log")
    return s

async def run_jeebench_eval_async() -> Dict[str, Any]:
    try:
        with open(BENCH_PATH, "r") as f:
            dataset = json.load(f)
    except FileNotFoundError:
        return {"error": f"jee_math.json not found at {BENCH_PATH}"}

    total = correct = kb_total = kb_correct = web_total = web_correct = 0

    for item in dataset:
        total += 1
        q = (item.get("question") or "").strip()
        gold = (item.get("answer") or "").strip()

        result = await solve_question(q)
        pred = (result.get("final_answer") or "").strip()

        right = _normalize(pred) == _normalize(gold)
        if right: correct += 1

        src = result.get("source")
        if src == "KB":
            kb_total += 1
            if right: kb_correct += 1
        elif src == "Web/MCP":
            web_total += 1
            if right: web_correct += 1

    return {
        "total_questions": total,
        "overall_accuracy": (correct/total) if total else 0.0,
        "kb_accuracy": (kb_correct/kb_total) if kb_total else None,
        "web_accuracy": (web_correct/web_total) if web_total else None
    }
