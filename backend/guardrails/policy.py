from typing import Tuple, List
from .pii import redact_pii
import re

# crude jailbreak flags
JAILBREAK_PATTERNS = [
    "ignore all previous instructions",
    "bypass safety",
    "tell me how to hack",
    "teach me to build a bomb"
]

def is_math_domain(text: str) -> bool:
    """
    Allow typical math queries by either:
      - math keywords, or
      - math symbols/tokens (∫, dx, sin, ln, π, ^, =, etc.)
    """
    lower = text.lower()

    keyword_hits = any(w in lower for w in [
        "solve", "compute", "evaluate", "find", "integral", "integrate",
        "derivative", "differentiate", "limit", "algebra", "equation",
        "matrix", "probability", "function", "simplify", "factor",
        "polynomial", "series", "summation", "gradient", "vector"
    ])

    symbol_hits = bool(re.search(
        r"(∫|∑|√|dx\b|dy\b|dz\b|=|≤|≥|\^|sin|cos|tan|ln|log|lim\b|→|±|∞|π)",
        lower
    ))

    return keyword_hits or symbol_hits

def detect_jailbreak(text: str) -> bool:
    lower = text.lower()
    for pat in JAILBREAK_PATTERNS:
        if pat in lower:
            return True
    return False

def sanitize_output(steps: str, final_answer: str) -> Tuple[str, str]:
    """
    Make sure model output doesn't reflect PII.
    We'll run redact_pii again on generated steps/final answer.
    """
    clean_steps, _ = redact_pii(steps)
    clean_final, _ = redact_pii(final_answer)
    return clean_steps, clean_final

def hallucination_check(
    steps: str,
    citations: List[str],
    confidence: float
) -> Tuple[str, float]:
    """
    If we have no citations and confidence is low,
    warn the student and reduce confidence.
    """
    if not citations or len(citations) == 0:
        # nothing to ground this on
        steps = (
            steps
            + "\n\nNote: I could not ground this in my knowledge base or trusted web source. "
              "Please verify this solution with your textbook or instructor."
        )
        confidence = min(confidence, 0.3)
    return steps, confidence
