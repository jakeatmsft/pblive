"""ASGI routing for Channels (websocket URL patterns)."""

from django.urls import re_path

from quiz import consumers


websocket_urlpatterns = [
    re_path(r"^ws/session/(?P<slug>[\w-]+)/$", consumers.SessionConsumer.as_asgi()),
]
