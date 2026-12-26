# Krikbuzz Live

A live cricket match centre built with React and Django.

**Try it here:** https://krikbuzz-live-j02s.onrender.com
It runs on free hosting, so the first load can be slow.

## What you can do
- Watch a demo match that never stops, ball by ball
- Lose your connection and still catch every missed ball
- Predict the runs in the next over and climb the leaderboard
- Chat with other fans (up to 5 messages every 10 seconds, and abuse is blocked)
- Ask questions like "Who is the top scorer?"

## How it works
A simulator bowls the balls and saves them in PostgreSQL. The server watches for new ones and pushes them to everyone over a WebSocket. React shows them as they arrive.

```mermaid
flowchart LR
  S[Simulator] --> DB[(PostgreSQL)]
  DB --> WS[Django Channels] --> UI[React app]
  UI --> API[Django REST API] --> DB
  API --> AI[Groq]
  S --> AI
```

## Choices I made
**Missed balls.** Every ball has a number. When the app reconnects, it sends the last number it saw, and the server sends everything after it.

**No made-up stats.** The AI only works out what kind of question you asked. The numbers come straight from the database. If the data can't answer, it says so.

**Commentary never slows the match.** Each ball gets a simple line immediately. The AI version replaces it when it's ready.

**Predictions.** You get 10 points for the right range and 3 for the range next to it. An over locks as soon as it starts.

## Run it on your machine
Start in `backend`:

    python -m venv venv
    .\venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    copy .env.example .env    # add your keys
    python manage.py migrate
    python manage.py runserver

In a second terminal (with the venv active):

    python manage.py run_simulator

In a third, from `frontend`:

    npm install
    npm run dev

To make an admin account, use `python manage.py createsuperuser`.
To run the tests, use `python manage.py test core`.

## What isn't perfect yet
- The free server is small. One live test with 50 clients delivered every ball, with 116 ms between the first and last client. Later runs timed out, so I can't promise 50 clients yet.
- I check the database for new balls instead of using Redis pub/sub.
- If the AI is down or over its limit, chat uses a basic word filter and commentary stays simple.
- Innings summaries aren't built.

## If 100,000 fans showed up
The first problem would be every phone asking for the score and leaderboard after each ball. I'd send that data through the WebSocket, cache it, add more servers and connect them with Redis.

## A note on tools
I built this with help from AI tools, which the task allowed.