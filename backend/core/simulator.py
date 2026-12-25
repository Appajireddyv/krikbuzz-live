import random
from django.db import transaction
from .commentary import template_line
from .cricket import is_legal
from .models import Ball, Match

SQUADS = [
    ["Arun", "Bharat", "Chetan", "Dev", "Eshan", "Farhan", "Girish", "Harsh", "Irfan", "Jatin", "Kiran"],
    ["Lokesh", "Manoj", "Nikhil", "Om", "Pranav", "Qasim", "Rahul", "Sanjay", "Tarun", "Uday", "Vivek"],
]

# (runs off bat, extras, extra type, wicket) and how often each happens
OUTCOMES = [(0, 0, "", False), (1, 0, "", False), (2, 0, "", False), (3, 0, "", False),
            (4, 0, "", False), (6, 0, "", False), (0, 0, "", True),
            (0, 1, "wide", False), (0, 1, "noball", False)]
WEIGHTS = [35, 35, 10, 1, 9, 4, 4, 3, 1]


def total(balls):
    return sum(b.runs + b.extras for b in balls)


def innings_is_over(match, innings, balls):
    if sum(is_legal(b) for b in balls) >= 120 or sum(b.is_wicket for b in balls) >= 10:
        return True
    if innings == 2 and balls:
        first = match.balls.filter(cycle=match.current_cycle, innings=1)
        return total(balls) > total(first)
    return False


def batter_on_strike(balls, squad):
    striker, partner, next_in, legal = squad[0], squad[1], 2, 0
    for b in balls:
        if b.is_wicket and next_in < len(squad):
            striker, next_in = squad[next_in], next_in + 1
        elif b.runs % 2:
            striker, partner = partner, striker
        if is_legal(b):
            legal += 1
            if legal % 6 == 0:
                striker, partner = partner, striker
    return striker


@transaction.atomic
def next_ball(match_id):
    match = Match.objects.select_for_update().get(id=match_id)
    last = match.balls.order_by("-seq").first()
    innings = last.innings if last else 1
    balls = list(match.balls.filter(cycle=match.current_cycle, innings=innings))

    if innings_is_over(match, innings, balls):
        if innings == 1:
            innings = 2
        else:
            innings = 1
            match.current_cycle += 1
            match.save()
        balls = []

    legal = sum(is_legal(b) for b in balls)
    over = legal // 6 + 1
    runs, extras, extra_type, is_wicket = random.choices(OUTCOMES, WEIGHTS)[0]

    ball = Ball(
        match=match,
        seq=last.seq + 1 if last else 1,
        cycle=match.current_cycle,
        innings=innings,
        over=over,
        ball=legal % 6 + 1,
        batter=batter_on_strike(balls, SQUADS[innings - 1]),
        bowler=SQUADS[2 - innings][6 + (over - 1) % 5],
        runs=runs,
        extras=extras,
        extra_type=extra_type,
        is_wicket=is_wicket,
    )
    ball.commentary = template_line(ball)
    ball.save()
    return ball