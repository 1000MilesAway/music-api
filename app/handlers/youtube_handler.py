from ytmusicapi import YTMusic, OAuthCredentials
from urllib.parse import urlparse, parse_qs
import os
from handlers.abs import MusicHandler
from fastapi import HTTPException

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

    def _get_client(self):
        return YTMusic(oauth, oauth_credentials=OAuthCredentials(client_id=self.client_id, client_secret=self.client_secret), proxies=self.proxies)

    def get_media_info(self, url: str):
        try:
            parsed_url = urlparse(url)
            media_type = parsed_url.path
            domain = parsed_url.hostname
            # if "music" in domain:
            #     if media_type == "track":
            #         return media_type, self.get_track_info(url)
            #     elif media_type == "album":
            #         # return media_type, self.get_album_info(url)
            #         return media_type, self.get_track_info(url)
            #     else:
            #         raise Exception("Unknown media type")
            if True:
                if media_type == "/watch":
                    return media_type, self.get_track_info(url)
                elif media_type == "/playlist":
                    # return media_type, self.get_album_info(url)
                    return media_type, self.get_track_info(url)
                else:
                    raise Exception("Unknown media type")
        except Exception as e:
            raise HTTPException(status_code=501, detail=f"Error getting deezer track: {e}")
        
    # def get_media_info(self, url: str):
    #     try:
    #         media_type = urlparse(url).path.split('/')[2]
    #         if :
    #             return media_type, self.get_track_info(url)
    #         elif :
    #             return media_type, self.get_album_info(url)
    #         else:
    #             raise Exception("Unknown media type")
    #     except Exception as e:
    #         raise HTTPException(status_code=501, detail=f"Error getting deezer track: {e}")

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
            # if "youtu.be" in track_url:
            #     track_url = track_url.replace("youtu.be", "youtube.com")
            parsed_url = urlparse(track_url)
            # if 'youtube.com'  not in parsed_url.netloc:
            #     return None
                
            video_id = parse_qs(parsed_url.query).get('v', [None])[0]
            if not video_id:
                video_id = parse_qs(parsed_url.query).get('si', [None])[0]
                if not video_id:
                    raise HTTPException(404)
            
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

        
        except Exception as e:
            raise HTTPException(status_code=501, detail=f"Error getting youtube track: {e}")

    def search_track(self, title: str, artists: str, album: str):
        """
        Делает поиск трека в YouTube Music по названию и артисту
        
        Параметры:
            title (str): Название трека
            artists (str): Автор трека
        
        Возвращает:
            str: URL трека или None, если не удалось найти
        """
        try:
            if artists:
                search_results = self.client.search(f"{artists[0]} {title}", filter="songs")
            else:
                search_results = self.client.search(f"{title}", filter="songs")
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Error searching youtube track: {e}")
        
        try:
            return {
                "url": f"https://music.youtube.com/watch?v={search_results[0]['videoId']}", 
                "image": None
                }
        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Error parsing youtube search result: {e}")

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
            'album': None,
            "image": song_details.get('thumbnail', {}).get('thumbnails', [{}])[-1].get('url'),
        }