from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel, Field
from typing import List, Optional, Annotated
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from utils.kassa import create_payment_url
import os
import re
import json
from fastapi import APIRouter
import utils.log_settings
import logging

import uvicorn
from uvicorn.config import LOGGING_CONFIG #НЕ ТРОГАТЬ

from db.models import Service
from multi_handler import MultiPlatformHandler

IS_PROD = os.getenv("IS_PROD", "").strip().lower() in {"1", "true", "yes", "on"}

from db.database import get_db
from db.crud import CRUD
# Dependency для получения экземпляра CRUD
def get_crud(db: Session = Depends(get_db)):
    return CRUD(db)


logger = logging.getLogger(__name__)

# logger.debug("This is a debug message.")
# logger.info("This is an info message.")
# logger.warning("This is a warning message.")
# logger.error("This is an error message.")
# logger.critical("This is a critical message.")   



app = FastAPI(
    title="WyroMusic API",
    description="API для работы с музыкальными платформами",
    version="1.0.0",
    openapi_tags=[
        {
            "name": "Music",
            "description": "Операции для работы с музыкой"
        }
    ]
)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

mph = MultiPlatformHandler()

class ServiceBase(BaseModel):
    id: int
    name: str
    enabled: Optional[bool] = None

    class Config:
        orm_mode = True

class UserBase(BaseModel):
    id: int
    tg_id: int
    username: Optional[str] = None
    role_id: int = 1
    sub_id: Optional[int] = None
    ref_id: Optional[int] = None
    sub_expire: Optional[datetime] = None
    api_uses: Optional[int] = None
    lang: Optional[str] = None
    # enabled_services: List[UserServices] = None
    enabled_services: List[ServiceBase] = []

    class Config:
        orm_mode = True


class UserTgCreate(BaseModel):
    tg_id: int
    username: Optional[str] = None
    lang: str
    ref_id: Optional[int] = None

class UserUpdate(BaseModel):
    username: Optional[str] = None
    role_id: Optional[int] = None
    sub_id: Optional[int] = None
    ref_id: Optional[int] = None
    node_id: Optional[int] = None
    sub_expire: Optional[datetime] = None
    vless_key: Optional[str] = None
    api_uses: Optional[int] = None

class UserUpdateServices(BaseModel):
    enabled_services: str = None

class FindTrack(BaseModel):
    user_id: Optional[int] = None
    tg_id: Optional[int] = None
    url: str

class Payments(BaseModel):
    user_id: int
    plan_id: int
    
class ShareCreate(BaseModel):
    user_id: Optional[int] = None
    tg_id: Optional[int] = None
    urls: dict
    img: str
    
class Share(BaseModel):
    uid: str

class Lang(BaseModel):
    lang: str
    
    
user_router = APIRouter(prefix="/users", tags=["Users"])
tg_user_router = APIRouter(prefix="/tg/users", tags=["Users"])
payment_router = APIRouter(prefix="/payment", tags=["Payment"])
share_router = APIRouter(prefix="/share", tags=["Share"])

DOMAIN = os.getenv("SHARE_DOMAIN", "localhost")

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "API is running"}

@share_router.post("/create", tags=["Share"])
def create_share_urls(data: ShareCreate, crud: CRUD = Depends(get_crud)):
    if data.user_id:
        user = crud.get_user(data.user_id)
    elif data.tg_id:
        user = crud.get_user_tg(data.tg_id)
    else:
        raise HTTPException(status_code=403)
    if user is None:
        raise HTTPException(status_code=403)
    
    expire = None
    if user.sub_id == 1:
        expire = datetime.now() + datetime.timedelta(days=7)
    urls = crud.create_share_urls(user.id, data.urls, data.img, expire)
    link = f"https://{DOMAIN}/share/{str(urls.id)}"
    return link

