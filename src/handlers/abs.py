from abc import ABC, abstractmethod
from urllib.parse import urlparse, parse_qs
import requests

class MusicHandler(ABC):
    """Абстрактный базовый класс для музыкальных платформ"""
    
    @abstractmethod
    def search_track(self, track: str, artist: str, album: str = None) -> dict:
        """Поиск трека по названию и исполнителю"""
        pass
    
    @abstractmethod
    def get_track_info(self, url: str) -> dict:
        """Получение информации о треке по URL"""
        pass
    
    # @classmethod
    # def recognize_platform(cls, url: str):
    #     """Определение платформы по URL"""
    #     if 'spotify.com' in url:
    #         return SpotifyPlatform
    #     elif 'deezer.com' in url:
    #         return DeezerPlatform
    #     elif 'youtube.com' in url or 'youtu.be' in url:
    #         return YouTubeMusicPlatform
    #     return None
    
# class MusicPlatformFactory:
#     @staticmethod
#     def create(platform_name, **kwargs):
#         platforms = {
#             'spotify': SpotifyPlatform,
#             # 'deezer': DeezerPlatform,
#             # 'youtube': YouTubeMusicPlatform
#         }
#         return platforms.get(platform_name.lower())(**kwargs)