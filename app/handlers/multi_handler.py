# from . import spotify, yandex, deezer_handler, youtube
from handlers.spotify_handler import SpotifyHandler
from handlers.deezer_handler import DeezerHandler
from handlers.youtube_handler import YouTubeHandler
from handlers.yandex_handler import YandexHandler
from handlers.apple_handler import AppleHandler
# from handlers.tidal_handler import TidalHandle
from handlers.mts_handler import MTSHandler

from handlers.musicfetch_handler import MFHandler
from urllib.parse import urlparse
import os

import logging

from fastapi import HTTPException

IS_PROD = os.getenv("IS_PROD", False)

if IS_PROD:
    proxies = None
else:
    proxies = {
        "http": "http://127.0.0.1:2080",
        "https": "http://127.0.0.1:2080"
    }

MF_TOKEN = '***REMOVED***'

APPLE_TOKEN = "***REMOVED***"

SPOTIFY_CLIENT_ID = "***REMOVED***"
SPOTIFY_CLIENT_SECRET = "***REMOVED***"

YT_CLIENT_ID = "***REMOVED***"
YT_CLIENT_SECRET = "***REMOVED***"


logger = logging.getLogger(__name__)


class MultiPlatformHandler:
    """
    Этот класс подключается к апи всех платформ и делает поиск между ними
    """
    def __init__(self):
        self.handlers = {
            "apple": AppleHandler(APPLE_TOKEN, proxies),
            "youtube": YouTubeHandler(YT_CLIENT_ID, YT_CLIENT_SECRET, proxies),
            "yandex": YandexHandler(),
            "deezer": DeezerHandler(proxies),
            "spotify": SpotifyHandler(SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, proxies),
            "mts": MTSHandler()
            # "tidal": TidalHandler(proxies)
        }
        self.mf_handler = MFHandler(MF_TOKEN)
    
    # def search_track_on_platforms(self, url: str, filter_srvc):
    #     """
    #     Делает поиск по платформам из полученных из ссылки данных
        
    #     Параметры:
    #         url (str): Ссылка на трек в одной из платформ (например, 'https://open.spotify.com/track/4EC81w5nKG5tZlkHyKT2vO')
        
    #     Возвращает:
    #         dict: Словарь с найденными ссылками на различные платформы
    #     """
    #     domain = get_domain_from_url_basic(url)
    #     result_responses = {}

    #     handler = None
    #     for k, v in self.handlers.items():
    #         if k in domain:
    #             handler = self.handlers[k]
    #             break
        
    #     if handler is None:
    #         raise HTTPException(status_code=501, detail=f"Not implemented")

    #     track_data = handler.get_track_info(url)
    #     track_data["srv"] = k
        
    #     for k, v in self.handlers.items():
    #         if handler == v:
    #             continue
    #         if not filter_srvc[k]:
    #             continue
    #         try:
    #             result = v.search_track(track_data["title"], track_data["artists"], track_data["album"])
    #             if result is None:
    #                 result = v.search_track(track_data["title"], track_data["artists"], None)
    #                 if result is None:
    #                     logger.warning(f"not found track {url} on service {k.capitalize()}")
    #             result_responses[k] = result
    #         except Exception as e:
    #             logger.error(f"searching track {url} on service {k.capitalize()}: {str(e)}")
    #             result_responses[k] = None
        
        
    #     text = f"{track_data['title']} | {track_data['artists']}"

    #     return {"services_data": result_responses, "track_data": track_data}


    # def search_album_on_platforms(self, url: str, filter_srvc):
    #     """
    #     Делает поиск по платформам из полученных из ссылки данных
        
    #     Параметры:
    #         url (str): Ссылка на альбом в одной из платформ (youtube, deezer не поддерживаются)
        
    #     Возвращает:
    #         dict: Словарь с найденными ссылками на различные платформы
    #     """
    #     domain = get_domain_from_url_basic(url)
    #     result_responses = {}

    #     handler = None
    #     handler_name = ""
    #     for k, v in self.handlers.items():
    #         if k in ["youtube"]:
    #             continue
    #         if k in domain:
    #             handler = self.handlers[k]
    #             handler_name = domain
    #             break
        
    #     if handler is None:
    #         raise HTTPException(status_code=501, detail=f"Not implemented")

    #     track_data = handler.get_album_info(url)
    #     track_data["srv"] = k
        
        
    #     for k, v in self.handlers.items():
    #         if handler == v:
    #             continue
    #         if k in ["youtube"]:
    #             continue
    #         if not filter_srvc[k]:
    #             continue
    #         try:
    #             result = v.search_album(track_data["artists"], track_data["album"], track_data["type"])
    #             if result is None:
    #                 logger.warning(f"not found album {url} on {k.capitalize()}")
    #             result_responses[k] = result
    #         except Exception as e:
    #             logger.error(f"searching album {url} on {k.capitalize()}: {str(e)}")
    #             result_responses[k] = None
        

    #     return {"services_data": result_responses, "track_data": track_data}

    def search_on_platforms(self, url: str, filter_srvc, type="track"):
        """
        Делает поиск по платформам из полученных из ссылки данных
        
        Параметры:
            url (str): Ссылка на трек в одной из платформ (например, 'https://open.spotify.com/track/4EC81w5nKG5tZlkHyKT2vO')
        
        Возвращает:
            dict: Словарь с найденными ссылками на различные платформы
        """
        domain = get_domain_from_url_basic(url)

        handler = None
        result = None
        for k, v in self.handlers.items():
            if k in domain:
                handler = self.handlers[k]
                if k in ["spotify", "apple"]:
                    result = self.mf_by_url(url, filter_srvc)
                    break
                else:
                    try:
                        if type == "track":
                            track_data = handler.get_track_info(url)
                        elif type == "album":
                            track_data = handler.get_album_info(url)
                    except Exception as e:
                        logger.warning(f"Not found {url} on {k}")
                        break

                    for h in ["spotify", "apple"]:
                        if type == "track":
                            search_result = self.handlers[h].search_track(track_data["title"], track_data["artists"], track_data["album"])
                        elif type == "album":
                            search_result = self.handlers[h].search_album(track_data["artists"], track_data["album"], track_data["type"])
                        else:
                            raise HTTPException(status_code=501, detail="Wrong media type")
                        if search_result is not None:
                            result = self.mf_by_url(search_result["url"], filter_srvc)
                            break
                    

        if result is None: # and not k in ["mts"]
            result = self.mf_by_url(url, filter_srvc)
        
        for ru_h in ["mts", "yandex"]:
            if ru_h in filter_srvc.keys():
                if ru_h in url:
                    result["services_data"][ru_h] = {"url": url, "image": None}
                    continue
                if result:
                    try:
                        dat = result["media_data"]
                        search_result = self.handlers[ru_h].search_track(dat["title"], dat["artists"], dat["album"])
                        if search_result is not None:
                            result["services_data"][ru_h] = search_result
                        else: 
                            result["services_data"][ru_h] = None
                    except Exception as e:
                        logger.error(f"Error searching on {ru_h}: {str(e)}")
                        break


        return result
        


    def search_non_mf(self, url, filter_srvc):
        pass
    
    def user_search_query(self, query, filter_srvc):
        """
        Делает поиск по платформам из полученных из ссылки данных
        
        Параметры:
            url (str): Ссылка на альбом в одной из платформ (youtube, deezer не поддерживаются)
        
        Возвращает:
            dict: Словарь с найденными ссылками на различные платформы
        """
        
        result = None
        try:
            for h in ["spotify", "apple"]:
                try:
                    album_data = self.handlers[h].search_album(None, query, None)
                except Exception as e:
                    logger.error(f"searching track {query} on service {h}: {str(e)}")
                    continue
                if album_data is not None:
                    result = self.mf_by_url(album_data["url"], filter_srvc)
                    break
                
            else:
                for h in ["spotify", "apple"]:
                    try:
                        track_data = self.handlers[h].search_track(query, None, None)
                    except Exception as e:
                        logger.error(f"searching track {query} on service {h}: {str(e)}")
                        continue
                    if track_data is not None:
                        result = self.mf_by_url(track_data["url"], filter_srvc)
                        break
                else:
                    return None

            for ru_h in ["mts"]:
                if ru_h not in filter_srvc.keys(): continue
                if result:
                    try:
                        dat = result["media_data"]
                        search_result = self.handlers[ru_h].search_track(dat["title"], dat["artists"], dat["album"])
                        if search_result is not None:
                            result["services_data"][ru_h] = search_result
                        else:
                            result["services_data"][ru_h] = None
                    except Exception as e:
                        logger.error(f"Error searching on {ru_h}: {str(e)}")
                    

            return result
        except Exception as e:
            logger.error(f"Unexpected error in user query search: {str(e)}")
            return {}


    # def user_search_request_track(self, query, filter_srvc):
    #     """
    #     Делает поиск по платформам из полученных из ссылки данных
        
    #     Параметры:
    #         url (str): Ссылка на альбом в одной из платформ (youtube, deezer не поддерживаются)
        
    #     Возвращает:
    #         dict: Словарь с найденными ссылками на различные платформы
    #     """
        
    #     result_responses = {}
    #     for k, v in self.handlers.items():
    #         if not filter_srvc[k]:
    #             continue
    #         try:
    #             result = v.search_track(query, None, None)
    #             if result is None:
    #                 logger.warning(f"not found track {query} on service {k.capitalize()}")
    #             result_responses[k] = result
    #         except Exception as e:
    #             logger.error(f"searching track {query} on service {k.capitalize()}: {str(e)}")
    #             result_responses[k] = None

    #     return {"services_data": result_responses}
    
    # def user_search_request_album(self, query, filter_srvc):
    #     """
    #     Делает поиск по платформам из полученных из ссылки данных
        
    #     Параметры:
    #         url (str): Ссылка на альбом в одной из платформ (youtube, deezer не поддерживаются)
        
    #     Возвращает:
    #         dict: Словарь с найденными ссылками на различные платформы
    #     """
        
    #     result_responses = {}
    #     for k, v in self.handlers.items():
    #         if not filter_srvc[k]:
    #             continue
    #         try:
    #             result = v.search_album(None, query, None)
    #             if result is None:
    #                 logger.warning(f"not found track {query} on service {k.capitalize()}")
    #             result_responses[k] = result
    #         except Exception as e:
    #             logger.error(f"searching track {query} on service {k.capitalize()}: {str(e)}")
    #             result_responses[k] = None

    #     return {"services_data": result_responses}

    def mf_by_url(self, url: str, filter_srvc):
        try:

            

            result = self.mf_handler.get_on_services(url, filter_srvc.copy())
            return result

        except Exception as e:
            logger.error(f"MF error: {str(e)}")
            raise e


def get_domain_from_url_basic(url):
    parsed_url = urlparse(url)
    if parsed_url.netloc == "youtu.be":
        return "youtube"
    return parsed_url.netloc



if __name__ == '__main__':
    user_url = "https://music.yandex.ru/album/385258/track/3581309"
    # user_url = "https://open.spotify.com/track/62oaDoBveZxvZb94ziiMXi"
    # user_url = "https://www.deezer.com/track/10240180"
    # user_url = "https://music.youtube.com/watch?v=sy1dYFGkPUE"

    # user_url = "https://music.yandex.ru/album/7019818/track/50688531"

    fac = MultiPlatformHandler()
    results = fac.search_album_on_platforms(user_url)
    print(results)
    # get_tracks_cross_platform(user_url)