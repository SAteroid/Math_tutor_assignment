export async function callSolve(question) {
  const resp = await fetch("http://localhost:8000/solve", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question })
  });
  return resp.json();
}

export async function sendFeedback({ question, our_answer, student_feedback, correct_final_answer }) {
  const resp = await fetch("http://localhost:8000/feedback", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      question,
      our_answer,
      student_feedback,
      correct_final_answer
    })
  });
  return resp.json();
}
