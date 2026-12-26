from unittest.mock import patch

from django.core.cache import cache
from rest_framework.test import APITestCase

from .ask import REFUSAL
from .models import Ball, User


class AskTests(APITestCase):
    def setUp(self):
        cache.clear()
        user = User.objects.create_user("q@test.com", "password123", name="Q")
        self.client.force_authenticate(user)
        for seq, (batter, runs) in enumerate([("Arun", 4), ("Bharat", 1), ("Arun", 6)], 1):
            Ball.objects.create(match_id="demo", seq=seq, innings=1, over=1, ball=seq,
                                batter=batter, bowler="Sanjay", runs=runs)

    def ask(self, question, intent):
        with patch("core.ask.ask_llm", return_value=intent):
            res = self.client.post("/api/matches/demo/ask", {"question": question}, format="json")
        return res.data["answer"]

    def test_top_scorer_comes_from_data(self):
        self.assertIn("Arun, with 10 runs", self.ask("Who is the top scorer?", "top_scorer"))

    def test_player_runs(self):
        self.assertIn("1 runs from 1 balls", self.ask("How many has Bharat got?", "player_runs"))

    def test_unsupported_is_refused(self):
        self.assertEqual(self.ask("Who will win?", "unsupported"), REFUSAL)

    def test_ai_cannot_supply_an_answer(self):
        self.assertEqual(self.ask("Who is top?", "Kohli scored 250"), REFUSAL)