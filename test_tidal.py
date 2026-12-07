import requests
import base64
import os

# Ваши данные из TIDAL Developer Dashboard
CLIENT_ID = os.getenv("TIDAL_CLIENT_ID", "")
CLIENT_SECRET = os.getenv("TIDAL_CLIENT_SECRET", "")
TOKEN = os.getenv('TIDAL_TOKEN', '')

proxy = "http://127.0.0.1:2080"

os.environ['http_proxy'] = proxy
os.environ['HTTP_PROXY'] = proxy
os.environ['https_proxy'] = proxy
os.environ['HTTPS_PROXY'] = proxy

# # Кодируем client_id и client_secret в Base64
# credentials = f"{CLIENT_ID}:{CLIENT_SECRET}"
# base64_credentials = base64.b64encode(credentials.encode()).decode()

# # Запрос токена
# url = "https://auth.tidal.com/v1/oauth2/token"
# headers = {
#     "Authorization": f"Basic {base64_credentials}"
# }
# data = {
#     "grant_type": "client_credentials"
# }

# response = requests.post(url, headers=headers, data=data)

# if response.status_code == 200:
#     access_token = response.json().get("access_token")
#     print("Access Token:", access_token)
# else:
#     print("Ошибка:", response.json())

headers = {
    "Authorization": f"Bearer {TOKEN}",
    "accept": "application/vnd.api+json"
}
track_name = "Let it happen"
artist_name = "Tame Impala"
album_name = None

query = f"{track_name} {artist_name}"
if album_name:
    query += f" {album_name}"

params = {
            # "id": query,
            "countryCode": "US",  # Можно изменить на другой регион
            "explicitFilter": "include, exclude",
            "include": "albums",
            
        }

url = f"https://openapi.tidal.com/v2/searchResult/moon"
url = "https://openapi.tidal.com/v2/searchResults/moon?countryCode=US&explicitFilter=include%2C%20exclude&include=tracks"

response = requests.get(url, headers=headers)#, params=params)

if response.status_code == 200:
    access_token = response.json()
    print("Access Token:", access_token)
else:
    print("Ошибка:", response.text)