def ball_json(b):
    return {
        "type": "ball", "seq": b.seq, "cycle": b.cycle,
        "innings": b.innings, "over": b.over, "ball": b.ball,
        "batter": b.batter, "bowler": b.bowler,
        "runs": b.runs, "extras": b.extras, "extra_type": b.extra_type,
        "is_wicket": b.is_wicket, "commentary": b.commentary,
    }


def is_legal(b):
    return b.extra_type not in ("wide", "noball")


def innings_score(balls, innings, team):
    mine = [b for b in balls if b.innings == innings]
    runs = sum(b.runs + b.extras for b in mine)
    legal = sum(1 for b in mine if is_legal(b))
    return {
        "innings": innings,
        "batting": team,
        "runs": runs,
        "wickets": sum(1 for b in mine if b.is_wicket),
        "overs": f"{legal // 6}.{legal % 6}",
        "run_rate": round(runs * 6 / legal, 2) if legal else 0,
    }


def scorecard(match):
    balls = list(match.balls.filter(cycle=match.current_cycle))
    current = balls[-1].innings if balls else 1
    teams = [match.team_a, match.team_b]
    return {
        "innings": current,
        "scores": [innings_score(balls, i, teams[i - 1]) for i in range(1, current + 1)],
    }