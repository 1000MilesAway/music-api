from ytmusicapi import YTMusic, OAuthCredentials

client_id = "***REMOVED***"
client_secret = "***REMOVED***"

yt = YTMusic('oauth.json', oauth_credentials=OAuthCredentials(client_id=client_id, client_secret=client_secret))
# playlistId = yt.create_playlist('test', 'test description')


def find_best_track_match(track: str, artist: str, album: str = None):
    search_results = yt.search(f"{artist} {track}", filter="songs")
    
    return f"https://music.youtube.com/watch?v={search_results[0]['videoId']}"


from urllib.parse import urlparse, parse_qs

def get_ytmusic_track_info(url: str) -> dict:
    """
    Получает информацию о треке из YouTube Music по ссылке
    
    Параметры:
        url (str): Ссылка на трек в YouTube Music (например, 'https://music.youtube.com/watch?v=VIDEO_ID')
    
    Возвращает:
        dict: Словарь с информацией о треке или None, если не удалось получить данные
    """
    try:
        # Извлекаем videoId из URL
        parsed_url = urlparse(url)
        if 'youtube.com' not in parsed_url.netloc:
            return None
            
        video_id = parse_qs(parsed_url.query).get('v', [None])[0]
        if not video_id:
            return None
        
        # Получаем информацию о треке
        track_info = yt.get_song(video_id)
        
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
        return {
            'title': song_details.get('title'),
            'videoId': song_details.get('videoId'),
            'artist': song_details.get('author'),
            'channelId': song_details.get('channelId'),
            'duration': int(song_details.get('lengthSeconds', 0)),
            'thumbnail': song_details.get('thumbnail', {}).get('thumbnails', [{}])[-1].get('url'),
            'viewCount': song_details.get('viewCount'),
            'release_date': microformat.get('microformatDataRenderer', {}).get('uploadDate'),
            'link': f"https://music.youtube.com/watch?v={video_id}",
            'isExplicit': song_details.get('isExplicit'),
            # 'album': album
        }
    
    except Exception as e:
        print(f'Ошибка при получении информации о треке: {e}')
        return None

# # Пример использования
# if __name__ == '__main__':
#     track_url = 'https://www.youtube.com/watch?v=KOcReuSy67Y'  # Пример ссылки
#     track_info = get_ytmusic_track_info(track_url)
    
#     if track_info:
#         print(f"Название трека: {track_info['title']}")
#         print(f"Исполнитель: {track_info['artist']}")
#         print(f"Альбом: {track_info.get('album', 'Не указан')}")
#         print(f"Длительность: {track_info['duration']} секунд")
#         print(f"Дата выпуска: {track_info.get('release_date', 'Неизвестно')}")
#         print(f"Ссылка: {track_info['link']}")
#         print(f"Обложка: {track_info['thumbnail']}")
#     else:
#         print("Не удалось получить информацию о треке")