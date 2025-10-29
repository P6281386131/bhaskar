import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE','ecommancer.settings')
import django
django.setup()
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
print('Users in DB:', User.objects.count())
client = Client()
resp = client.get('/admin/login/')
print('GET /admin/login/ status_code:', resp.status_code)
# Attempt to POST invalid credentials (we just want to see if POST triggers DB error)
resp2 = client.post('/admin/login/?next=/admin/', {'username':'wrong','password':'wrong'})
print('POST /admin/login/ status_code:', resp2.status_code)
print('POST response contains form errors:', 'Please enter a correct' in resp2.content.decode('utf-8', errors='ignore'))
