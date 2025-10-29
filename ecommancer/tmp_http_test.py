import sys
try:
    import requests
except Exception:
    requests = None

url = 'http://127.0.0.1:8000/admin/login/'
print('Testing', url)
if requests:
    s = requests.Session()
    r = s.get(url)
    print('GET status', r.status_code)
    # try a POST with wrong creds
    r2 = s.post(url + '?next=/admin/', data={'username':'wrong','password':'wrong'})
    print('POST status', r2.status_code)
    print(r2.text[:2000])
else:
    # fallback to urllib
    import urllib.request, urllib.parse
    try:
        r = urllib.request.urlopen(url)
        print('GET status', r.getcode())
        # POST
        data = urllib.parse.urlencode({'username':'wrong','password':'wrong'}).encode()
        req = urllib.request.Request(url + '?next=/admin/', data=data)
        r2 = urllib.request.urlopen(req)
        print('POST status', r2.getcode())
        content = r2.read(2000).decode('utf-8', errors='ignore')
        print(content)
    except Exception as e:
        print('HTTP error:', e)
        sys.exit(1)
