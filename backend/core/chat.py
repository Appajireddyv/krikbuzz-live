from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from .models import ChatAttempt, User

LIMIT = 5
WINDOW = timedelta(seconds=10)


@transaction.atomic
def allow_message(user):
    # Lock the user so parallel requests cannot slip past the limit
    User.objects.select_for_update().get(id=user.id)
    recent = ChatAttempt.objects.filter(user=user, created_at__gt=timezone.now() - WINDOW)
    if recent.count() >= LIMIT:
        return False
    ChatAttempt.objects.create(user=user)
    return True


def chat_json(m):
    return {"type": "chat", "id": m.id, "name": m.user.name, "text": m.text}