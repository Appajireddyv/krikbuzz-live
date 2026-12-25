import time
from concurrent.futures import ThreadPoolExecutor

from django.core.management.base import BaseCommand
from django.db import connection

from core.commentary import write_commentary
from core.simulator import next_ball


def comment(ball_id):
    try:
        write_commentary(ball_id)
    finally:
        connection.close()  # each thread has its own database connection


class Command(BaseCommand):
    help = "Run the always-live demo match"

    def handle(self, *args, **options):
        pool = ThreadPoolExecutor(max_workers=2)
        while True:
            try:
                b = next_ball("demo")
                pool.submit(comment, b.id)  # does not wait for the AI
                self.stdout.write(f"seq {b.seq} | {b.over}.{b.ball} | {b.commentary}")
            except Exception as error:
                self.stderr.write(f"Simulator error: {error}")
            time.sleep(2.5)