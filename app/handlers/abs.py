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
    