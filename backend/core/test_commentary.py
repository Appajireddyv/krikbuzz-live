import os
from unittest.mock import patch

from django.test import TestCase

from .commentary import write_commentary
from .simulator import next_ball


@patch.dict(os.environ, {"AI_COMMENTARY": "1"})
class CommentaryTests(TestCase):
    def comment(self, reply):
        ball = next_ball("demo")
        with patch("core.commentary.ask_llm", return_value=reply):
            write_commentary(ball.id)
        before = ball.commentary
        ball.refresh_from_db()
        return before, ball

    def test_every_ball_has_a_line(self):
        self.assertTrue(next_ball("demo").commentary)

    def test_ai_line_is_saved(self):
        _, ball = self.comment("What a delivery!")
        self.assertEqual(ball.commentary, "What a delivery!")
        self.assertIsNotNone(ball.ai_at)

    def test_invented_number_is_rejected(self):
        before, ball = self.comment("That takes the total to 250!")
        self.assertEqual(ball.commentary, before)

    def test_switch_turns_ai_off(self):
        os.environ["AI_COMMENTARY"] = "0"
        before, ball = self.comment("What a delivery!")
        self.assertEqual(ball.commentary, before)