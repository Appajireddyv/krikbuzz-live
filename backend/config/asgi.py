import os
from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django_app = get_asgi_application()

from channels.routing import ProtocolTypeRouter, URLRouter
from django.urls import re_path
from core.consumers import MatchConsumer

application = ProtocolTypeRouter({
    "http": django_app,
    "websocket": URLRouter([re_path(r"^ws$", MatchConsumer.as_asgi())]),
})