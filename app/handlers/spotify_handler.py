import requests
from urllib.parse import quote
import re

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
    

    def get_track_info(self, track_url: str):
        """
        Получает информацию о треке из Spotify по ссылке
        
        Параметры:
            url (str): Ссылка на трек в Spotify (например, 'https://open.spotify.com/track/4EC81w5nKG5tZlkHyKT2vO')
        
        Возвращает:
            dict: Словарь с информацией о треке или None, если не удалось получить данные
        """

        parts = track_url.split('spotify.com/track/')
        track_id = parts[1].split('?')[0].split('/')[0]

        headers = {
            'Authorization': f'Bearer {self.access_token}'
        }
        
        try:
            resp = requests.get(
                url=f"https://api.spotify.com/v1/tracks/{track_id}",
                headers=headers,
                proxies=self.proxies
            )

            # If unauthorized, refresh token and try again
            if resp.status_code == 401:
                self._get_access_token()
                headers['Authorization'] = f'Bearer {self.access_token}'
                resp = requests.get(
                    url=f"https://api.spotify.com/v1/tracks/{track_id}",
                    headers=headers,
                    proxies=self.proxies
                )
                
            resp.raise_for_status()
            track_data = resp.json()
            
            return self._parse_track_info(track_data)
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching track info: {e}")
            return None

    def search_track(self, title: str, artists: str, album: str, release_date: str, duration_ms: str):
        """
        Делает поиск трека в Spotify названию и артисту
        
        Параметры:
            title (str): Название трека
            artists (str): Автор трека
        
        Возвращает:
            str: URL трека или None, если не удалось найти
        """
        headers = {
            'Authorization': f'Bearer {self.access_token}'
        }
        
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
            resp = requests.get(url=f"https://api.spotify.com/v1/search?q={query}&type=track&limit=5", headers=headers, proxies=self.proxies)
            resp.raise_for_status()
            data = resp.json()

            return self._parse_search_results(data, artists, title, album)
              
        except requests.exceptions.RequestException as e:
            print(f"Error searching tracks: {e}")
            return None
        
    def _parse_search_results(self, data, artists, title, album, ):
        # Реализация парсинга результатов поиска
        tracks = data.get('tracks', {}).get('items', [])
        if not tracks:
            return None
                
        # Find the best match by comparing artist and track name
        def match_score(t):
            score = 0
            # Check if artist name matches (case insensitive)
            score += self._match_artists(t['artists'], artists)
            # Check if track name is similar
            if re.sub(r'[\.]', '', title.lower()) in re.sub(r'[\.]', '', t['name'].lower()):
            # if track.lower() in t['name'].lower():
                score += 1
            # If album was provided, check for album match
            if album and any(album.lower() in t['album']['name'].lower() for a in t['artists']):
                score += 1

            score += t['popularity'] * 0.01
            return score
                
        # Sort tracks by match score (highest first)
        best_match = max(tracks, key=match_score)
            
        return best_match['external_urls']['spotify']
    
    def _parse_track_info(self, track_data):
        return {
                'title': track_data['name'],
                'artists': [artist['name'] for artist in track_data['artists']],
                'album': track_data['album']['name'],
                'release_date': track_data['album']['release_date'],
                'duration_ms': track_data['duration_ms'],
                # 'popularity': track_data['popularity'],
                # 'url': track_data['external_urls']['spotify'],
                # 'uri': track_data['uri']
            }


    def _match_artists(self, track_artists: list, search_artists: list):
        score = 0
        for t_artist in track_artists:
            for s_artist in search_artists:
                if re.sub(r'[\.]', '', t_artist["name"].lower()) == re.sub(r'[\.]', '', s_artist.lower()):
                    score += 1
        
        return score
