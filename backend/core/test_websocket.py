from channels.db import database_sync_to_async
from channels.testing import WebsocketCommunicator
from django.test import TransactionTestCase

from config.asgi import application
from .models import Ball, Match


def add(seq):
    Ball.objects.create(match_id="demo", seq=seq, innings=1, over=1, ball=seq,
                        batter="A", bowler="B")


class WebSocketTests(TransactionTestCase):
    def setUp(self):
        Match.objects.get_or_create(id="demo", defaults={"team_a": "A", "team_b": "B"})
        for seq in (1, 2, 3):
            add(seq)

    async def test_replay_then_live(self):
        fan = WebsocketCommunicator(application, "/ws?matchId=demo&since=1")
        connected, _ = await fan.connect()
        self.assertTrue(connected)
        self.assertEqual((await fan.receive_json_from())["seq"], 2)
        self.assertEqual((await fan.receive_json_from())["seq"], 3)
        await database_sync_to_async(add)(4)
        self.assertEqual((await fan.receive_json_from(timeout=2))["seq"], 4)
        await fan.disconnect()