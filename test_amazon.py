import requests
import base64
import os

# Ваши данные из TIDAL Developer Dashboard
CLIENT_ID="***REMOVED***"
CLIENT_SECRET="***REMOVED***"
TOKEN='***REMOVED***'

proxy = "http://127.0.0.1:2080"

os.environ['http_proxy'] = proxy
os.environ['HTTP_PROXY'] = proxy
os.environ['https_proxy'] = proxy
os.environ['HTTPS_PROXY'] = proxy




url = "https://music-api.amazon.com/search/?keywords=hello"

response = requests.get(url,)

if response.status_code == 200:
    access_token = response.json()
    print("Access Token:", access_token)
else:
    print("Ошибка:", response.text)