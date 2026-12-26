# How Krikbuzz Live is put together

## The big picture
There are two programs on the server. One bowls the balls. The other talks to fans. They don't talk to each other directly, they just share the database.

```mermaid
flowchart LR
  S[Simulator] --> DB[(Database)]
  DB --> Server[Django server]
  Server <--> App[React app]
  Server --> AI[Groq AI]
  S --> AI
```

## The main parts
- **React app:** what fans see.
- **Django server:** handles login, predictions, chat and questions, and sends live updates.
- **Simulator:** plays the demo match, one ball at a time.
- **PostgreSQL:** keeps users, balls, predictions and chat.
- **Groq AI:** checks chat, writes commentary and works out what a question is asking.

## What happens when a ball is bowled
1. The simulator picks the result and saves it with the next number.
2. The server notices it within about half a second.
3. It sends it to every connected fan.
4. A nicer AI commentary line may follow a moment later.

## If your network drops
The app remembers the number of the last ball it got. When it reconnects, it asks for everything after that number. The server sends the missed balls first, then carries on live.

## Keeping the AI honest
When you ask a question, the AI only decides what you're asking about. The numbers come from the database. If the data can't answer, the app says so.

## Why I built it this way
- **No Redis:** the server just checks the database for new balls. Simpler to run, but it won't scale as well.
- **Simple commentary first:** fans never wait for the AI.
- **Backup chat filter:** if the AI is down, a small word list still blocks some abuse, though not all.

## What would break with 100,000 fans
The one small server would struggle first. Every phone also asks for the score and leaderboard after each ball. I'd send those along with the ball, cache them, add more servers and use Redis to connect them.