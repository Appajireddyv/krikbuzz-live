from django.core.cache import cache
from rest_framework.test import APITestCase
from .models import Ball, Prediction, User


class LeaderboardTests(APITestCase):
    def setUp(self):
        cache.clear()
        for name, bucket in [("Asha", "11+"), ("Bala", "6-10"), ("Charu", "0-5")]:
            user = User.objects.create_user(f"{name}@test.com", "password123", name=name)
            Prediction.objects.create(user=user, match_id="demo", cycle=1,
                                      innings=1, over=1, bucket=bucket)

    def bowl(self, count):
        for seq in range(1, count + 1):
            Ball.objects.create(match_id="demo", seq=seq, innings=1, over=1, ball=seq,
                                batter="A", bowler="B", runs=2)

    def points(self):
        res = self.client.get("/api/matches/demo/leaderboard")
        return [(row["name"], row["points"]) for row in res.data["leaderboard"]]

    def test_scored_after_over(self):
        self.bowl(6)  # 12 runs
        self.assertEqual(self.points(), [("Asha", 10), ("Bala", 3), ("Charu", 0)])

    def test_not_scored_during_over(self):
        self.bowl(3)
        self.assertEqual(self.points(), [("Asha", 0), ("Bala", 0), ("Charu", 0)])