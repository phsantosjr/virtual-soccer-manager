"""
WSGI config for Virtual Soccer Manager project.
"""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vsm.settings')

application = get_wsgi_application()

