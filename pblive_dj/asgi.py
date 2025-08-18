"""ASGI config for pblive_dj project."""

import os

from django.core.asgi import get_asgi_application

from channels.routing import ProtocolTypeRouter, URLRouter

from pblive_dj import routing as project_routing

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pblive_dj.settings')

django_asgi_app = get_asgi_application()

application = ProtocolTypeRouter(
    {
        "http": django_asgi_app,
        "websocket": URLRouter(project_routing.websocket_urlpatterns),
    },
)
