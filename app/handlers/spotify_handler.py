import requests
from urllib.parse import quote, urlparse
import re
from fastapi import HTTPException

from handlers.abs import MusicHandler



class SpotifyHandler(MusicHandler):
    def __init__(self, client_id, client_secret, proxies=None):
        self.client_id = client_id
        self.client_secret = client_secret
        self.proxies = proxies
        self._get_access_token()

    def _get_access_token(self):
        auth_response = requests.post(
            "https://accounts.spotify.com/api/token",
            data={
                'grant_type': 'client_credentials',
                'client_id': self.client_id,
                'client_secret': self.client_secret,
            },
            proxies=self.proxies
        )
        self.access_token = auth_response.json()['access_token']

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
            track_id = urlparse(track_url).path.split('/')[-1]
        except Exception as e:
            raise HTTPException(status_code=404, detail=f"Error parsing url: {e}")
        

        try:
            headers = {'Authorization': f'Bearer {self.access_token}'}
        
            resp = requests.get(
                url=f"https://api.spotify.com/v1/tracks/{track_id}",
                headers=headers,
                proxies=self.proxies
            )

            # If unauthorized, refresh token and try again
            if resp.status_code == 401:
                self._get_access_token()
                headers['Authorization'] = f'Bearer {self.access_token}'
                resp = requests.get(url=f"https://api.spotify.com/v1/tracks/{track_id}", headers=headers, proxies=self.proxies)

            resp.raise_for_status()
            track_data = resp.json()
            return self._parse_track_info(track_data)
            
        except Exception as e:
            raise HTTPException(status_code=501, detail=f"Error getting spotify track: {e}")
        
    def get_album_info(self, track_url: str):
        """
        Получает информацию о треке из Spotify по ссылке
        
        Параметры:
            url (str): Ссылка на трек в Spotify (например, 'https://open.spotify.com/track/4EC81w5nKG5tZlkHyKT2vO')
        
        Возвращает:
            dict: Словарь с информацией о треке или None, если не удалось получить данные
        """
        try:
            track_id = urlparse(track_url).path.split('/')[2]
        except Exception as e:
            raise HTTPException(status_code=404, detail=f"Error parsing url: {e}")
        

        try:
            headers = {'Authorization': f'Bearer {self.access_token}'}
        
            resp = requests.get(
                url=f"https://api.spotify.com/v1/albums/{track_id}",
                headers=headers,
                proxies=self.proxies
            )

            # If unauthorized, refresh token and try again
            if resp.status_code == 401:
                self._get_access_token()
                headers['Authorization'] = f'Bearer {self.access_token}'
                resp = requests.get(url=f"https://api.spotify.com/v1/tracks/{track_id}", headers=headers, proxies=self.proxies)

            resp.raise_for_status()
            track_data = resp.json()
            return self._parse_album_info(track_data)
            
        except Exception as e:
            raise HTTPException(status_code=501, detail=f"Error getting spotify track: {e}")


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
            query_parts.append(f"track:{quote(title)}")
        if artists:
            query_parts.append(f"artist:{quote(artists[0].lower())}")
            # query_parts.append(f"artist:{quote(', '.join(artists))}")
        if album:
            query_parts.append(f"album:{quote(album)}")
        
        query = "%20".join(query_parts)

        
        try:
            headers = {'Authorization': f'Bearer {self.access_token}'}
            resp = requests.get(url=f"https://api.spotify.com/v1/search?q={query}&type=track&limit=5", headers=headers, proxies=self.proxies)
            if resp.status_code == 401:
                self._get_access_token()
                headers['Authorization'] = f'Bearer {self.access_token}'
                resp = requests.get(url=f"https://api.spotify.com/v1/search?q={query}&type=track&limit=5", headers=headers, proxies=self.proxies)
            resp.raise_for_status()
            data = resp.json()    
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Error searching spotify track: {e}")
        
        try:
            return self._parse_search_track(data, artists, title, album)


        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Error parsing spotify search result: {e}")
        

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
            query_parts.append(f"artist:{quote(artists[0].lower())}")
            # query_parts.append(f"artist:{quote(', '.join(artists))}")
        if album:
            query_parts.append(f"album:{quote(album)}")
        
        query = "%20".join(query_parts)

        
        try:
            headers = {'Authorization': f'Bearer {self.access_token}'}
            resp = requests.get(url=f"https://api.spotify.com/v1/search?q={query}&type=album&limit=5", headers=headers, proxies=self.proxies)
            if resp.status_code == 401:
                self._get_access_token()
                headers['Authorization'] = f'Bearer {self.access_token}'
                resp = requests.get(url=f"https://api.spotify.com/v1/search?q={query}&type=track&limit=5", headers=headers, proxies=self.proxies)
            resp.raise_for_status()
            data = resp.json()    
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Error searching spotify track: {e}")
        
        try:
            return self._parse_search_album(data, artists, album, album_type)

        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Error parsing spotify search result: {e}")
        
        
    def _parse_search_track(self, data, artists, title, album, ):
        # Реализация парсинга результатов поиска
        tracks = data.get('tracks', {}).get('items', [])
        if not tracks:
            return None
                
        # Find the best match by comparing artist and track name
        def match_score(t):
            score = 0
            # Check if artist name matches (case insensitive)
            if artists:
                score += self._match_artists(t['artists'], artists)
            # Check if track name is similar
            if re.sub(r'[\.]', '', title.lower()) in re.sub(r'[\.]', '', t['name'].lower()):
            # if track.lower() in t['name'].lower():
                score += 1
            # If album was provided, check for album match
            if album:
                if album and any(album.lower() in t['album']['name'].lower() for a in t['artists']):
                    score += 1

            score += t['popularity'] * 0.01
            return score
                
        # Sort tracks by match score (highest first)
        best_match = max(tracks, key=match_score)
            
        return {
            "url": best_match['external_urls']['spotify'], 
            "image": best_match['album']['images'][0]["url"]
            }
    
    def _parse_search_album(self, data, artists, album, album_type):
        # Реализация парсинга результатов поиска
        albums = data.get('albums', {}).get('items', [])
        if not albums:
            return None
                
        # Find the best match by comparing artist and track name
        def match_score(t):
            score = 0


            # Check if artist name matches (case insensitive)
            if artists:
                score += self._match_artists(t['artists'], artists)

            # If album was provided, check for album match
            if album in t['name'].lower():
                score += 1
                if album_type == t["album_type"]:
                    score += 1

            return score
                
        # Sort tracks by match score (highest first)
        best_match = max(albums, key=match_score)
            
        return {
            "url": best_match['external_urls']['spotify'], 
            "image": best_match['images'][0]["url"]
            }
    
    def _parse_track_info(self, track_data):
        return {
                'title': track_data['name'],
                'artists': [artist['name'] for artist in track_data['artists']],
                'album': track_data['album']['name'],
                'release_date': track_data['album']['release_date'],
                'duration_ms': track_data['duration_ms'],
                "image": track_data['album']['images'][0]["url"]
            }

    def _parse_album_info(self, data):
        return {
                'artists': [artist['name'] for artist in data['artists']],
                'album': data['name'],
                'type': data['type'],
                'release_date': data['release_date'],
                "image": data['images'][0]["url"]
            }


    def _match_artists(self, track_artists: list, search_artists: list):
        score = 0
        for t_artist in track_artists:
            for s_artist in search_artists:
                if re.sub(r'[\.]', '', t_artist["name"].lower()) == re.sub(r'[\.]', '', s_artist.lower()):
                    score += 1
        
        return score
