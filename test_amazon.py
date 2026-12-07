import requests
import base64
import os

# Ваши данные из TIDAL Developer Dashboard
CLIENT_ID = os.getenv("AMAZON_CLIENT_ID", "")
CLIENT_SECRET = os.getenv("AMAZON_CLIENT_SECRET", "")
# TOKEN = os.getenv('AMAZON_TOKEN', '')

proxy = "http://127.0.0.1:2080"

os.environ['http_proxy'] = proxy
os.environ['HTTP_PROXY'] = proxy
os.environ['https_proxy'] = proxy
os.environ['HTTPS_PROXY'] = proxy


headers = {
    "Content-Type": "application/json"
}
data = {
    "grant_type": "client_credentials",
    "client_id": CLIENT_ID,
    "client_secret": CLIENT_SECRET,
    "scope": "music:access"
}

url = "https://api.music.amazon.dev/auth/O2/token"


response = requests.post(url,headers=headers, json=data)

if response.status_code == 200:
    resp_data = response.json()
    access_token = resp_data["access_token"]
    print("Access Token:", access_token)
else:
    print("Ошибка:", response.text)

# TOKEN = "Atc|MQEBIHF1wQdkM0hC8VLWs5cVehNu-Kb2gTS6dxGOz5BKr85oXYn1sBcVQaBjhUtnFW67Hy5IdPzErxRnigU1z_8BOHadHAbzGFD8cibxR1mAyHJjOukk9Ych1Yk238pvZh89ad32FbxXFG1h2XluLXcENymTyTtCyLOwuuItzFbvu5PdiDAvaKVgz0TcyzeZhRlzuYPb4UMPtyNm61ZBPlaC2ohMGzIjB8_HhZ2RrXoYGigHmVsxWKQ0rjGqvXidaueRbzk"
TOKEN = access_token

url = "https://api.music.amazon.dev/v1/albums/?ids=B0064UPU4G%2CB091BHTFTZ%2CB0869N1S7F"

headers = {
    "x-api-key": CLIENT_ID,
    "Authorization": f"Bearer {TOKEN}"
}

response = requests.get(url, headers=headers)

if response.status_code == 200:
    resp_data = response.json()
    access_token = resp_data["access_token"]
    print("Access Token:", access_token)
else:
    print("Ошибка:", response.text)

