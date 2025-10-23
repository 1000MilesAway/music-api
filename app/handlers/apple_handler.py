import requests
from urllib.parse import quote, urlparse
import re
from fastapi import HTTPException
import logging

from handlers.abs import MusicHandler

logger = logging.getLogger(__name__)

class AppleHandler(MusicHandler):
    def __init__(self, token, proxies=None):
        self.proxies = proxies
        self.access_token = token

    def get_media_info(self, url: str):
        try:
            media_type = urlparse(url).path.split('/')[-2]
            if media_type == "track":
                return media_type, self.get_track_info(url)
            elif media_type == "album":
                return media_type, self.get_album_info(url)
            else:
                raise Exception("Unknown media type")
        except Exception as e:
            raise HTTPException(status_code=501, detail=f"Error getting deezer track: {e}")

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
        
    def get_album_info(self, track_url: str):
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
                track_id = urlparse(track_url).path.split('/')[-1]
                # track_id = "/".join(track_id)
            elif format == "song":
                track_id = urlparse(track_url).path.split('/')[-1]
            else:
                raise HTTPException(status_code=404, detail=f"Error parsing url: {e}")

        except Exception as e:
            raise HTTPException(status_code=404, detail=f"Error parsing url: {e}")
        

        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            resp = requests.get(f"https://api.music.apple.com/v1/catalog/US/albums/{track_id}", headers=headers, proxies=self.proxies)
            resp.raise_for_status()
            track_data = resp.json()
            
            return self._parse_album_info(track_data)
            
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
    def _parse_album_info(self, data):
        data = data["data"][0]
        artists = data["attributes"]["artistName"]
        if "&" in artists:
            artists = artists.split(" & ")
        else:
            artists = [artists]
        return {
                'artists': artists,
                'album': data["attributes"]['name'],
                'type': data['type'],
                'release_date':data["attributes"]['releaseDate'],
                "image":  self._get_image_url(data["attributes"])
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
            query_parts.append(f"{title}")
        if artists:
            query_parts.append(f"{artists[0]}")
            # query_parts.append(f"artist:{quote(', '.join(artists))}")
        if album:
            query_parts.append(f"{album}")
        term = " ".join(query_parts)
        params = {
            "term": term,
            "limit": 5,
            "types": "songs",
        }
        
        
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            response = requests.get(f"https://api.music.apple.com/v1/catalog/US/search", headers=headers, params=params, proxies=self.proxies)
            data = response.json() 
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Error searching Apple track: {e}")
    
        try:
            return self._parse_search_tracks(data, artists, title, album)
        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Error parsing Apple search result: {e}")

    def search_album(self, artists: str, album: str, album_type: str):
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

        if artists:
            query_parts.append(f"{artists[0]}")
            # query_parts.append(f"artist:{quote(', '.join(artists))}")
        if album:
            query_parts.append(f"{album}")
        term = " ".join(query_parts)
        params = {
            "term": term,
            "limit": 5,
            "types": "albums",
        }
        
        
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            response = requests.get(f"https://api.music.apple.com/v1/catalog/US/search", headers=headers, params=params, proxies=self.proxies)
            data = response.json() 
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Error searching Apple track: {e}")
    
        try:
            return self._parse_search_albums(data, artists, album, album_type)
        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Error parsing Apple search result: {e}")

    def _parse_search_tracks(self, data, artists, title, album, ):
        tracks = data["results"].get("songs", {}).get("data", [])
        if not tracks:
            return None

        def match_score(t):
            t=t["attributes"]
            score = 0

            # Check if artist name matches (case insensitive)
            if artists:
                for artist in artists:
                    if re.sub(r'[\.]', '', artist.lower()) in re.sub(r'[\.]', '', t["artistName"].lower()): 
                        score += 1


            # Check if track name is similar
            if re.sub(r'[\.]', '', title.lower()) in re.sub(r'[\.]', '', t['name'].lower()):
            # if track.lower() in t['name'].lower():
                score += 1

        
            # If album was provided, check for album match
            # if album and any(album.lower() in t['album']['name'].lower() for a in t['artists']):
            #     score += 1

            # score += t['popularity'] * 0.01
            return score

        best_match = max(tracks, key=match_score)
        
        return {
            "url": best_match['attributes']['url'], 
            "image": self._get_image_url(best_match['attributes'])
            }
    
    def _parse_search_albums(self, data, artists, album, album_type):
        albums = data["results"].get("albums", {}).get("data", [])
        if not albums:
            return None

        def match_score(t):
            t=t["attributes"]
            score = 0

            if artists:
                for artist in artists:
                    if re.sub(r'[\.]', '', artist.lower()) in re.sub(r'[\.]', '', t["artistName"].lower()): 
                        score += 1
        
            if album in t["name"]:
                score += 1
                if t["trackCount"] == 1 and album_type == "single":
                    score += 1

            return score

        best_match = max(albums, key=match_score)
        
        return {
            "url": best_match['attributes']['url'], 
            "image": self._get_image_url(best_match['attributes'])
            }
    
    def _get_image_url(self, data):
        img_data = data['artwork']
        url = img_data["url"].format(w = 512, h = 512)
        return url