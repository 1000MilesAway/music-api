import requests
from urllib.parse import quote
import re

proxies = {
    "http": "http://127.0.0.1:2080",
    "https": "http://127.0.0.1:2080"
}


def search_tracks(track: str, artist: str, album: str = None):
    """
    Search for a track on Deezer and return the best match
    Returns a dictionary with track info or None if no match found
    """
    # Build the search query
    query_parts = []
    if track:
        query_parts.append(track)
    if artist:
        query_parts.append(artist)
    if album:
        query_parts.append(album)
    
    query = " ".join(query_parts)
    
    try:
        resp = requests.get(
            url=f"https://api.deezer.com/search?q={quote(query)}",
            proxies=proxies
        )
        resp.raise_for_status()
        data = resp.json()
        
        tracks = data.get('data', [])
        if not tracks:
            return None
            
        # Find the best match by comparing artist and track name
        def match_score(t):
            score = 0
            # Check if artist name matches (case insensitive)
            # if artist and any(artist.lower() in a['name'].lower() for a in t['artist']):
            #     score += 1
            if artist and artist.lower() in t['artist']['name'].lower():
                score += 1
            # Check if track name is similar
            if re.sub(r'[\.]', '', track.lower()) == re.sub(r'[\.]', '', t['title'].lower()):
                score += 1
            # If album was provided, check for album match
            if album and album.lower() in t['album']['title'].lower():
                score += 1
            return score
            
        # Sort tracks by match score (highest first)
        best_match = max(tracks, key=match_score)
        
        return {
            'url': best_match['link'],
            'id': best_match['id'],
            'title': best_match['title'],
            'artist': best_match['artist']['name'],
            'album': best_match['album']['title'],
            'duration': best_match['duration'],
            'preview': best_match['preview']
        }
        
    except requests.exceptions.RequestException as e:
        print(f"Error searching Deezer tracks: {e}")
        return None
    
def get_deezer_track_info(url: str) -> dict:
    """
    Получает информацию о треке из ссылки Deezer
    
    Параметры:
        url (str): Ссылка на трек в Deezer (например, 'https://www.deezer.com/track/123456')
    
    Возвращает:
        dict: Словарь с информацией о треке или None, если не удалось получить данные
    """
    try:
        # Извлекаем ID трека из URL
        if 'deezer.com/track/' in url:
            track_id = url.split('deezer.com/track/')[1].split('?')[0]
        else:
            return None
        
        # Делаем запрос к API Deezer
        response = requests.get(f'https://api.deezer.com/track/{track_id}', proxies=proxies)
        response.raise_for_status()
        data = response.json()
        
        # Формируем результат
        return {
            'title': data['title'],
            'artist': data['artist']['name'],
            'artist_id': data['artist']['id'],
            'album': data['album']['title'],
            'album_id': data['album']['id'],
            'duration': data['duration'],
            'release_date': data['release_date'],
            'link': data['link'],
            'preview': data['preview'],
            'explicit': data.get('explicit_lyrics', False),
            'track_number': data.get('track_position'),
            'disk_number': data.get('disk_number'),
            'bpm': data.get('bpm'),
            'gain': data.get('gain')
        }
    
    except Exception as e:
        print(f'Ошибка при получении информации о треке: {e}')
        return None

def get_track(track: str, artist: str, album: str = None):
    # Example usage:
    track_info = search_tracks(track, artist)
    if track_info:
        return track_info['url']
    else:
        print("No matching track found")