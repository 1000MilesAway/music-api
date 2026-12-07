import asyncio
from shazamio import Shazam

import time
import os
import requests
import re
from bs4 import BeautifulSoup

async def main():
    shazam = Shazam()
    out = await shazam.recognize_song(
        "audio_2025-09-09_21-56-34.ogg"
    )  # slow and deprecated, don't use this!
    #   out = await shazam.recognize('sold_world.ogg')  # rust version, use this!

    res_url = out["track"]["share"]["href"]

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        # 'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'
        'Accept': 'application/json'
    }
    resp = requests.get(res_url, headers=headers, allow_redirects=True)
    res_url = resp.url
    # with open("out.html", "w", encoding="utf-8") as f:
    #     f.write(resp.text)

    # soup = BeautifulSoup(resp.text, "html.parser")

    
        
    # scripts  = soup.findAll('script')
    # # for script in scripts:
        
        
    # target_script = str(scripts[-1])
    
    # sas = target_script.index("/song/")
    # res_url = target_script[sas:].split("\\")[0]
    # if match:
    #     full_url_path = match.group(1)  # Например, "/song/1533513584/apple-blossom"
    #     song_id = match.group(2)        # Например, "1533513584"
    #     full_url = f"https://www.shazam.com{full_url_path}"


    # res_url = "https://www.shazam.com/song/1533513584/apple-blossom"
    file_name = "output.html"
    with open(file_name, "w", encoding="utf-8") as f:
        f.write(resp.text)

    url = "https://api.musicfetch.io/url"
    headers = {
        "x-musicfetch-token": os.getenv("MUSICFETCH_TOKEN", "")
    }
    payload = {
        "url": res_url,
        "services": "spotify,youtube,appleMusic,soundcloud,shazam",
    }

    response = requests.get(url, headers=headers, params=payload)

    if response.status_code == 200:
        resp_data = response.json()
        print("Access Token:", resp_data["result"])
    else:
        print("Ошибка:", response.text)


loop = asyncio.get_event_loop()
loop.run_until_complete(main())
