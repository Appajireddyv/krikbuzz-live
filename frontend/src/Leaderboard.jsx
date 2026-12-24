import { useEffect, useState } from "react";
import { api } from "./api";

export default function Leaderboard({ userId, latestSeq }) {
  const [rows, setRows] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api("/api/matches/demo/leaderboard")
      .then((data) => {
        setRows(data.leaderboard);
        setError("");
      })
      .catch(() => setError("Could not load the leaderboard."));
  }, [latestSeq]);

  return (
    <section className="card">
      <h2>Leaderboard</h2>
      {error && <p role="alert" className="error">{error}</p>}
      {!rows && !error && <p>Loading…</p>}
      {rows?.length === 0 && <p>No predictions yet. Be the first!</p>}
      {rows?.length > 0 && (
        <ol>
          {rows.slice(0, 10).map((row) => (
            <li key={row.user_id}>
              {row.user_id === userId ? <strong>{row.name} (you)</strong> : row.name}
              : {row.points} pts
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}