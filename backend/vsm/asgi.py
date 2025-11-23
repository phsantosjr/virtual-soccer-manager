"""
ASGI config for Virtual Soccer Manager project.
"""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vsm.settings')

application = get_asgi_application()

