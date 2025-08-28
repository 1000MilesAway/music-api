import requests

from fastapi import HTTPException

aliases = {
    "apple": "appleMusic"
}

aliases_r = {
    "appleMusic": "apple" 
}


class MFHandler():
    def __init__(self, access_token, proxies=None):
        self.access_token = access_token
        self.proxies = proxies

    def parse_srvc(self, data):
        parsed = []
        for srvc in data:
            parsed.append(aliases.get(srvc, srvc))
        return parsed

    def get_on_services_track(self, user_url, services):
        url = "https://api.musicfetch.io/url"
        headers = { 'x-musicfetch-token': self.access_token}

        services = [aliases.get(srvc, srvc) for srvc in services]
        payload = {
            "url": user_url,
            "services": ",".join(services)
        }

        try:
            response = requests.get(url, headers=headers, params=payload)
            response.raise_for_status()
            data = response.json()
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Error searching spotify track: {e}")

        try:
            return self._parse_search_track(data)


        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Error parsing spotify search result: {e}")

    def _parse_search_track(self, data):
        tracks = data.get("result")
        if tracks is None:
            return []
        
        track_data = {
            "title": tracks["name"],
            "artists": [x['name'] for x in tracks["artists"]] if  tracks.get("artists") is not None else [],
            "album": tracks["albums"][0]["name"] if tracks.get("albums") is not None else "",
            "release_date": tracks.get("releaseDate"),
            "duration_ms": tracks.get("duration", 0),
            "image": tracks["image"]["url"]
        }
        services_data = {}

        for srvc, track in tracks["services"].items():
            services_data[aliases_r.get(srvc, srvc)] = {
                "url": track["link"],
                "image": None
            } 



        return {
            "services_data": services_data,
            "track_data": track_data
        }
    

    def get_on_services_album(self, user_url, services):
        url = "https://api.musicfetch.io/url"
        headers = { 'x-musicfetch-token': self.access_token}

        services = [aliases.get(srvc, srvc) for srvc in services]
        payload = {
            "url": user_url,
            "services": ",".join(services)
        }

        try:
            response = requests.get(url, headers=headers, params=payload)
            response.raise_for_status()
            data = response.json()
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Error searching spotify track: {e}")

        try:
            return self._parse_search_album(data)


        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Error parsing spotify search result: {e}")
        

    def _parse_search_album(self, data):
        tracks = data.get("result")
        if tracks is None:
            return []
        
        track_data = {
            "title": tracks["name"],
            "artists": [x['name'] for x in tracks["artists"]] if  tracks.get("artists") is not None else [],
            "album": tracks["albums"][0]["name"] if tracks.get("albums") is not None else "",
            "release_date": tracks.get("releaseDate"),
            "duration_ms": tracks.get("duration", 0),
            "image": tracks["image"]["url"]
        }
        services_data = {}

        for srvc, track in tracks["services"].items():
            services_data[aliases_r.get(srvc, srvc)] = {
                "url": track["link"],
                "image": None
            } 



        return {
            "services_data": services_data,
            "track_data": track_data
        }