from yandex_music import Client
from .abs import MusicHandler
from urllib.parse import urlparse

class YandexHandler(MusicHandler):

    def __init__(self, proxies=None):
        self.client = Client().init()
        self.proxies = proxies

    def get_track_info(self, track_url: str):
        parsed_url = urlparse(track_url).path
        id = parsed_url.split("/")[-1]
        track_data = self.client.tracks(id)
        if not len(track_data):
            raise Exception
        return self._parse_track_info(track_data[0])

    def search_track(self, title: str, artists: str, album: str, release_date: str, duration_ms: str):
        query = f"{title} {','.join(artists)}"

        search_result = self.client.search(query, type_="track", playlist_in_best=False)

        if search_result.best:
            type_ = search_result.best.type
            best = search_result.best.result
            if type_ == 'track':
                artists = ''
                if best.artists:
                    artists = ' - ' + ', '.join(artist.name for artist in best.artists)


        if search_result.tracks:
            data = search_result.tracks.results
            if len(data) !=0:
                return f"https://music.yandex.ru/track/{data[0].real_id}"
            else:
                return 1

    def _parse_search_results(self, artist, track, album, data):
        pass
    
    def _parse_track_info(self, track_data):
        return {
                'title': track_data.title,
                'artists': track_data.artists_name(),
                'album': track_data.albums[0].title,
                'release_date': track_data.albums[0].release_date,
                'duration_ms': track_data.duration_ms,
            }
