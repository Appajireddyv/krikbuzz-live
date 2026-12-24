from django.db import transaction

from .cricket import is_legal
from .models import Match, Prediction
from .simulator import innings_is_over


class PredictionLocked(Exception):
    pass


def next_over(match):
    """The only over that can be predicted now, as (cycle, innings, over)."""
    cycle = match.current_cycle
    last = match.balls.filter(cycle=cycle).last()
    if last is None:
        return cycle, 1, 1

    balls = list(match.balls.filter(cycle=cycle, innings=last.innings))
    finished = innings_is_over(match, last.innings, balls)
    last_over_of_innings = last.over >= 20 and sum(is_legal(b) for b in balls) > 114

    if finished or last_over_of_innings:
        return (cycle, 2, 1) if last.innings == 1 else (cycle + 1, 1, 1)
    return cycle, last.innings, last.over + 1


@transaction.atomic
def place_prediction(user, match_id, innings, over, bucket):
    # Lock the match so a new ball cannot arrive while we check
    match = Match.objects.select_for_update().get(id=match_id)
    cycle, open_innings, open_over = next_over(match)

    if (innings, over) != (open_innings, open_over):
        raise PredictionLocked(
            f"Only innings {open_innings}, over {open_over} is open for predictions."
        )

    return Prediction.objects.create(
        user=user, match=match, cycle=cycle,
        innings=innings, over=over, bucket=bucket,
    )

def points_for(bucket, runs):
    order = Prediction.Bucket.values  # ["0-5", "6-10", "11+"]
    actual = 0 if runs <= 5 else 1 if runs <= 10 else 2
    distance = abs(order.index(bucket) - actual)
    return {0: 10, 1: 3}.get(distance, 0)


def finished_overs(match):
    """Runs scored in every completed over, keyed by (cycle, innings, over)."""
    latest = match.balls.last()
    if latest is None:
        return {}

    overs = {}
    for b in match.balls.all().iterator():
        data = overs.setdefault((b.cycle, b.innings, b.over), {"runs": 0, "legal": 0, "seq": 0})
        data["runs"] += b.runs + b.extras
        data["legal"] += is_legal(b)
        data["seq"] = b.seq

    current = list(match.balls.filter(cycle=latest.cycle, innings=latest.innings))
    innings_done = innings_is_over(match, latest.innings, current)

    return {
        key: data["runs"]
        for key, data in overs.items()
        if data["seq"] < latest.seq or data["legal"] >= 6 or innings_done
    }


def leaderboard(match):
    results = finished_overs(match)
    table = {}
    for p in Prediction.objects.filter(match=match).select_related("user"):
        row = table.setdefault(p.user_id, {"user_id": p.user_id, "name": p.user.name, "points": 0})
        key = (p.cycle, p.innings, p.over)
        if key in results:
            row["points"] += points_for(p.bucket, results[key])
    return sorted(table.values(), key=lambda row: (-row["points"], row["name"]))