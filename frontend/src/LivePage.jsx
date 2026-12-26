import { useEffect, useState } from "react";
import { api } from "./api";
import useLiveBalls from "./useLiveBalls";
import AskPanel from "./AskPanel";
import PredictPanel from "./PredictPanel";
import Leaderboard from "./Leaderboard";
import ChatPanel from "./chatPanel";
import AdminPanel from "./AdminPanel";

function ballText(ball) {
  if (ball.is_wicket) return "WICKET";
  const runs = ball.runs + ball.extras;
  if (ball.extra_type === "wide") return `${runs} wide`;
  if (ball.extra_type === "noball") return `${runs} no-ball`;
  return runs === 1 ? "1 run" : `${runs} runs`;
}

export default function LivePage({ session, onLogout }) {
  const { balls, chats, status } = useLiveBalls("demo");
  const [match, setMatch] = useState(null);
  const [error, setError] = useState("");
  const [attempt, setAttempt] = useState(0);
  const latestSeq = balls[0]?.seq;

  useEffect(() => {
    api("/api/matches")
      .then((data) => {
        setMatch(data.matches.find((m) => m.id === "demo"));
        setError("");
      })
      .catch(() => setError("Could not load the score."));
  }, [latestSeq, attempt]);

  return (
    <main>
      <header>
        <h1>Krikbuzz Live</h1>
        <p>Hi {session.user.name} · <span role="status">{status}</span></p>
      </header>

      {status === "reconnecting" && (
        <p role="alert" className="banner">Connection lost. Missed balls will load when you're back.</p>
      )}
      {error && (
        <div>
          <p role="alert" className="error">{error}</p>
          <button onClick={() => setAttempt(attempt + 1)}>Try again</button>
        </div>
      )}
      {!match && !error && <p>Loading score…</p>}

      {match && (
        <section className="card" aria-label="Scoreboard" aria-live="polite">
          <h2>{match.team_a} vs {match.team_b}</h2>
          {match.score.scores.map((s) => (
            <p key={s.innings} className="score">
              {s.batting} <strong>{s.runs}/{s.wickets}</strong>
              <small> ({s.overs} ov, RR {s.run_rate})</small>
            </p>
          ))}
        </section>
      )}
      {session.user.role === "admin" && <AdminPanel token={session.token} />}
      <AskPanel token={session.token} />
      <PredictPanel token={session.token} latestSeq={latestSeq} />
      <Leaderboard userId={session.user.id} latestSeq={latestSeq} />
      <ChatPanel token={session.token} chats={chats} status={status} />

      <section className="card">
        <h2>Ball by ball</h2>
        {balls.length === 0 && <p>Waiting for the next ball…</p>}
        <ul>
          {balls.map((b) => (
            <li key={b.seq}>
              <strong>{b.over}.{b.ball}</strong> {b.bowler} to {b.batter}: {ballText(b)}
              {b.commentary && <p>{b.commentary}</p>}
            </li>
          ))}
        </ul>
      </section>

      <button onClick={onLogout}>Log out</button>
    </main>
  );
}