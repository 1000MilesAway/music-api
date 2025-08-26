import requests
from urllib.parse import quote, urlparse
import re
from fastapi import HTTPException

from handlers.abs import MusicHandler



class MFHandler():
    def __init__(self, access_token, proxies=None):
        self.access_token = access_token
        self.proxies = proxies

    def get_on_services_track(self, user_url, services):
        url = "https://api.musicfetch.io/url"
        headers = { 'x-musicfetch-token': self.access_token}
        payload = {
            "url": user_url,
            "services": ",".join(services)
        }

        response = requests.get(url, headers=headers, params=payload)


        if response.status_code == 200:
            resp_data = response.json()
            print("Access Token:", resp_data["result"])
        else:
            print("Ошибка:", response.text)
