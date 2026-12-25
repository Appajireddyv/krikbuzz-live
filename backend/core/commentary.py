import logging
import os
import re

from django.utils import timezone

from .ai import ask_llm
from .models import Ball

PROMPT = (
    "You are a cricket commentator. Write ONE lively line, under 20 words, about this "
    "delivery. Use only the facts given. Do not mention scores, totals, records, "
    "shot types, fielders or any number that is not in the facts."
)


def facts(ball):
    result = "WICKET" if ball.is_wicket else f"{ball.runs + ball.extras} run(s)"
    extra = f" ({ball.extra_type})" if ball.extra_type else ""
    return f"Bowler: {ball.bowler}. Batter: {ball.batter}. Result: {result}{extra}."


def template_line(ball):
    """Instant line that needs no AI."""
    if ball.is_wicket:
        return f"{ball.bowler} strikes! {ball.batter} is out."
    if ball.extra_type:
        kind = "wide" if ball.extra_type == "wide" else "no-ball"
        return f"{ball.bowler} bowls a {kind} to {ball.batter}."
    if ball.runs == 0:
        return f"Dot ball. {ball.bowler} keeps {ball.batter} quiet."
    if ball.runs >= 4:
        return f"{ball.batter} hits {ball.bowler} for {ball.runs}!"
    return f"{ball.batter} takes {ball.runs} off {ball.bowler}."


def is_grounded(line, ball):
    """Reject a line that contains a number we did not provide."""
    numbers = set(re.findall(r"\d+", line))
    return bool(line) and len(line) <= 200 and numbers <= set(re.findall(r"\d+", facts(ball)))


def write_commentary(ball_id):
    if os.environ.get("AI_COMMENTARY") != "1":
        return
    try:
        ball = Ball.objects.get(id=ball_id)
        line = ask_llm(PROMPT, facts(ball))
        if is_grounded(line, ball):
            Ball.objects.filter(id=ball_id).update(commentary=line, ai_at=timezone.now())
    except Exception as error:
        logging.warning("AI commentary skipped: %s", error)