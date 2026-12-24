import { useState } from "react";
import AuthPage from "./AuthPage";

export default function App() {
  const [session, setSession] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem("session"));
    } catch {
      return null;
    }
  });

  function login(data) {
    localStorage.setItem("session", JSON.stringify(data));
    setSession(data);
  }

  function logout() {
    localStorage.removeItem("session");
    setSession(null);
  }

  if (!session) return <AuthPage onLogin={login} />;

  return (
    <main>
      <h1>Krikbuzz Live</h1>
      <p>Welcome, {session.user.name}</p>
      <button onClick={logout}>Log out</button>
    </main>
  );
}