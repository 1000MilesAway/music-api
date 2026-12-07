from yandex_music import Client
from yandex_music.utils.request import Request
from handlers.abs import MusicHandler
from urllib.parse import urlparse
from fastapi import HTTPException
import re
import os

import logging
logger = logging.getLogger(__name__)

TOKEN = os.getenv("YANDEX_MUSIC_TOKEN", "")

class YandexHandler(MusicHandler):

    def __init__(self, proxies=None):
        self.proxies = proxies
        self.client = Client(TOKEN, request=Request(proxy_url=self.proxies)).init()
    
    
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
        Получает информацию о треке из Yandex Music по ссылке
        
        Параметры:
            url (str): Ссылка на трек в Yandex Music (например, 'https://music.yandex.ru/album/5936301/track/21683909', 'https://music.yandex.ru/track/21683909')
        
        Возвращает:
            dict: Словарь с информацией о треке или None, если не удалось получить данные
        """
        try:
            logger.info(f"Get track info | URL: {track_url}")
            track_id = urlparse(track_url).path.split("/")[-1]
        except Exception as e:
            raise HTTPException(status_code=404, detail=f"Error parsing url: {e}")
        
        try:
            track_data = self.client.tracks(track_id)
            if not len(track_data):
                raise Exception
            return self._parse_track_info(track_data[0])
        except Exception as e:
            raise HTTPException(status_code=501, detail=f"Error getting Yandex track: {e}")

    def search_track(self, title: str, artists: str, album: str):
        """
        Делает поиск трека в Yandex Music по названию и артисту
        
        Параметры:
            title (str): Название трека
            artists (str): Автор трека
        
        Возвращает:
            str: URL трека или None, если не удалось найти
        """
        if artists:
            query = f"{title} {','.join(artists)}"
        else:
            query = f"{title}"

        try:
            search_result = self.client.search(query, type_="track", playlist_in_best=False)
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Error searching Yandex track: {e}")

        try:
            return self._parse_search_results(search_result)
        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Error parsing Yandex search result: {e}")

    def search_album(self, artists: str, album: str, album_type: str):
        """
        Делает поиск трека в Yandex Music по названию и артисту
        
        Параметры:
            title (str): Название трека
            artists (str): Автор трека
        
        Возвращает:
            str: URL трека или None, если не удалось найти
        """
        # query = f"{album} {' '.join(artists)}"
        if artists:
            query = f"{album} {artists[0]}"
        else:
            query = album
        try:
            search_result = self.client.search(query, type_="album", playlist_in_best=False)
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Error searching Yandex track: {e}")

        try:
            return self._parse_search_album(search_result, artists, album, album_type)
        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Error parsing Yandex search result: {e}")      

    def get_album_info(self, album_url: str):
        """
        Получает информацию о треке из Yandex Music по ссылке
        
        Параметры:
            url (str): Ссылка на трек в Yandex Music (например, 'https://music.yandex.ru/album/5936301/track/21683909', 'https://music.yandex.ru/track/21683909')
        
        Возвращает:
            dict: Словарь с информацией о треке или None, если не удалось получить данные
        """
        try:
            logger.info(f"Get track info | URL: {album_url}")
            album_id = urlparse(album_url).path.split("/")[-1]
        except Exception as e:
            raise HTTPException(status_code=404, detail=f"Error parsing url: {e}")
        
        try:
            album_data = self.client.albums(album_id)
            if not len(album_data):
                raise Exception
            return self._parse_album_info(album_data[0])
        except Exception as e:
            raise HTTPException(status_code=501, detail=f"Error getting Yandex track: {e}")


    def _parse_search_results(self, search_result):
        if search_result.tracks:
            data = search_result.tracks.results
            if len(data) !=0:
                return {
                    "url": f"https://music.yandex.ru/track/{data[0].real_id}",
                    "image": None
                }
            else:
                return None
            
    def _parse_search_album(self, data, artists, album, album_type):
        if data.albums:
            albums = data.albums.results

        if len(albums) == 0:
            return None
    
        # Find the best match by comparing artist and track name
        def match_score(t):
            score = 0


            # Check if artist name matches (case insensitive)
            if artists:
                score += self._match_artists(t.artists_name(), artists)

            # If album was provided, check for album match
            if album:
                if album.lower() in t.title.lower():
                    score += 1
                    if album_type == t.type:
                        score += 1

            return score
                
        # Sort tracks by match score (highest first)
        best_match = max(albums, key=match_score)
            
        return {
            "url": f"https://music.yandex.ru/album/{best_match.id}",
            "image": None
            }
    
    
    def _parse_track_info(self, track_data):
        album = None
        for al in track_data.albums:
            if al.version != 'саундтрек к фильму':
                album = al.title

        return {
                'title': track_data.title,
                'artists': track_data.artists_name(),
                'album': album,
                'release_date': track_data.albums[0].release_date,
                'duration_ms': track_data.duration_ms,
                "image": None
            }


    def _parse_album_info(self, track_data):

        return {
                'album': track_data.title,
                'type': track_data.type,
                'artists': track_data.artists_name(),
                'release_date': track_data.release_date,
                "image": None
            }

    def _match_artists(self, track_artists: list, search_artists: list):
        score = 0
        for t_artist in track_artists:
            for s_artist in search_artists:
                if re.sub(r'[\.]', '', t_artist.lower()) == re.sub(r'[\.]', '', s_artist.lower()):
                    score += 1
        
        return score
