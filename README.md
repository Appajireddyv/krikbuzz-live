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
- If you're an admin, bowl an extra ball with one button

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
You need Python and Node.js. Start in `backend`:

    python -m venv venv
    .\venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    copy .env.example .env    # add your keys
    python manage.py migrate
    python manage.py runserver

In a second terminal (from `backend`, with the venv active):

    python manage.py run_simulator

In a third, from `frontend`:

    npm install
    npm run dev

Then open http://localhost:5173.

Set `AI_COMMENTARY=1` in `.env` to turn on AI commentary.
To make an admin account, use `python manage.py createsuperuser`.

## Testing
Run the unit tests with `python manage.py test core`.

To load test the WebSocket with 50 clients, use `python load_test.py`. Add a `wss://` address to test a live site.

## What isn't perfect yet
- The free server is small. The latest live test with 50 clients delivered every ball, with 89 ms between the first and last client, but some earlier runs timed out, so it may struggle under load.
- I check the database for new balls instead of using Redis pub/sub.
- If the AI is down or over its limit, chat uses a basic word filter and commentary stays simple.
- Innings summaries aren't built.

## If 100,000 fans showed up
The first problem would be every phone asking for the score and leaderboard after each ball. I'd send that data through the WebSocket, cache it, add more servers and connect them with Redis.

## A note on tools
I used AI tools, which the task allowed, to help plan the project, write much of the code and solve problems. I brought my Django and React knowledge to it, and set it up, ran it, tested it and deployed it step by step.