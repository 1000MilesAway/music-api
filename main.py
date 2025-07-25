from src.parsers import spotify, yandex, deezer, youtube
from urllib.parse import urlparse

def get_domain_from_url_basic(url):
    parsed_url = urlparse(url)
    return parsed_url.netloc


if __name__ == '__main__':


    # user_url = "https://music.yandex.ru/album/218704/track/2158643"
    # user_url = "https://open.spotify.com/track/2UghKEAtmtcZBZ0DQPofEN"
    # user_url = "https://www.deezer.com/track/10240180"
    user_url = "https://music.youtube.com/watch?v=sy1dYFGkPUE"

    domain = get_domain_from_url_basic(user_url)

    if "yandex" in domain:
        track_data = yandex.get_data_by_url(user_url)
        url_sp = spotify.search_tracks(track=track_data.title, artist=track_data.artists_name()[0])
        url_dz = deezer.get_track(track=track_data.title, artist=track_data.artists_name()[0])
        url_yt = youtube.find_best_track_match(track=track_data.title, artist=track_data.artists_name()[0])
        print(url_sp)
        print(url_dz)
        print(url_yt)
    elif "spotify" in domain:
        track_data = spotify.get_track_info_from_url(user_url)
        url_yx = yandex.search_tracks(track_data["name"], track_data['artists'][0])
        url_dz = deezer.get_track(track_data["name"], track_data['artists'][0])
        url_yt = youtube.find_best_track_match(track_data["name"], track_data['artists'][0])
        print(url_yx)
        print(url_dz)
        print(url_yt)
    elif "deezer" in domain:
        track_data = deezer.get_deezer_track_info(user_url)
        url_yx = yandex.search_tracks(track_data["title"], track_data['artist'])
        url_sp = spotify.search_tracks(track_data["title"], track_data['artist'])
        print(url_yx)
        print(url_sp)
    elif "youtube" in domain:
        track_data = youtube.get_ytmusic_track_info(user_url)
        url_yx = yandex.search_tracks(track_data["title"], track_data['artist'])
        url_sp = spotify.search_tracks(track_data["title"], track_data['artist'])
        url_dz = deezer.get_track(track_data["title"], track_data['artist'])
        print(url_yx)
        print(url_sp)
        print(url_dz)
