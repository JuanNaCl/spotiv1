from http.client import HTTPException
from fastapi import APIRouter, Depends
from starlette.responses import RedirectResponse
from pymongo.database import Database
from datetime import datetime, timezone 
from app.services.spotify import spotify_service
from app.db.mongodb import get_mongo_db
from app.services.ytmusic import ytmusic_service
from app.services.base import MusicService

router = APIRouter()
service_map = {
    "spotify": spotify_service,
    "ytmusic": ytmusic_service
}

@router.get("/login/{provider}", tags=["Authentication"])
async def login(provider: str):
    if provider not in service_map:
        raise HTTPException(status_code=404, detail="Provider not found")
    
    auth_url = service_map[provider].get_auth_url()
    return RedirectResponse(auth_url)

@router.get("/callback/{provider}", tags=["Authentication"])
async def callback(provider: str, code: str, db: Database = Depends(get_mongo_db)):
    if provider not in service_map:
        raise HTTPException(status_code=404, detail="Provider not found")

    service: MusicService = service_map[provider]
    
    try:
        # 1. Obtener token y perfil del usuario
        token_info = service.exchange_code_for_token(code)
        access_token = token_info.get("access_token")
        
        # 2. Obtener perfil
        user_profile = service.get_user_profile(access_token)
        user_id = user_profile["id"]

        # 3. Obtener canciones más escuchadas (usando el nuevo método)
        top_tracks = service.get_tracks_from_recent(access_token)

        # 4. Guardar en MongoDB
        await db["users"].update_one(
            {"provider_id": user_id, "provider": provider},
            {
                "$set": {
                    "provider": provider,
                    "provider_id": user_id,
                    "display_name": user_profile.get("display_name"),
                    "profile_image": user_profile.get("profile_image"),
                    "token_info": token_info,
                    "top_tracks": top_tracks, # Guardar las canciones
                    "last_updated": datetime.now(timezone.utc)
                }
            },
            upsert=True
        )
        return {"status": "success", "message": f"Usuario de {provider} autenticado."}

    except Exception as e:
        return {"status": "error", "message": str(e)}