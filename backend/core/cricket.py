def ball_json(b):
    return {
        "type": "ball", "seq": b.seq, "cycle": b.cycle,
        "innings": b.innings, "over": b.over, "ball": b.ball,
        "batter": b.batter, "bowler": b.bowler,
        "runs": b.runs, "extras": b.extras, "extra_type": b.extra_type,
        "is_wicket": b.is_wicket, "commentary": b.commentary,
    }