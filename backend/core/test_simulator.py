import random
from collections import Counter
from django.test import TestCase
from .cricket import is_legal
from .models import Ball
from .simulator import next_ball


class SimulatorTests(TestCase):
    def test_seq_increases(self):
        self.assertEqual([next_ball("demo").seq for _ in range(3)], [1, 2, 3])

    def test_limits_and_looping(self):
        random.seed(1)
        for _ in range(600):
            next_ball("demo")
        balls = list(Ball.objects.all())
        overs = Counter((b.cycle, b.innings, b.over) for b in balls if is_legal(b))
        self.assertLessEqual(max(overs.values()), 6)
        self.assertLessEqual(max(b.over for b in balls), 20)
        self.assertGreaterEqual(balls[-1].cycle, 2)