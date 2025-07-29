from ytmusicapi import YTMusic, OAuthCredentials
from urllib.parse import urlparse, parse_qs
import os
from handlers.abs import MusicHandler

IS_PROD = os.getenv("IS_PROD", False)

if not IS_PROD:
    oauth = 'oauth.json'
else:
    oauth = '/app/oauth.json'


class YouTubeHandler(MusicHandler):
    def __init__(self, client_id, client_secret, proxies=None):
        self.client_id = client_id
        self.client_secret = client_secret
        self.proxies = proxies
        self.client = self._get_client()
        print(self.client)

    def _get_client(self):
        return YTMusic(oauth, oauth_credentials=OAuthCredentials(client_id=self.client_id, client_secret=self.client_secret), proxies=self.proxies)

    def search_track(self, title: str, artists: str, album: str, release_date: str, duration_ms: str):
        """
        Делает поиск трека в YouTube Music по названию и артисту
        
        Параметры:
            title (str): Название трека
            artists (str): Автор трека
        
        Возвращает:
            str: URL трека или None, если не удалось найти
        """
        try:
            search_results = self.client.search(f"{artists[0]} {title}", filter="songs")
        
            return f"https://music.youtube.com/watch?v={search_results[0]['videoId']}"
        except Exception as e:
            print(f'Ошибка при получении информации о треке: {e}')
            return None

    def get_track_info(self, track_url: str):
        """
        Получает информацию о треке из YouTube Music по ссылке
        
        Параметры:
            url (str): Ссылка на трек в YouTube Music (например, 'https://music.youtube.com/watch?v=VIDEO_ID')
        
        Возвращает:
            dict: Словарь с информацией о треке или None, если не удалось получить данные
        """
        try:
            # Извлекаем videoId из URL
            parsed_url = urlparse(track_url)
            if 'youtube.com' not in parsed_url.netloc:
                return None
                
            video_id = parse_qs(parsed_url.query).get('v', [None])[0]
            if not video_id:
                return None
            
            # Получаем информацию о треке
            track_info = self.client.get_song(video_id)
            
            # Обрабатываем основные данные
            song_details = track_info.get('videoDetails', {})
            microformat = track_info.get('microformat', {})
            microformat_data = microformat.get('microformatDataRenderer', {})

            # album = None
            # description_runs = microformat_data.get('description', {}).get('runs', [])
            # for item in description_runs:
            #     if item.get('navigationEndpoint', {}).get('browseEndpoint', {}).get('browseId', '').startswith('MPREb_'):
            #         album = item.get('text')
            #         break
            
            # Формируем результат
            return self._parse_track_info(song_details, microformat)
            return {
                'title': song_details.get('title'),
                'artists': [song_details.get('author')],
                'duration_ms': int(song_details.get('lengthSeconds', 0))*1000,
                # 'thumbnail': song_details.get('thumbnail', {}).get('thumbnails', [{}])[-1].get('url'),
                # 'viewCount': song_details.get('viewCount'),
                'release_date': microformat.get('microformatDataRenderer', {}).get('uploadDate'),
                # 'link': f"https://music.youtube.com/watch?v={video_id}",
                # 'isExplicit': song_details.get('isExplicit'),
                'album': None
            }
        
        except Exception as e:
            print(f'Ошибка при получении информации о треке: {e}')
            return None


    def _parse_track_info(self, song_details, microformat):
        title = song_details.get('title')
        title = title.split("/")[-1]
        return {
            'title': title,
            'artists': [song_details.get('author')],
            'duration_ms': int(song_details.get('lengthSeconds', 0))*1000,
            # 'thumbnail': song_details.get('thumbnail', {}).get('thumbnails', [{}])[-1].get('url'),
            # 'viewCount': song_details.get('viewCount'),
            'release_date': microformat.get('microformatDataRenderer', {}).get('uploadDate'),
            # 'link': f"https://music.youtube.com/watch?v={video_id}",
            # 'isExplicit': song_details.get('isExplicit'),
            'album': None
        }