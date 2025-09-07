import requests
from app.core.config import settings
from app.services.base import MusicService

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
YOUTUBE_API_URL = "https://www.googleapis.com/youtube/v3"

class YouTubeMusicService(MusicService):
    def get_auth_url(self) -> str:
        scope = "https://www.googleapis.com/auth/youtube.readonly"
        params = {
            'client_id': settings.YTMUSIC_CLIENT_ID,
            'redirect_uri': settings.YTMUSIC_REDIRECT_URI,
            'response_type': 'code',
            'scope': scope,
            'access_type': 'offline'
        }
        auth_request = requests.Request('GET', GOOGLE_AUTH_URL, params=params).prepare()
        return auth_request.url

    def exchange_code_for_token(self, code: str) -> dict:
        data = {
            'code': code,
            'client_id': settings.YTMUSIC_CLIENT_ID,
            'client_secret': settings.YTMUSIC_CLIENT_SECRET,
            'redirect_uri': settings.YTMUSIC_REDIRECT_URI,
            'grant_type': 'authorization_code'
        }
        response = requests.post(GOOGLE_TOKEN_URL, data=data)
        response.raise_for_status()
        return response.json()

    def get_user_profile(self, token_info: dict) -> dict:
        headers = {"Authorization": f"Bearer {token_info['access_token']}"}
        # La API de YouTube no tiene un endpoint de "perfil" como Spotify,
        # pero podemos obtener el canal del usuario que es lo más parecido.
        response = requests.get(f"{YOUTUBE_API_URL}/channels", headers=headers, params={'part': 'snippet', 'mine': 'true'})
        response.raise_for_status()
        profile_data = response.json()['items'][0]['snippet']
        
        # Normalizamos los datos para que se parezcan a los de Spotify
        return {
            "id": response.json()['items'][0]['id'],
            "display_name": profile_data['title'],
            "profile_image": profile_data['thumbnails']['default']['url']
        }

    def get_tracks_from_recent(self, access_token: str) -> list:
        """
        Obtiene una selección aleatoria de canciones de la playlist "Me gusta"
        o del historial del usuario, que es la alternativa más cercana en la API de YouTube.
        """
        headers = {"Authorization": f"Bearer {access_token}"}
        
        playlist_id = "LL" 
        response = requests.get(f"{YOUTUBE_API_URL}/playlistItems", headers=headers, params={
            'part': 'snippet',
            'playlistId': playlist_id,
            'maxResults': 50
        })
        response.raise_for_status()
        
        tracks = []
        for item in response.json().get("items", []):
            snippet = item.get("snippet", {})
            tracks.append({
                "id": snippet.get("resourceId", {}).get("videoId"),
                "name": snippet.get("title"),
                "artist": snippet.get("videoOwnerChannelTitle", "Unknown"),
                "album": "YouTube",
                "preview_url": None,
                "image_url": snippet.get("thumbnails", {}).get("default", {}).get("url")
            })
        return tracks


# Instancia única del servicio
ytmusic_service = YouTubeMusicService()