import { useState } from "react";
import { api } from "./api";

export default function AuthPage({ onLogin }) {
  const [isSignup, setIsSignup] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(event) {
    event.preventDefault();
    setError("");
    setLoading(true);
    const body = Object.fromEntries(new FormData(event.target));
    try {
      onLogin(await api(`/api/auth/${isSignup ? "signup" : "login"}`, body));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main>
      <h1>Krikbuzz Live</h1>
      <h2>{isSignup ? "Create account" : "Log in"}</h2>
      <form onSubmit={submit}>
        {isSignup && (
          <label>Name<input name="name" required autoComplete="name" /></label>
        )}
        <label>Email<input name="email" type="email" required autoComplete="email" /></label>
        <label>
          Password
          <input name="password" type="password" required minLength={8}
            autoComplete={isSignup ? "new-password" : "current-password"} />
        </label>
        {error && <p role="alert" className="error">{error}</p>}
        <button disabled={loading}>{loading ? "Please wait…" : "Continue"}</button>
      </form>
      <button className="link" onClick={() => { setIsSignup(!isSignup); setError(""); }}>
        {isSignup ? "Have an account? Log in" : "New here? Sign up"}
      </button>
    </main>
  );
}