import requests
from urllib.parse import quote, urlparse
import re
from fastapi import HTTPException

from handlers.abs import MusicHandler


class DeezerHandler(MusicHandler):
    def __init__(self, proxies=None):
        self.proxies = proxies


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
        Получает информацию о треке из Deezer по ссылке
        
        Параметры:
            url (str): Ссылка на трек в Deezer (например, 'https://www.deezer.com/track/572099592')
        
        Возвращает:
            dict: Словарь с информацией о треке или None, если не удалось получить данные
        """
        try:
            # Извлекаем ID трека из URL
            track_id = urlparse(track_url).path.split('/')[-1]
        except Exception as e:
            raise HTTPException(status_code=404, detail=f"Error parsing url: {e}")  
         
        try:
            # Делаем запрос к API Deezer
            response = requests.get(f'https://api.deezer.com/track/{track_id}', proxies=self.proxies)
            response.raise_for_status()
            data = response.json()
            
            # Формируем результат
            return {
                'title': data['title'],
                'artists': [data['artist']['name']],
                'album': data['album']['title'],
                'duration_ms': data['duration']*1000,
                'release_date': data['release_date'],
                "image": data['album']['cover_big']
            }
        except Exception as e:
            raise HTTPException(status_code=501, detail=f"Error getting deezer track: {e}")
        
    def get_album_info(self, album_url: str):
        """
        Получает информацию о треке из Deezer по ссылке
        
        Параметры:
            url (str): Ссылка на трек в Deezer (например, 'https://www.deezer.com/track/572099592')
        
        Возвращает:
            dict: Словарь с информацией о треке или None, если не удалось получить данные
        """
        try:
            # Извлекаем ID трека из URL
            track_id = urlparse(album_url).path.split('/')[-1]
        except Exception as e:
            raise HTTPException(status_code=404, detail=f"Error parsing url: {e}")  
         
        try:
            # Делаем запрос к API Deezer
            response = requests.get(f'https://api.deezer.com/album/{track_id}', proxies=self.proxies)
            response.raise_for_status()
            data = response.json()
            
            # Формируем результат
            return {
                'artists': [data['artist']['name']],
                'type': data['type'],
                'album': data['title'],
                'release_date': data['release_date'],
                "image": data['cover_big']
            }
        except Exception as e:
            raise HTTPException(status_code=501, detail=f"Error getting deezer track: {e}")


    def search_track(self, title: str, artists: str, album: str):
        """
        Делает поиск трека в Deezer названию и артисту
        
        Параметры:
            title (str): Название трека
            artists (str): Автор трека
        
        Возвращает:
            str: URL трека или None, если не удалось найти
        """
        try:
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
            
            query = " ".join(query_parts)
            query = quote(query)

            resp = requests.get(url=f"https://api.deezer.com/search?q={query}", proxies=self.proxies)
            resp.raise_for_status()
            data = resp.json()
            
            tracks = data.get('data', [])
            if not tracks:
                return None
                
            # Find the best match by comparing artist and track name
            def match_score(t):
                score = 0
                # Check if artist name matches (case insensitive)
                if artists:
                    if re.sub(r'[\.]', '', artists[0].lower()) in re.sub(r'[\.]', '', t['artist']['name'].lower()):
                        score += 1
                # Check if track name is similar
                if re.sub(r'[\.]', '', title.lower()) == re.sub(r'[\.]', '', t['title'].lower()):
                    score += 1
                # If album was provided, check for album match
                if album:
                    if album and album.lower() in t['album']['title'].lower():
                        score += 1
                return score
                
            # Sort tracks by match score (highest first)
            best_match = max(tracks, key=match_score)
            
            return {
                "url": best_match['link'],
                "image": best_match['album']['cover_big']
            }
        
        except requests.exceptions.RequestException as e:
            print(f"Error searching Deezer tracks: {e}")
            return None


    def search_album(self, artists: str, album: str, album_type: str):
        """
        Делает поиск трека в Deezer названию и артисту
        
        Параметры:
            title (str): Название трека
            artists (str): Автор трека
        
        Возвращает:
            str: URL трека или None, если не удалось найти
        """
        try:
            query_parts = []
            if artists:
                artist_filter = f"artist:\"{artists[0]}\""
                query_parts.append(artist_filter)
            if album:
                album_filter = f"album:\"{album}\""
                query_parts.append(album_filter)
            
            query = " ".join(query_parts)
            query = quote(query)

            resp = requests.get(url=f"https://api.deezer.com/search?q={query}", proxies=self.proxies)
            resp.raise_for_status()
            data = resp.json()
            
            tracks = data.get('data', [])
            if not tracks:
                return None
                
            # Find the best match by comparing artist and track name
            def match_score(t):
                score = 0
                # Check if artist name matches (case insensitive)
                if re.sub(r'[\.]', '', artists[0].lower()) in re.sub(r'[\.]', '', t['artist']['name'].lower()):
                    score += 1
                # If album was provided, check for album match
                if album and album.lower() in t['album']['title'].lower():
                    score += 1
                    if t["type"] == "track" and album_type == "single":
                        score += 1
                return score
                
            # Sort tracks by match score (highest first)
            best_match = max(tracks, key=match_score)
            
            return {
                "url": f"https://deezer.com/ru/album/{best_match['album']['id']}",
                "image": best_match['album']['cover_big']
            }
        
        except requests.exceptions.RequestException as e:
            print(f"Error searching Deezer tracks: {e}")
            return None
