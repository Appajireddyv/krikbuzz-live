import { useEffect, useState } from "react";

export default function useLiveBalls(matchId) {
  const [balls, setBalls] = useState([]);
  const [status, setStatus] = useState("connecting");

  useEffect(() => {
    let socket;
    let timer;
    let lastSeq = 0;
    let stopped = false;

    function connect() {
      const protocol = location.protocol === "https:" ? "wss" : "ws";
      const since = lastSeq ? `&since=${lastSeq}` : "";
      socket = new WebSocket(`${protocol}://${location.host}/ws?matchId=${matchId}${since}`);

      socket.onopen = () => setStatus("live");
      socket.onmessage = (event) => {
        const ball = JSON.parse(event.data);
        if (ball.type !== "ball" || ball.seq <= lastSeq) return;
        lastSeq = ball.seq;
        setBalls((old) => [ball, ...old].slice(0, 30));
      };
      socket.onclose = () => {
        if (stopped) return;
        setStatus("reconnecting");
        timer = setTimeout(connect, 2000);
      };
    }

    const goOffline = () => socket.close();
    window.addEventListener("offline", goOffline);
    connect();

    return () => {
      stopped = true;
      clearTimeout(timer);
      window.removeEventListener("offline", goOffline);
      socket.close();
    };
  }, [matchId]);

  return { balls, status };
}