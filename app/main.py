from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel
from typing import List, Optional, Annotated

import uvicorn
from uvicorn.config import LOGGING_CONFIG

from handlers.multi_handler import MultiPlatformHandler

mph = MultiPlatformHandler()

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

class FindTrack(BaseModel):
    url: str

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "API is running"}


@app.post("/tracks/find", tags=["Music"])
def find_tracks(data: FindTrack): #token: Annotated[str, Depends(oauth2_scheme)], 
    result = mph.search_track_on_platforms(data.url)

    return result


# Запуск приложения
if __name__ == "__main__":
    LOGGING_CONFIG["formatters"]["default"]["fmt"] = "%(asctime)s [%(name)s] %(levelprefix)s %(message)s"
    uvicorn.run(app, host="0.0.0.0", port=8000)