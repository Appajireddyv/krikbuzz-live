import asyncio
import json
import logging
from urllib.parse import parse_qs

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.utils import timezone

from .chat import chat_json
from .cricket import ball_json
from .models import Ball, ChatMessage, Match


@database_sync_to_async
def match_exists(match_id):
    return Match.objects.filter(id=match_id).exists()


@database_sync_to_async
def latest_seq(match_id):
    last = Ball.objects.filter(match_id=match_id).order_by("-seq").first()
    return last.seq if last else 0


@database_sync_to_async
def latest_chat_id(match_id):
    last = ChatMessage.objects.filter(match_id=match_id).order_by("-id").first()
    return last.id if last else 0


@database_sync_to_async
def balls_after(match_id, seq):
    return [ball_json(b) for b in Ball.objects.filter(match_id=match_id, seq__gt=seq)]


@database_sync_to_async
def chats_after(match_id, last_id):
    messages = ChatMessage.objects.filter(match_id=match_id, id__gt=last_id)
    return [chat_json(m) for m in messages.select_related("user").order_by("id")]


@database_sync_to_async
def commentary_after(match_id, moment):
    balls = Ball.objects.filter(match_id=match_id, ai_at__gt=moment).order_by("ai_at")
    return [(b.ai_at, {"type": "commentary", "seq": b.seq, "text": b.commentary}) for b in balls]


class Hub:
    """One database poller per match, shared by all fans on this server."""

    def __init__(self):
        self.fans = {}
        self.pollers = {}

    def join(self, match_id, seq, chat_id):
        queue = asyncio.Queue()
        self.fans.setdefault(match_id, set()).add(queue)
        if match_id not in self.pollers:
            self.pollers[match_id] = asyncio.create_task(self.poll(match_id, seq, chat_id))
        return queue

    def leave(self, match_id, queue):
        self.fans.get(match_id, set()).discard(queue)
        if not self.fans.get(match_id) and match_id in self.pollers:
            self.pollers.pop(match_id).cancel()

    def publish(self, match_id, item):
        for queue in self.fans.get(match_id, set()):
            queue.put_nowait(item)

    async def poll(self, match_id, seq, chat_id):
        ai_time = timezone.now()
        while True:
            try:
                for ball in await balls_after(match_id, seq):
                    self.publish(match_id, ball)
                    seq = ball["seq"]
                for message in await chats_after(match_id, chat_id):
                    self.publish(match_id, message)
                    chat_id = message["id"]
                for moment, line in await commentary_after(match_id, ai_time):
                    self.publish(match_id, line)
                    ai_time = moment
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
        self.queue = hub.join(self.match_id, latest, await latest_chat_id(self.match_id))
        since = min(int(since), latest) if since.isdecimal() else latest
        self.task = asyncio.create_task(self.stream(since))

    async def disconnect(self, code):
        if self.task:
            self.task.cancel()
            hub.leave(self.match_id, self.queue)

    async def send_json(self, item):
        await self.send(text_data=json.dumps(item))

    async def send_after(self, last):
        for ball in await balls_after(self.match_id, last):
            await self.send_json(ball)
            last = ball["seq"]
        return last

    async def stream(self, since):
        last = await self.send_after(since)  # missed balls first
        while True:
            item = await self.queue.get()
            if item["type"] != "ball":
                await self.send_json(item)  # chat and commentary
            elif item["seq"] > last + 1:
                last = await self.send_after(last)  # fill a gap
            elif item["seq"] > last:
                await self.send_json(item)
                last = item["seq"]