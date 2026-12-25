import { useEffect, useState } from "react";
import { api } from "./api";

const URL = "/api/matches/demo/chat";

export default function ChatPanel({ token, chats, status }) {
  const [history, setHistory] = useState([]);
  const [text, setText] = useState("");
  const [error, setError] = useState("");
  const [sending, setSending] = useState(false);

  // Load recent messages at the start and again after a reconnect
  useEffect(() => {
    api(URL, null, token)
      .then((data) => setHistory(data.messages))
      .catch((err) => setError(err.message));
  }, [token, status]);

  // Merge history and live messages without duplicates, newest first
  const byId = new Map([...history, ...chats].map((m) => [m.id, m]));
  const messages = [...byId.values()].sort((a, b) => b.id - a.id).slice(0, 30);

  async function send(event) {
    event.preventDefault();
    if (!text.trim()) return;
    setSending(true);
    setError("");
    try {
      await api(URL, { text }, token);
      setText("");
    } catch (err) {
      setError(err.message);
    } finally {
      setSending(false);
    }
  }

  return (
    <section className="card">
      <h2>Fan chat</h2>
      <form onSubmit={send}>
        <label>
          Message
          <input value={text} onChange={(e) => setText(e.target.value)} maxLength={200} />
        </label>
        <button disabled={sending}>Send</button>
      </form>
      {error && <p role="alert" className="error">{error}</p>}
      {messages.length === 0 && <p>No messages yet. Say something!</p>}
      <ul>
        {messages.map((m) => (
          <li key={m.id}><strong>{m.name}:</strong> {m.text}</li>
        ))}
      </ul>
    </section>
  );
}