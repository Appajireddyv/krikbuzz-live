import { useState } from "react";
import { api } from "./api";

export default function AdminPanel({ token }) {
  const [message, setMessage] = useState("");
  const [sending, setSending] = useState(false);

  async function bowl() {
    setSending(true);
    try {
      // the empty body makes this a POST request
      const ball = await api("/api/matches/demo/simulate", {}, token);
      setMessage(`Added ball ${ball.over}.${ball.ball} (seq ${ball.seq})`);
    } catch (err) {
      setMessage(err.message);
    } finally {
      setSending(false);
    }
  }

  return (
    <section className="card">
      <h2>Admin controls</h2>
      <button disabled={sending} onClick={bowl}>Bowl next ball</button>
      <p role="status">{message}</p>
    </section>
  );
}