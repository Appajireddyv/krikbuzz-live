import { useEffect, useState } from "react";
import { api } from "./api";
import useLiveBalls from "./useLiveBalls";
import PredictPanel from "./PredictPanel";
import Leaderboard from "./Leaderboard";
import ChatPanel from "./chatPanel";
import AskPanel from "./AskPanel";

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
  const latestSeq = balls[0]?.seq;

  useEffect(() => {
    api("/api/matches")
      .then((data) => {
        const currentMatch = Array.isArray(data.matches)
          ? data.matches.find((item) => item.id === "demo")
          : null;
        if (!currentMatch) {
          setMatch(null);
          setError("Match not found.");
          return;
        }
        setMatch(currentMatch);
        setError("");
      })
      .catch(() => {
        setMatch(null);
        setError("Could not load the score.");
      });
  }, [latestSeq]);

  return (
    <main>
      <header>
        <h1>Krikbuzz Live</h1>
        <p>Hi {session.user.name} · <span role="status">{status}</span></p>
      </header>

      {error && <p role="alert" className="error">{error}</p>}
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