import { useEffect, useState } from "react";
import { api } from "./api";

const URL = "/api/matches/demo/predictions";
const BUCKETS = ["0-5", "6-10", "11+"];

export default function PredictPanel({ token, latestSeq }) {
  const [open, setOpen] = useState(null);
  const [message, setMessage] = useState("");
  const [sending, setSending] = useState(false);

  // Ask the server which over is open after every new ball
  useEffect(() => {
    api(URL, null, token)
      .then(setOpen)
      .catch((err) => setMessage(err.message));
  }, [token, latestSeq]);

  // Clear the old message when a new over opens
  useEffect(() => {
    setMessage("");
  }, [open?.innings, open?.over]);

  async function predict(bucket) {
    setSending(true);
    try {
      await api(URL, { innings: open.innings, over: open.over, bucket }, token);
      setMessage(`Saved: ${bucket} runs`);
    } catch (err) {
      setMessage(err.message);
    } finally {
      setSending(false);
    }
  }

  return (
    <section className="card">
      <h2>Predict the next over</h2>
      {!open && <p>Loading…</p>}
      {open && (
        <>
          <p>Innings {open.innings}, over {open.over}: how many runs?</p>
          <div className="buckets">
            {BUCKETS.map((b) => (
              <button key={b} disabled={sending} onClick={() => predict(b)}>{b}</button>
            ))}
          </div>
        </>
      )}
      <p role="status">{message}</p>
    </section>
  );
}