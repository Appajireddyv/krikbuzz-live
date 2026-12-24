import asyncio
import json
import logging
from urllib.parse import parse_qs

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer

from .cricket import ball_json
from .models import Ball, Match


@database_sync_to_async
def match_exists(match_id):
    return Match.objects.filter(id=match_id).exists()


@database_sync_to_async
def latest_seq(match_id):
    last = Ball.objects.filter(match_id=match_id).order_by("-seq").first()
    return last.seq if last else 0


@database_sync_to_async
def balls_after(match_id, seq):
    return [ball_json(b) for b in Ball.objects.filter(match_id=match_id, seq__gt=seq)]


class Hub:
    """One database poller per match, shared by all fans on this server."""

    def __init__(self):
        self.fans = {}
        self.pollers = {}

    def join(self, match_id, start):
        queue = asyncio.Queue()
        self.fans.setdefault(match_id, set()).add(queue)
        if match_id not in self.pollers:
            self.pollers[match_id] = asyncio.create_task(self.poll(match_id, start))
        return queue

    def leave(self, match_id, queue):
        self.fans.get(match_id, set()).discard(queue)
        if not self.fans.get(match_id) and match_id in self.pollers:
            self.pollers.pop(match_id).cancel()

    async def poll(self, match_id, last):
        while True:
            try:
                for ball in await balls_after(match_id, last):
                    for queue in self.fans.get(match_id, set()):
                        queue.put_nowait(ball)
                    last = ball["seq"]
            except Exception:
                logging.exception("Polling failed")
            await asyncio.sleep(0.2)


hub = Hub()


class MatchConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        query = parse_qs(self.scope["query_string"].decode())
        self.match_id = query.get("matchId", [""])[0]
        since = query.get("since", [""])[0]
        self.task = None
        if not await match_exists(self.match_id):
            await self.close()
            return
        await self.accept()
        latest = await latest_seq(self.match_id)
        # Join the live queue before replaying, so no ball slips between
        self.queue = hub.join(self.match_id, latest)
        since = min(int(since), latest) if since.isdecimal() else latest
        self.task = asyncio.create_task(self.stream(since))

    async def disconnect(self, code):
        if self.task:
            self.task.cancel()
            hub.leave(self.match_id, self.queue)

    async def send_after(self, last):
        for ball in await balls_after(self.match_id, last):
            await self.send(text_data=json.dumps(ball))
            last = ball["seq"]
        return last

    async def stream(self, since):
        last = await self.send_after(since)  # missed balls first
        while True:
            ball = await self.queue.get()
            if ball["seq"] <= last:
                continue  # already sent
            if ball["seq"] > last + 1:
                last = await self.send_after(last)  # fill a gap
            else:
                await self.send(text_data=json.dumps(ball))
                last = ball["seq"]