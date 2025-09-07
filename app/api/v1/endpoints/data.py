import random
from fastapi import APIRouter, Query, Depends, HTTPException
from pymongo.database import Database
from typing import List

from app.db.mongodb import get_mongo_db
from app.services.spotify import spotify_service
from app.services.ytmusic import ytmusic_service
from app.services.base import MusicService

router = APIRouter()

# Mapeamos los servicios para que sea más fácil de usar
service_map = {
    "spotify": spotify_service,
    "ytmusic": ytmusic_service
}

@router.get("/game/random_tracks", tags=["Game Data"])
async def get_random_tracks_for_game(
    user_ids: List[str] = Query(..., description="Lista de IDs de usuario de nuestra plataforma"),
    count: int = Query(10, description="Número de canciones a devolver"),
    db: Database = Depends(get_mongo_db)
):
    """
    Obtiene canciones del historial reciente de los jugadores en tiempo real.
    """
    all_tracks = []
    
    # Busca los usuarios en la base de datos para obtener su token y proveedor
    users_cursor = db["users"].find({"provider_id": {"$in": user_ids}})
    
    async for user in users_cursor:
        provider = user.get("provider")
        token_info = user.get("token_info")
        
        if not provider or not token_info:
            continue

        service: MusicService = service_map.get(provider)
        
        if not service:
            continue

        try:
            # Llama al nuevo método para obtener las canciones del historial
            user_tracks = service.get_tracks_from_recent(token_info.get("access_token"))
            
            for track in user_tracks:
                track["owner_id"] = user["provider_id"]
                track["provider"] = provider
                all_tracks.append(track)
        except Exception as e:
            # Ignorar errores de un solo usuario para no detener el juego
            print(f"Error al obtener canciones para el usuario {user['provider_id']} de {provider}: {e}")
            continue

    if not all_tracks:
        raise HTTPException(status_code=404, detail="No se encontraron canciones para los usuarios especificados. Asegúrate de que los tokens de acceso sean válidos.")

    # Eliminamos duplicados
    unique_tracks = {f"{track['id']}-{track['provider']}": track for track in all_tracks}
    
    # Seleccionamos 'count' canciones aleatorias
    sample_size = min(count, len(unique_tracks))
    random_selection = random.sample(list(unique_tracks.values()), sample_size)

    return {"tracks": random_selection}