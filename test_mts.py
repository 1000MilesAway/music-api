import requests


url = "https://music.mts.ru/_next/data/8uwXMi8RSyv4QVDIG7RAz/search.json?text=tame+impala"
# url = "https://music.mts.ru/search.json?text=tame+impala"



resp = requests.get(url)

data = resp.json()

tracks = data['pageProps']['searchResult']['tracks']

for track in tracks:
    print(f"https://music.mts.ru/track/{track['id']}")
print(resp)