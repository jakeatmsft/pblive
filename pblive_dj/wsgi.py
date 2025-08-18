"""WSGI config for pblive_dj project."""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pblive_dj.settings')

application = get_wsgi_application()
