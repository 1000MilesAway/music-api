import requests

from fastapi import HTTPException

aliases = {
    "apple": "appleMusic"
}

aliases_r = {
    "appleMusic": "apple",
    "amazonMusic": "amazon",
    "youtubeMusic": "youtube"
}

not_supported = ["mts", "sber", "yandex"]

class MFHandler():
    def __init__(self, access_token, proxies=None):
        self.access_token = access_token
        self.proxies = proxies

    def parse_srvc(self, data):
        parsed = []
        for srvc in data:
            parsed.append(aliases.get(srvc, srvc))
        return parsed

    def get_on_services(self, user_url, filter_srvc):
        url = "https://api.musicfetch.io/url"
        headers = { 'x-musicfetch-token': self.access_token}
        
        for ns in not_supported: filter_srvc.pop(ns, None)
        # services = [k for k, v in filter_srvc.items()] 
        services = [aliases.get(srvc, srvc) for srvc, _ in filter_srvc.items()]
        payload = {
            "url": user_url,
            "services": ",".join(services)
        }

        try:
            response = requests.get(url, headers=headers, params=payload)
            if response.status_code == 404:
                return []
            response.raise_for_status()
            data = response.json()
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Error searching spotify track: {e}")

        try:
            return self._parse_search_result(data, filter_srvc)


        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Error parsing spotify search result: {e}")

    def _parse_search_result(self, data, filter_srvc):
        tracks = data.get("result")
        if tracks is None:
            return []
        
        media_data = {
            "title": tracks["name"],
            "artists": [x['name'] for x in tracks["artists"]] if  tracks.get("artists") is not None else [],
            "album": tracks["albums"][0]["name"] if tracks.get("albums") is not None else "",
            "release_date": tracks.get("releaseDate"),
            "duration_ms": tracks.get("duration", 0),
            "image": tracks["image"]["url"]
        }
        services_data = {}

        for srvc, track in tracks["services"].items():
            if srvc in ["amazon", "youtube", "youtubeShorts"]:
                continue
            services_data[aliases_r.get(srvc, srvc)] = {
                "url": track["link"],
                "image": None
            } 

        services_data = {k: services_data[k] for k in filter_srvc if k in services_data}
        for k in filter_srvc:
            if services_data.get(k, None) is None:
                services_data[k] = None


        return {
            "services_data": services_data,
            "media_data": media_data
        }
    