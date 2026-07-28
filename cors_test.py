import requests
url = 'http://127.0.0.1:52235/process'
headers = {
    'Origin': 'http://localhost:3001',
    'Access-Control-Request-Method': 'POST',
    'Access-Control-Request-Headers': 'content-type',
}
resp = requests.options(url, headers=headers, timeout=10)
print('status:', resp.status_code)
for k,v in resp.headers.items():
    if k.lower().startswith('access-control'):
        print(k+':', v)
