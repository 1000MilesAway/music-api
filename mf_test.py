import requests


url = "https://api.musicfetch.io/url"
headers = { 'x-musicfetch-token': '***REMOVED***'}
url = f"{url}?url=https://music.apple.com/us/album/earth/1645108648&services=spotify,youtube,appleMusic,soundcloud"

response = requests.get(url, headers=headers)


if response.status_code == 200:
    resp_data = response.json()
    access_token = resp_data["access_token"]
    print("Access Token:", access_token)
else:
    print("Ошибка:", response.text)