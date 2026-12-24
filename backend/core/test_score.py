from rest_framework.test import APITestCase
from .models import Ball


def add(seq, **fields):
    Ball.objects.create(match_id="demo", seq=seq, innings=1, over=1, ball=1,
                        batter="A", bowler="B", **fields)


class ScoreTests(APITestCase):
    def score(self):
        return self.client.get("/api/matches").data["matches"][0]["score"]["scores"][0]

    def test_extras_are_not_legal_balls(self):
        add(1, runs=4)
        add(2, extras=1, extra_type="wide")
        add(3, runs=2, extras=1, extra_type="noball")
        add(4, is_wicket=True)
        s = self.score()
        self.assertEqual((s["runs"], s["wickets"], s["overs"], s["run_rate"]), (8, 1, "0.2", 24.0))

    def test_six_legal_balls_make_an_over(self):
        for seq in range(1, 7):
            add(seq, runs=1)
        self.assertEqual(self.score()["overs"], "1.0")