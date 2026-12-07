import os
import requests
from urllib.parse import quote, urlparse
import re
import base64
from fastapi import HTTPException

from handlers.abs import MusicHandler

CLIENT_ID = os.getenv("TIDAL_CLIENT_ID", "")
CLIENT_SECRET = os.getenv("TIDAL_CLIENT_SECRET", "")
TOKEN = os.getenv("TIDAL_TOKEN", "")

class TidalHandler(MusicHandler):
    def __init__(self, proxies=None):
        self.proxies = proxies
        self.access_token = TOKEN
        # self._auth()


    def _auth(self):
        try:
            credentials = f"{CLIENT_ID}:{CLIENT_SECRET}"
            base64_credentials = base64.b64encode(credentials.encode()).decode()

            # Запрос токена
            url = "https://auth.tidal.com/v1/oauth2/token"
            headers = {"Authorization": f"Basic {base64_credentials}"}
            data = {"grant_type": "client_credentials"}

            response = requests.post(url, headers=headers, data=data, proxies=self.proxies)
            response.raise_for_status()
            self.access_token = response.json().get("access_token")
        except Exception as e:
            raise HTTPException(status_code=403, detail=f"Error auth for Tidal: {e}")
        


    def get_track_info(self, track_url: str):
        """
        Получает информацию о треке из Spotify по ссылке
        
        Параметры:
            url (str): Ссылка на трек в Spotify (например, 'https://open.spotify.com/track/4EC81w5nKG5tZlkHyKT2vO')
        
        Возвращает:
            dict: Словарь с информацией о треке или None, если не удалось получить данные
        """
        try:
            format = urlparse(track_url).path.split('/')[2]
            if format == "album":
                track_id = track_url.split("i=")[-1]
            elif format == "song":
                track_id = urlparse(track_url).path.split('/')[-1]
            else:
                raise HTTPException(status_code=404, detail=f"Error parsing url: {e}")

        except Exception as e:
            raise HTTPException(status_code=404, detail=f"Error parsing url: {e}")
        

        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            resp = requests.get(f"https://api.music.apple.com/v1/catalog/US/songs/{track_id}", headers=headers, proxies=self.proxies)
            resp.raise_for_status()
            track_data = resp.json()
            
            return self._parse_track_info(track_data)
            
        except Exception as e:
            raise HTTPException(status_code=501, detail=f"Error getting Apple track: {e}")
        

    def _parse_track_info(self, track_data):
        track_data = track_data["data"][0]["attributes"]
        return {
                'title': track_data['name'],
                'artists': [track_data["artistName"]],
                'album': track_data['albumName'],
                'release_date': track_data['releaseDate'],
                'duration_ms': track_data['durationInMillis'],
                "image": self._get_image_url(track_data)
                # 'popularity': track_data['popularity'],
                # 'url': track_data['external_urls']['spotify'],
                # 'uri': track_data['uri']
            }
    
    def search_track(self, title: str, artists: str, album: str):
        """
        Делает поиск трека в Spotify названию и артисту
        
        Параметры:
            title (str): Название трека
            artists (str): Автор трека
        
        Возвращает:
            str: URL трека или None, если не удалось найти
        """
        # Build the search query
        query_parts = []
        if title:
            title_filter = f"track:\"{title.lower()}\""
            query_parts.append(title_filter)
        if artists:
            artist_filter = f"artist:\"{artists[0]}\""
            query_parts.append(artist_filter)
        if album:
            album_filter = f"album:\"{album}\""
            query_parts.append(album_filter)
        
        query = f"{quote(title)}?countryCode=US&explicitFilter=include%2C%20exclude&include=tracks"
        # query = quote(query)
        # query = "moon?countryCode=US&explicitFilter=include%2C%20exclude&include=albums"

        
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            response = requests.get(f"https://openapi.tidal.com/v2/searchResults/{query}", headers=headers, proxies=self.proxies)
            response.raise_for_status()
            data = response.json() 
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Error searching Apple track: {e}")
    
        try:
            return self._parse_search_tracks(data, artists, title, album)
        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Error parsing Apple search result: {e}")

    def _parse_search_tracks(self, data, artists, title, album, ):
        tracks = data.get("included", [])
        if not tracks:
            return None

        def match_score(t):
            score = 0

            # t_artists = self._get_artist(t["relationships"]["artists"]["links"]["self"])
            # # Check if artist name matches (case insensitive)   
            # for artist in artists:
            #     for t_artist in t_artists:
            #         if re.sub(r'[\.]', '', artist.lower()) in re.sub(r'[\.]', '', t_artist.lower()): 
            #             score += 1


            # Check if track name is similar
            if re.sub(r'[\.]', '', title.lower()) in re.sub(r'[\.]', '', t['attributes']['title'].lower()):
            # if track.lower() in t['name'].lower():
                score += 1

        
            # If album was provided, check for album match
            # if album and any(album.lower() in t['album']['name'].lower() for a in t['artists']):
            #     score += 1

            score += t['attributes']['popularity']
            return score

        best_match = max(tracks, key=match_score)
        
        return {
            "url": best_match['attributes']['externalLinks'][0]['href'], 
            "image": None
            }
    
    def _get_artist(self, url, artist=""):
        

        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            # 
            response = requests.get(f"https://openapi.tidal.com/v2/{url}", headers=headers, proxies=self.proxies)

            response.raise_for_status()
            a_data = response.json()

            artists = []
            for a in a_data["data"]:
                query = f"{a['id']}?countryCode=US"
                response = requests.get(f"https://openapi.tidal.com/v2/artists/{query}", headers=headers, proxies=self.proxies)
                artists.append(response.json().get("data").get("attributes").get("name"))

            return artists
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Error searching Apple track: {e}")
