import os
import requests


url = "https://api.musicfetch.io/url"
headers = {'x-musicfetch-token': os.getenv('MUSICFETCH_TOKEN', '')}
payload = {
    "url": "https://shazam.com/track/822134930",
    "services": "spotify,youtube,appleMusic,soundcloud,shazam"
}

response = requests.get(url, headers=headers, params=payload)


if response.status_code == 200:
    resp_data = response.json()
    print("Access Token:", resp_data["result"])
else:
    print("Ошибка:", response.text)