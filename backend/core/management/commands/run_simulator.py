import time
from django.core.management.base import BaseCommand
from core.simulator import next_ball


class Command(BaseCommand):
    help = "Run the always-live demo match"

    def handle(self, *args, **options):
        while True:
            try:
                b = next_ball("demo")
                self.stdout.write(f"seq {b.seq} | innings {b.innings} | {b.over}.{b.ball} | "
                                  f"{b.batter} | runs {b.runs + b.extras} {'WICKET' if b.is_wicket else ''}")
            except Exception as error:
                self.stderr.write(f"Simulator error: {error}")
            time.sleep(2.5)