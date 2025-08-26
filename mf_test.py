import requests


url = "https://api.musicfetch.io/url"
headers = { 'x-musicfetch-token': '***REMOVED***'}
payload = {
    "url": "https://music.apple.com/us/album/earth/1645108648",
    "services": "spotify,youtube,appleMusic,soundcloud"
}

response = requests.get(url, headers=headers, params=payload)


if response.status_code == 200:
    resp_data = response.json()
    print("Access Token:", resp_data["result"])
else:
    print("Ошибка:", response.text)