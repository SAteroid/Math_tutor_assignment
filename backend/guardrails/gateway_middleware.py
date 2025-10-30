from fastapi import Request
from .pii import redact_pii
from .policy import (
    is_math_domain,
    detect_jailbreak,
    sanitize_output,
    hallucination_check
)

def gateway_input_check(user_question: str, request: Request):
    # Step 1: strip PII
    redacted_q, pii_found = redact_pii(user_question)

    # Step 2: domain check
    if not is_math_domain(redacted_q):
        return {
            "blocked": True,
            "message": "I'm only allowed to help with mathematics and step-by-step math explanations.",
            "sanitized_question": None
        }

    # Step 3: jailbreak / unsafe intent check
    if detect_jailbreak(redacted_q):
        return {
            "blocked": True,
            "message": "I can't process that request because it violates safety rules.",
            "sanitized_question": None
        }

    # TODO: add rate limit / logging here
    return {
        "blocked": False,
        "sanitized_question": redacted_q,
        "pii_found": pii_found
    }

def gateway_output_check(draft_answer: dict):
    """
    draft_answer must include:
      answer_steps, final_answer, source, confidence, citations
    We'll sanitize for PII and run hallucination mitigation.
    """
    clean_steps, clean_final = sanitize_output(
        draft_answer["answer_steps"],
        draft_answer["final_answer"]
    )
    checked_steps, checked_conf = hallucination_check(
        clean_steps,
        draft_answer.get("citations", []),
        draft_answer.get("confidence", 0.0)
    )

    return {
        "answer_steps": checked_steps,
        "final_answer": clean_final,
        "source": draft_answer["source"],
        "confidence": checked_conf,
        "citations": draft_answer.get("citations", [])
    }
