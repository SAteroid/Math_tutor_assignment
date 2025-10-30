import React, { useState } from "react";
import { callSolve, sendFeedback } from "./api";

export default function App() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState(null);

  const [studentFeedback, setStudentFeedback] = useState("");
  const [correctFinal, setCorrectFinal] = useState("");

  async function handleAsk() {
    if (!question.trim()) return;
    try {
      const data = await callSolve(question);
      setResult(data);
    } catch (err) {
      console.error("Error calling /solve:", err);
      setResult({
        answer_steps: "Error contacting backend.",
        final_answer: "N/A",
        source: "error",
        confidence: 0,
        citations: []
      });
    }
  }

  async function handleFeedback() {
    if (!result) return;

    try {
      const payload = {
        question,
        our_answer: result.answer_steps + "\nFINAL: " + result.final_answer,
        student_feedback: studentFeedback,
        correct_final_answer: correctFinal
      };

      await sendFeedback(payload);

      setStudentFeedback("");
      setCorrectFinal("");
      alert("Thanks! Your feedback helps improve the tutor.");
    } catch (err) {
      console.error("Error sending feedback:", err);
      alert("Couldn't send feedback. Check console.");
    }
  }

  return (
    <div style={{
      maxWidth: "800px",
      margin: "2rem auto",
      fontFamily: "system-ui, sans-serif",
      lineHeight: 1.4
    }}>
      <h2>Math Professor Tutor </h2>
      <p>Ask a math question. I’ll check my internal knowledge base first. If I can’t find it, I’ll try a safe math-only web lookup.</p>

      <textarea
        style={{
          width: "100%",
          minHeight: "100px",
          fontFamily: "monospace",
          fontSize: "14px",
          padding: "0.75rem",
          border: "1px solid #ccc",
          borderRadius: "6px",
          background: "#fff"
        }}
        placeholder="Example: Solve 2x + 5 = 17."
        value={question}
        onChange={e => setQuestion(e.target.value)}
      />

      <button
        style={{
          marginTop: "1rem",
          padding: "0.5rem 1rem",
          cursor: "pointer",
          borderRadius: "6px",
          border: "1px solid #222",
          background: "#fff"
        }}
        onClick={handleAsk}
      >
        Solve
      </button>

      {result && (
        <div style={{
          marginTop: "2rem",
          border: "1px solid #ccc",
          borderRadius: "8px",
          padding: "1rem",
          background: "#fafafa"
        }}>
          <h3>Step-by-step reasoning</h3>
          <pre style={{
            whiteSpace: "pre-wrap",
            background: "#fff",
            border: "1px solid #eee",
            padding: "0.75rem",
            borderRadius: "4px",
            fontSize: "14px",
            overflowX: "auto"
          }}>
            {result.answer_steps}
          </pre>

          <h3>Final Answer</h3>
          <div style={{ fontWeight: "bold", fontSize: "16px" }}>
            {result.final_answer}
          </div>

          <p style={{ fontSize: "14px", color: "#444" }}>
            <b>Source:</b> {result.source}<br/>
            <b>Confidence:</b> {Math.round((result.confidence ?? 0) * 100)}%<br/>
            <b>Citations:</b>{" "}
            {(result.citations && result.citations.length > 0)
              ? result.citations.join(", ")
              : "None"}
          </p>

          <h4>Was this clear and correct?</h4>
          <textarea
            style={{
              width: "100%",
              minHeight: "70px",
              fontFamily: "monospace",
              fontSize: "14px",
              padding: "0.5rem",
              borderRadius: "6px",
              border: "1px solid #ccc",
              background: "#fff"
            }}
            placeholder="Tell us what was confusing or wrong..."
            value={studentFeedback}
            onChange={e => setStudentFeedback(e.target.value)}
          />
          <input
            style={{
              width: "100%",
              marginTop: "0.5rem",
              padding: "0.5rem",
              fontFamily: "monospace",
              fontSize: "14px",
              borderRadius: "6px",
              border: "1px solid #ccc",
              background: "#fff"
            }}
            placeholder="If you know the correct final answer, type it here (optional)"
            value={correctFinal}
            onChange={e => setCorrectFinal(e.target.value)}
          />

          <button
            style={{
              marginTop: "0.75rem",
              padding: "0.5rem 1rem",
              cursor: "pointer",
              borderRadius: "6px",
              border: "1px solid #222",
              background: "#fff"
            }}
            onClick={handleFeedback}
          >
            Submit Feedback
          </button>
        </div>
      )}

      <div style={{
        marginTop: "2rem",
        fontSize: "12px",
        color: "#666",
        background: "#fff",
        border: "1px solid #eee",
        borderRadius: "6px",
        padding: "0.75rem"
      }}>
        <p>
          Note: This tutor is restricted to mathematics. It uses an internal knowledge base first (FAISS),
          then a math-only web/MCP lookup. If it can’t verify a result, it will say so instead of guessing.
        </p>
      </div>
    </div>
  );
}
