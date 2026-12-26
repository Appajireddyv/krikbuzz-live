import asyncio
import json
import sys
import time

import websockets

BASE = sys.argv[1] if len(sys.argv) > 1 else "ws://127.0.0.1:8000"
URL = f"{BASE}/ws?matchId=demo"
CLIENTS = 50
SECONDS = 30


async def next_ball(ws):
    while True:
        message = json.loads(await asyncio.wait_for(ws.recv(), 10))
        if message["type"] == "ball":
            return message["seq"]


async def fan():
    received = []
    async with websockets.connect(URL) as ws:
        end = time.monotonic() + SECONDS
        while time.monotonic() < end:
            seq = await next_ball(ws)
            received.append((seq, time.monotonic()))
    return received


async def fan_out():
    results = await asyncio.gather(*(fan() for _ in range(CLIENTS)))
    start = max(r[0][0] for r in results)
    end = min(r[-1][0] for r in results)
    expected = list(range(start, end + 1))

    bad = sum([s for s, _ in r if start <= s <= end] != expected for r in results)
    times = [dict(r) for r in results]
    spreads = [max(t[s] for t in times if s in t) - min(t[s] for t in times if s in t)
               for s in expected]

    print(f"{CLIENTS} clients, {len(expected)} balls compared")
    print(f"Clients with missing, duplicate or unordered balls: {bad}")
    print(f"Largest gap between first and last client: {max(spreads) * 1000:.0f} ms")


async def reconnect():
    async with websockets.connect(URL, open_timeout=30) as ws:
        last = await next_ball(ws)
    await asyncio.sleep(8)  # offline while balls continue
    async with websockets.connect(f"{URL}&since={last}", open_timeout=30) as ws:
        got = [await next_ball(ws) for _ in range(3)]
    ok = got == [last + 1, last + 2, last + 3]
    print(f"Reconnect replay: {'PASS' if ok else 'FAIL'} (since={last}, got {got})")


async def main():
    await reconnect()  # runs while the server is quiet
    await fan_out()


asyncio.run(main())