import { useState } from "react";
import { api } from "./api";

export default function AskPanel({ token }) {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(event) {
    event.preventDefault();
    if (!question.trim()) return;
    setLoading(true);
    setError("");
    setAnswer("");
    try {
      const data = await api("/api/matches/demo/ask", { question }, token);
      setAnswer(data.answer);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="card">
      <h2>Ask the match</h2>
      <form onSubmit={submit}>
        <label>
          Your question
          <input value={question} onChange={(e) => setQuestion(e.target.value)}
            maxLength={200} placeholder="Who is the top scorer?" />
        </label>
        <button disabled={loading}>{loading ? "Checking…" : "Ask"}</button>
      </form>
      {error && <p role="alert" className="error">{error}</p>}
      <p role="status">{answer}</p>
    </section>
  );
}