from yandex_music import Client


client = Client().init()

type_to_name = {
    'track': 'трек',
    'artist': 'исполнитель',
    'album': 'альбом',
    'playlist': 'плейлист',
    'video': 'видео',
    'user': 'пользователь',
    'podcast': 'подкаст',
    'podcast_episode': 'эпизод подкаста',
}



def search_tracks(title, artist):
    query = f"{title} {artist}"

    search_result = client.search(query, type_="track", playlist_in_best=False)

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

def get_track_by_id(id):
    tracks = client.tracks(id)
    return tracks

def get_data_by_url(url):
    id = url.split("/")[-1]
    tracks = client.tracks(id)
    return tracks[0]


