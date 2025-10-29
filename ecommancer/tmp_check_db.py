import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE','ecommancer.settings')
import django
django.setup()
from django.conf import settings
from django.db import connection
print('DATABASE NAME:', settings.DATABASES['default']['NAME'])
cur = connection.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='auth_user'")
print('auth_user table present:', bool(cur.fetchone()))
from django.contrib.auth.models import User
try:
    print('User count:', User.objects.count())
except Exception as e:
    print('Error counting users:', e)
