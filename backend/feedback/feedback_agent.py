import json
import os
from typing import Optional

FEEDBACK_LOG_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "feedback_log.jsonl"
)

def store_feedback(
    question: str,
    our_answer: str,
    student_feedback: str,
    correct_final: Optional[str]
):
    record = {
        "question": question,
        "our_answer": our_answer,
        "student_feedback": student_feedback,
        "correct_final_answer": correct_final
    }

    with open(FEEDBACK_LOG_PATH, "a") as f:
        f.write(json.dumps(record) + "\n")

    # Future improvement with DSPy:
    # - Load all records from feedback_log.jsonl
    # - Create (input -> corrected_output) pairs
    # - Use DSPy to optimize the solver's style / correctness automatically.
    # This is how we build a human-in-the-loop improvement loop.
