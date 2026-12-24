from rest_framework.test import APITestCase
from .models import Ball


class BallTests(APITestCase):
    def test_demo_match_listed(self):
        res = self.client.get("/api/matches")
        self.assertEqual(res.data["matches"][0]["id"], "demo")

    def test_balls_since_in_order(self):
        for seq in (3, 1, 2):
            Ball.objects.create(match_id="demo", seq=seq, innings=1, over=1,
                                ball=seq, batter="A", bowler="B")
        res = self.client.get("/api/matches/demo/balls?since=1")
        self.assertEqual([b["seq"] for b in res.data["balls"]], [2, 3])

    def test_unknown_match(self):
        self.assertEqual(self.client.get("/api/matches/nope/balls").status_code, 404)