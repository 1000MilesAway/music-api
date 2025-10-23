import requests
from bs4 import BeautifulSoup
from fastapi import HTTPException
from urllib.parse import quote, urlparse
import json
import re
from handlers.abs import MusicHandler


class MTSHandler(MusicHandler):
    def __init__(self, proxies=None):
        # self.client_id = client_id
        # self.client_secret = client_secret
        self.proxies = proxies
        self._get_access_token()

    def _get_access_token(self):
        resp = requests.get(url = "https://music.mts.ru", proxies=self.proxies)
        soup = BeautifulSoup(resp.text, "html.parser")

        scripts  = soup.findAll('script')
        build_manifest_script = None
        for script in scripts:
            if script.get('src') and '_buildManifest.js' in script.get('src'):
                build_manifest_script = str(script).split("/")[3]
                break
        self.access_token = build_manifest_script

    def _parse_track_page(self, response):
        soup = BeautifulSoup(response.text, "html.parser")

        scripts  = soup.findAll('script')
        for script in scripts:
            if script.get('id') == "__NEXT_DATA__":
                data = json.loads(script.next)
                track = data.get('props', {}).get('pageProps', {}).get('trackInfo', {})
                return track

    def _parse_album_page(self, response):
        soup = BeautifulSoup(response.text, "html.parser")

        scripts  = soup.findAll('script')
        for script in scripts:
            if script.get('id') == "__NEXT_DATA__":
                data = json.loads(script.next)
                track = data.get('props', {}).get('pageProps', {}).get('albumInfo', {})
                return track
            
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
            resp = requests.get(url=track_url, proxies=self.proxies)
            if resp.status_code >= 400:
                resp = requests.get(url=track_url, proxies=self.proxies)

            resp.raise_for_status()
            track_data = self._parse_track_page(resp)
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
            track_id = urlparse(track_url).path.split('/')[-1]
        except Exception as e:
            raise HTTPException(status_code=404, detail=f"Error parsing url: {e}")
        

        try:
            resp = requests.get(url=track_url, proxies=self.proxies)
            if resp.status_code >= 400:
                resp = requests.get(url=track_url, proxies=self.proxies)

            resp.raise_for_status()
            track_data = self._parse_album_page(resp)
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
            query_parts.append(f"{quote(title)}")
        if artists:
            query_parts.append(f"{quote(artists[0].lower())}")
            # query_parts.append(f"artist:{quote(', '.join(artists))}")
        if album:
            query_parts.append(f"album:{quote(album)}")
        
        query = "%20".join(query_parts)

        url = f"https://music.mts.ru/_next/data/{self.access_token}/search.json?text={query}"
        
        try:
            resp = requests.get(url=url, proxies=self.proxies)
            if resp.status_code >= 400:
                self._get_access_token()
                resp = requests.get(url=url, proxies=self.proxies)
            resp.raise_for_status()
            data = resp.json()    
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Error searching mts track: {e}")
        
        try:
            return self._parse_search_track(data, artists, title, album)


        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Error parsing mts search result: {e}")
        

    def search_album(self, title: str, artists: str, album: str):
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
            query_parts.append(f"{quote(title)}")
        if artists:
            query_parts.append(f"{quote(artists[0].lower())}")
            # query_parts.append(f"artist:{quote(', '.join(artists))}")
        if album:
            query_parts.append(f"album:{quote(album)}")
        
        query = "%20".join(query_parts)

        url = f"https://music.mts.ru/_next/data/{self.access_token}/search.json?text={query}"
        
        try:
            resp = requests.get(url=url, proxies=self.proxies)
            if resp.status_code >= 400:
                self._get_access_token()
                resp = requests.get(url=url, proxies=self.proxies)
            resp.raise_for_status()
            data = resp.json()    
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Error searching mts track: {e}")
        
        try:
            return self._parse_search_track(data, artists, title, album)


        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Error parsing mts search result: {e}")
        


    def _parse_search_track(self, data, artists, title, album):
        tracks = data.get('pageProps', {}).get('searchResult', {}).get('tracks', {})
        if not tracks:
            return None
        
        def match_score(t):
            score = 0
            # Check if artist name matches (case insensitive)
            if artists:
                score += self._match_artists(t['artists'], artists)
            # Check if track name is similar
            if re.sub(r'[\.]', '', title.lower()) in re.sub(r'[\.]', '', t['title'].lower()):
            # if track.lower() in t['name'].lower():
                score += 1
            # If album was provided, check for album match
            if album:
                if re.sub(r'[\.]', '', title.lower()) in re.sub(r'[\.]', '', t['albumTitle'].lower()):
                    score += 1

            return score
                
        # Sort tracks by match score (highest first)
        best_match = max(tracks, key=match_score)
        
        print(best_match)
        return {
            "url": f"https://music.mts.ru/track/{best_match['id']}", 
            "image": best_match["coverLarge"]
            }

    def _match_artists(self, track_artists: list, search_artists: list):
        score = 0
        for t_artist in track_artists:
            for s_artist in search_artists:
                if re.sub(r'[\.]', '', t_artist["name"].lower()) == re.sub(r'[\.]', '', s_artist.lower()):
                    score += 1
        
        return score


    def _parse_track_info(self, track_data):
        return {
                'title': track_data['title'],
                'artists': [artist['name'] for artist in track_data['artists']],
                'album': track_data['album']['title'],
                'release_date': None,
                'duration_ms': track_data['duration'],
                "image": track_data['cover']['medium']
        }
    
    def _parse_album_info(self, track_data):
        return {
                'artists': [artist['name'] for artist in track_data['artists']],
                'album': track_data['title'],
                'release_date': None,
                "type": track_data["type"],
                "image": track_data['cover']
        }