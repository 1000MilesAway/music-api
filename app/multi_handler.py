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

IS_PROD = os.getenv("IS_PROD", "").strip().lower() in {"1", "true", "yes", "on"}

_proxy = os.getenv("PROXY_URL", "").strip()
proxies = {"http": _proxy, "https": _proxy} if _proxy else None

MF_TOKEN = os.getenv("MUSICFETCH_TOKEN", "")

APPLE_TOKEN = os.getenv("APPLE_MUSIC_TOKEN", "")

SPOTIFY_CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID", "")
SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET", "")

YT_CLIENT_ID = os.getenv("YT_CLIENT_ID", "")
YT_CLIENT_SECRET = os.getenv("YT_CLIENT_SECRET", "")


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
    


    # def search_on_platforms(self, url: str, filter_srvc, type="track"):
    #     """
    #     Делает поиск по платформам из полученных из ссылки данных
        
    #     Параметры:
    #         url (str): Ссылка на трек в одной из платформ (например, 'https://open.spotify.com/track/4EC81w5nKG5tZlkHyKT2vO')
        
    #     Возвращает:
    #         dict: Словарь с найденными ссылками на различные платформы
    #     """
    #     domain = get_domain_from_url_basic(url)

    #     handler = None
    #     result = None
    #     for k, v in self.handlers.items():
    #         if k in domain:
    #             handler = self.handlers[k]
    #             if k in ["spotify", "apple"]:
    #                 result = self.mf_by_url(url, filter_srvc)
    #                 break
    #             else:
    #                 try:
    #                     if type == "track":
    #                         track_data = handler.get_track_info(url)
    #                     elif type == "album":
    #                         track_data = handler.get_album_info(url)
    #                 except Exception as e:
    #                     logger.warning(f"Not found {url} on {k}")
    #                     break

    #                 for h in ["spotify", "apple"]:
    #                     if type == "track":
    #                         search_result = self.handlers[h].search_track(track_data["title"], track_data["artists"], track_data["album"])
    #                     elif type == "album":
    #                         search_result = self.handlers[h].search_album(track_data["artists"], track_data["album"], track_data["type"])
    #                     else:
    #                         raise HTTPException(status_code=501, detail="Wrong media type")
    #                     if search_result is not None:
    #                         result = self.mf_by_url(search_result["url"], filter_srvc)
    #                         break
                    

    #     if result is None: # and not k in ["mts"]
    #         result = self.mf_by_url(url, filter_srvc)
        
    #     for ru_h in ["mts", "yandex"]:
    #         if ru_h in filter_srvc.keys():
    #             if ru_h in url:
    #                 result["services_data"][ru_h] = {"url": url, "image": None}
    #                 continue
    #             if result:
    #                 try:
    #                     dat = result["media_data"]
    #                     search_result = self.handlers[ru_h].search_track(dat["title"], dat["artists"], dat["album"])
    #                     # if search_result is not None:
    #                     result["services_data"][ru_h] = search_result
    #                 except Exception as e:
    #                     result["services_data"][ru_h] = None
    #                     logger.error(f"Error searching on {ru_h}: {str(e)}")


    #     return result
        
    
    # def user_search_query(self, query, filter_srvc):
    #     """
    #     Делает поиск по платформам из полученных из ссылки данных
        
    #     Параметры:
    #         url (str): Ссылка на альбом в одной из платформ (youtube, deezer не поддерживаются)
        
    #     Возвращает:
    #         dict: Словарь с найденными ссылками на различные платформы
    #     """
        
    #     result = None
    #     try:
    #         for h in ["spotify", "apple"]:
    #             try:
    #                 album_data = self.handlers[h].search_album(None, query, None)
    #             except Exception as e:
    #                 logger.error(f"searching track {query} on service {h}: {str(e)}")
    #                 continue
    #             if album_data is not None:
    #                 result = self.mf_by_url(album_data["url"], filter_srvc)
    #                 break
                
    #         else:
    #             for h in ["spotify", "apple"]:
    #                 try:
    #                     track_data = self.handlers[h].search_track(query, None, None)
    #                 except Exception as e:
    #                     logger.error(f"searching track {query} on service {h}: {str(e)}")
    #                     continue
    #                 if track_data is not None:
    #                     result = self.mf_by_url(track_data["url"], filter_srvc)
    #                     break
    #             else:
    #                 return None

    #         for ru_h in ["mts"]:
    #             if ru_h not in filter_srvc.keys(): continue
    #             if result:
    #                 try:
    #                     dat = result["media_data"]
    #                     search_result = self.handlers[ru_h].search_track(dat["title"], dat["artists"], dat["album"])
    #                     if search_result is not None:
    #                         result["services_data"][ru_h] = search_result
    #                     else:
    #                         result["services_data"][ru_h] = None
    #                 except Exception as e:
    #                     logger.error(f"Error searching on {ru_h}: {str(e)}")
                    

    #         return result
    #     except Exception as e:
    #         logger.error(f"Unexpected error in user query search: {str(e)}")
    #         return {}


    # def mf_by_url(self, url: str, filter_srvc):
    #     try:
    #         result = self.mf_handler.get_on_services(url, filter_srvc.copy())
    #         return result

    #     except Exception as e:
    #         logger.error(f"MF error: {str(e)}")
    #         raise e



    def _get_handler_from_url(self, url: str):
        """Определяет, какой хендлер подходит по домену."""
        domain = get_domain_from_url_basic(url)
        for k, v in self.handlers.items():
            if k in domain:
                return k, v
        return None, None

    def _search_via_mf(self, url: str, filter_srvc: dict):
        """Ищет через MusicFetch по ссылке."""
        try:
            return self.mf_handler.by_url(url, filter_srvc)
        except Exception as e:
            logger.warning(f"MF not found for {url}: {e}")
            return None

    def _search_with_fallback(self, handler_key: str, handler, url: str, filter_srvc: dict, media_type="track"):
        """
        Если MF не поддерживает платформу:
        1. получаем метаданные у платформы
        2. ищем на spotify/apple
        3. если нашли → снова в MF
        """            

        try:
            media_type, track_data = handler.get_media_info(url) # if media_type == "track" else 
        except Exception as e:
            logger.warning(f"Not found {url} on {handler_key}: {e}")
            return None

        for h in ["spotify", "apple"]:
            search_fn = (
                self.handlers[h].search_track if media_type == "track"
                else self.handlers[h].search_album
            )
            if media_type == "track":
                search_result = search_fn(track_data["title"], track_data["artists"], track_data["album"])
            elif media_type == "album": 
                search_result = search_fn(track_data["artists"], track_data["album"], track_data["type"])
                
            if search_result:
                return media_type, self._search_via_mf(search_result["url"], filter_srvc)
        return None

    def _search_missing_platforms(self, result: dict, url: str, filter_srvc: dict, media_type="track"):
        """
        Если MF не нашёл трек на платформе → пробуем искать напрямую через её handler.
        Работает для RU (MTS, Yandex), но можно расширять и на другие сервисы.
        """
        if not result:
            return result

        media_data = result.get("media_data", {})
        for srvc in filter_srvc.keys():
            # если MF уже вернул результат → пропускаем
            if result["services_data"].get(srvc):
                continue

            handler = self.handlers.get(srvc)
            if not handler:
                continue  # у нас нет хендлера для этой платформы

            try:
                if media_type == "track":
                    search_result = handler.search_track(
                        media_data.get("title"),
                        media_data.get("artists"),
                        media_data.get("album"),
                    )
                elif media_type == "album":
                    search_result = handler.search_album(
                        media_data.get("artists"),
                        media_data.get("album"),
                        media_data.get("type"),
                    )
                else:
                    raise HTTPException(status_code=501, detail="Wrong media type")

                result["services_data"][srvc] = search_result
            except Exception as e:
                logger.error(f"Error searching on {srvc}: {str(e)}")
                result["services_data"][srvc] = None

        return result

    def search_on_platforms(self, url: str, filter_srvc: dict, media_type="track") -> dict:
        """Главный метод поиска."""
        handler_key, handler = self._get_handler_from_url(url)
        result = None

        if handler_key in ["spotify", "apple", "youtube"]:
            result = self._search_via_mf(url, filter_srvc)
        elif handler:
            media_type, result = self._search_with_fallback(handler_key, handler, url, filter_srvc, media_type)

        # если ничего не нашли, пробуем MF напрямую
        if result is None:
            result = self._search_via_mf(url, filter_srvc)

        # добавляем поиск по ru-платформам
        result = self._search_missing_platforms(result, url, filter_srvc, media_type)
        return media_type, result

    def user_search_query(self, query: str, filter_srvc: dict, media_type="track") -> dict:
        """
        Ищет трек или альбом по текстовому запросу (например, "Gorillaz Tranz").
        Логика:
        1. Сначала ищем альбом/трек в поддерживаемых хендлерах (Spotify/Apple).
        2. Берём URL и пробрасываем в search_on_platforms для дальнейшей обработки.
        3. Если ничего не нашли — возвращаем None.
        """
        candidate_url = None

        try:
            # 1. сначала пробуем альбом
            for h in ["spotify", "apple"]:
                try:
                    track_data = self.handlers[h].search_track(query, None, None)
                except Exception as e:
                    logger.error(f"Searching track '{query}' on {h}: {str(e)}")
                    continue
                if track_data and track_data.get("url"):
                    candidate_url = track_data["url"]
                    media_type = "track"
                    break

            # 2. если альбомов нет — пробуем трек
            if not candidate_url:
                for h in ["spotify", "apple"]:
                    try:
                        album_data = self.handlers[h].search_album(None, query, None)
                    except Exception as e:
                        logger.error(f"Searching album '{query}' on {h}: {str(e)}")
                        continue
                    if album_data and album_data.get("url"):
                        candidate_url = album_data["url"]
                        media_type = "album"
                        break
                

            # 3. если вообще ничего не нашли
            if not candidate_url:
                return None

            # 4. весь пайплайн делаем через search_on_platforms
            return self.search_on_platforms(candidate_url, filter_srvc, media_type)

        except Exception as e:
            logger.error(f"Unexpected error in user query search: {str(e)}")
            return {}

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