@share_router.get("/get", tags=["Share"])
def get_share_urls(data: Share, crud: CRUD = Depends(get_crud)):
    try:
        urls = crud.get_share_urls(data.uid)
        return urls
    except ValueError as e:
        raise HTTPException(status_code=404, detail="Item not found")

# ---------------------- Tg user Endpoints ----------------------
@tg_user_router.post("/", response_model=UserBase, tags=["Users"])
def create_user_tg(user: UserTgCreate, crud: CRUD = Depends(get_crud)):
    db_user = crud.create_user(user.model_dump())
    if not db_user:
        raise HTTPException(status_code=400, detail="User creation failed")
    return db_user

@tg_user_router.get("/{user_id}", response_model=UserBase, tags=["Users"])
def get_user_tg(user_id: int, crud: CRUD = Depends(get_crud)):
    db_user = crud.get_user_tg(user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user

@tg_user_router.put("/{user_id}", response_model=UserBase, tags=["Users"])
def update_user_tg(user_id: int, user: UserUpdate, crud: CRUD = Depends(get_crud)):
    db_user = crud.update_user_tg(user_id, user.dict(exclude_unset=True))
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user

@tg_user_router.post("/services/{user_id}", tags=["Users"])
def update_user_services_tg(user_id: int, data: ServiceBase, crud: CRUD = Depends(get_crud)):
    db_user = crud.get_user_tg(user_id)
    db_user = crud.create_service_user(db_user.id, data.id)
    return db_user

@tg_user_router.delete("/services/{user_id}",  tags=["Users"])
def update_user_services_tg(user_id: int, data: ServiceBase, crud: CRUD = Depends(get_crud)):
    db_user = crud.get_user_tg(user_id)
    db_user = crud.delete_service_user(db_user.id, data.id)
    return db_user

@tg_user_router.post("/lang/{user_id}",  tags=["Users"])
def update_user_services_tg(user_id: int, data: Lang, crud: CRUD = Depends(get_crud)):
    db_user = crud.update_user_tg(user_id, data.dict(exclude_unset=True))
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user


@app.get("/plans", tags=["Plans"])
def get_all_plans(crud: CRUD = Depends(get_crud)):

    return crud.get_all_plans()

@app.post("/search/audio", tags=["Music"])
def find_audio(data: FindTrack, crud: CRUD = Depends(get_crud)): #token: Annotated[str, Depends(oauth2_scheme)], 
    if data.user_id:
        user = crud.get_user(data.user_id)
    elif data.tg_id:
        user = crud.get_user_tg(data.tg_id)
    else:
        raise HTTPException(status_code=403)
    if user is None:
        raise HTTPException(status_code=403)
    if user.sub_id == 1 and user.api_uses == 0:
        raise HTTPException(status_code=402, detail=f"User exceed search quota")
    
    expire = None
    if user.sub_id == 1:
        expire = datetime.now() + timedelta(days=30)

    user_url = data.url
    filter_srvc = get_enabled_services_user(user.enabled_services)
    result = mph.search_on_platforms(user_url, filter_srvc, "track")
    
    if len(result) > 0:
        media_data = result["media_data"]
        if len(media_data["artists"]):
            title = media_data["title"] + "\n" + media_data["artists"][0]
        else:
            title = media_data["title"]
        urls = crud.create_log(user.id, user_url, "audio", result["services_data"], media_data["image"], title, expire)
        link = f"https://{DOMAIN}/share/{str(urls.id)}"
        result["multilink"] = link
        result["title"] = title
        if user.sub_id == 1:
            crud.user_minus_api_uses(user.id)
    

    return result

@app.post("/search/album", tags=["Music"])
def find_albums(data: FindTrack, crud: CRUD = Depends(get_crud)): #token: Annotated[str, Depends(oauth2_scheme)], 
    if data.user_id:
        user = crud.get_user(data.user_id)
    elif data.tg_id:
        user = crud.get_user_tg(data.tg_id)
    else:
        raise HTTPException(status_code=403)
    if user is None:
        raise HTTPException(status_code=403)
    if user.sub_id == 1 and user.api_uses == 0:
        raise HTTPException(status_code=402, detail=f"User exceed search quota")
    
    expire = None
    if user.sub_id == 1:
        expire = datetime.now() + timedelta(days=30)

    user_url = data.url
    filter_srvc = get_enabled_services_user(user.enabled_services)
    media_type, result = mph.search_on_platforms(user_url, filter_srvc, "album")
    
    if len(result) > 0:
        media_data = result["media_data"]
        if len(media_data["artists"]):
            title = media_data["title"] + "\n" + media_data["artists"][0]
        else:
            title = media_data["title"]
        urls = crud.create_log(user.id, user_url, media_type, result["services_data"], media_data["image"], title, expire)
        link = f"https://{DOMAIN}/share/{str(urls.id)}"
        result["multilink"] = link
        result["title"] = title
        if user.sub_id == 1:
            crud.user_minus_api_uses(user.id)
    # else:
    #     crud.create_log(user.id, False, user_url, "album")
    

    return result


@app.post("/search/track", tags=["Music"])
def find_tracks(data: FindTrack, crud: CRUD = Depends(get_crud)): #token: Annotated[str, Depends(oauth2_scheme)], 
    if data.user_id:
        user = crud.get_user(data.user_id)
    elif data.tg_id:
        user = crud.get_user_tg(data.tg_id)
    else:
        raise HTTPException(status_code=403)
    if user is None:
        raise HTTPException(status_code=403)
    if user.sub_id == 1 and user.api_uses == 0:
        raise HTTPException(status_code=402, detail=f"User exceed search quota")
    
    expire = None
    if user.sub_id == 1:
        expire = datetime.now() + timedelta(days=30)

    user_url = data.url
    filter_srvc = get_enabled_services_user(user.enabled_services)
    media_type, result = mph.search_on_platforms(user_url, filter_srvc, "track")

    if len(result) > 0:
        media_data = result["media_data"]
        if len(media_data["artists"]):
            title = media_data["title"] + "\n" + media_data["artists"][0]
        else:
            title = media_data["title"]
        urls = crud.create_log(user.id, user_url, media_type, result["services_data"], media_data["image"], title, expire)
        link = f"https://{DOMAIN}/share/{str(urls.id)}"
        result["multilink"] = link
        result["title"] = title
        if user.sub_id == 1:
            crud.user_minus_api_uses(user.id)

    return result

@app.post("/search/custom", tags=["Music"])
def find_tracks_custom(data: FindTrack, crud: CRUD = Depends(get_crud)): #token: Annotated[str, Depends(oauth2_scheme)], 
    if data.user_id:
        user = crud.get_user(data.user_id)
    elif data.tg_id:
        user = crud.get_user_tg(data.tg_id)
    else:
        raise HTTPException(status_code=403)
    if user is None:
        raise HTTPException(status_code=403)
    if user.sub_id == 1 and user.api_uses == 0:
        raise HTTPException(status_code=402, detail=f"User exceed search quota")
    
    expire = None
    if user.sub_id == 1:
        expire = datetime.now() + timedelta(days=30)

    user_url = data.url
    filter_srvc = get_enabled_services_user(user.enabled_services)
    _, result = mph.user_search_query(user_url, filter_srvc)

    if len(result) > 0:
        media_data = result["media_data"]
        if len(media_data["artists"]):
            title = media_data["title"] + "\n" + media_data["artists"][0]
        else:
            title = media_data["title"]
        urls = crud.create_log(user.id, user_url, "query", result["services_data"], media_data["image"], title, expire)
        link = f"https://{DOMAIN}/share/{str(urls.id)}"
        result["multilink"] = link
        result["title"] = title
        if user.sub_id == 1:
            crud.user_minus_api_uses(user.id)
    # else:
    #     crud.create_log(user.id, False, user_url, "query")
        
    return result

FRONT_FILTER = {'apple': True, 'youtube': True, 'yandex': True, 'deezer': True, 'spotify': True, 'amazon': True, 'soundcloud': True, 'tidal': True, 'bandcamp': True, 'shazam': True}

@app.post("/search/front", tags=["Music"])
def find_tracks_custom(data: FindTrack, crud: CRUD = Depends(get_crud)): #token: Annotated[str, Depends(oauth2_scheme)], 

    
    expire = None


    user_url = data.url
    filter_srvc = FRONT_FILTER
    media_type, result = mph.search_on_platforms(user_url, filter_srvc, "track")

    if len(result) > 0:
        media_data = result["media_data"]
        if len(media_data["artists"]):
            title = media_data["title"] + "\n" + media_data["artists"][0]
        else:
            title = media_data["title"]
        urls = crud.create_log_no_user(user_url, media_type, result["services_data"], media_data["image"], title, expire)
        link = f"https://{DOMAIN}/share/{str(urls.id)}"
        result["multilink"] = link
        result["title"] = title

    # else:
    #     crud.create_log(user.id, False, user_url, "query")
        
    return result

@app.post("/search/front/query", tags=["Music"])
def find_tracks_custom(data: FindTrack, crud: CRUD = Depends(get_crud)): #token: Annotated[str, Depends(oauth2_scheme)], 

    
    expire = None


    user_url = data.url
    filter_srvc = FRONT_FILTER
    _, result = mph.user_search_query(user_url, filter_srvc)


    if len(result) > 0:
        media_data = result["media_data"]
        title = media_data["title"] + "\n" + media_data["artists"][0]
        urls = crud.create_log_no_user(user_url, "query", result["services_data"], media_data["image"], title, expire)
        link = f"https://{DOMAIN}/share/{str(urls.id)}"
        result["multilink"] = link
        result["title"] = title

    # else:
    #     crud.create_log(user.id, False, user_url, "query")
        
    return result


def get_enabled_services_user(user_services):
    result = {}
    for srvc in user_services:
        result[srvc.name] = srvc.enabled
    return result

@app.get("/services/enabled", response_model=List[ServiceBase], tags=["Services"])
def get_enabled_services(crud: CRUD = Depends(get_crud)):
    return crud.get_enabled_services()

@app.get("/info/daily", tags=["Search"])
def get_log(crud: CRUD = Depends(get_crud)):
    return crud.daily_log()



@payment_router.post("/", tags=["Payments"])
def create_payment(payment: Payments, crud: CRUD = Depends(get_crud)):
    plan = crud.get_plan_by_id(payment.plan_id)
    
    url = create_payment_url(payment.user_id, plan, crud)
    return url

@payment_router.delete("/{payment_id}", tags=["Payments"])
def delete_payment(payment_id: int, crud: CRUD = Depends(get_crud)):
    return delete_payment(payment_id)
    

app.include_router(user_router)
app.include_router(tg_user_router)
app.include_router(payment_router)
app.include_router(share_router)

# Запуск приложения
if __name__ == "__main__":
    # user_url = "https://music.yandex.ru/album/385258/track/3581309"
    # user_url = "https://music.yandex.ru/album/37557752"
    # # user_url = "https://open.spotify.com/album/79dL7FLiJFOO0EoehUHQBv"
    # user_url = "https://open.spotify.com/track/62oaDoBveZxvZb94ziiMXi" 
    # # user_url = "https://www.deezer.com/track/10240180"
    # # user_url = "https://music.youtube.com/watch?v=sy1dYFGkPUE"

    # # user_url = "https://music.yandex.ru/album/7019818/track/50688531"

    # fac = MultiPlatformHandler()
    # results = fac.search_track_on_platforms(user_url)
    # print(results)

    uvicorn.run(app, host="0.0.0.0", port=8000, log_config=None)