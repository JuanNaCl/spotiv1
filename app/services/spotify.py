import base64
import requests
from app.core.config import settings
from app.services.base import MusicService

SPOTIFY_AUTH_URL = "https://accounts.spotify.com/authorize"
SPOTIFY_TOKEN_URL = "https://accounts.spotify.com/api/token"
SPOTIFY_API_URL = "https://api.spotify.com/v1"

class SpotifyService(MusicService):
    def get_auth_url(self) -> str:
        # Los 'scopes' para leer playlists y top tracks
        scope = "user-read-private user-library-read playlist-read-private user-top-read user-read-recently-played"
        params = {
            'client_id': settings.SPOTIFY_CLIENT_ID,
            'redirect_uri': settings.SPOTIFY_REDIRECT_URI,
            'response_type': 'code',
            'scope': scope
        }
        auth_request = requests.Request('GET', SPOTIFY_AUTH_URL, params=params).prepare()
        return auth_request.url

    def exchange_code_for_token(self, code: str) -> dict:
        client_creds = f"{settings.SPOTIFY_CLIENT_ID}:{settings.SPOTIFY_CLIENT_SECRET}"
        client_creds_b64 = base64.b64encode(client_creds.encode()).decode()
        
        headers = {
            "Authorization": f"Basic {client_creds_b64}",
            "Content-Type": "application/x-www-form-urlencoded"
        }
        
        data = {
            'grant_type': 'authorization_code',
            'code': code,
            'redirect_uri': settings.SPOTIFY_REDIRECT_URI
        }
        
        response = requests.post(SPOTIFY_TOKEN_URL, data=data, headers=headers)
        response.raise_for_status() 
        return response.json()

    def get_user_profile(self, access_token: str) -> dict:
        headers = {"Authorization": f"Bearer {access_token}"}
        response = requests.get(f"{SPOTIFY_API_URL}/me", headers=headers)
        response.raise_for_status()
        return response.json()

    def get_tracks_from_recent(self, access_token: str, limit: int = 50) -> list:
        """Obtiene las canciones más recientes que ha escuchado el usuario."""
        headers = {"Authorization": f"Bearer {access_token}"}
        params = {"limit": limit} 
        
        response = requests.get(f"{SPOTIFY_API_URL}/me/player/recently-played", headers=headers, params=params)
        response.raise_for_status()
        print("Oleee")
        tracks = []
        for item in response.json().get("items", []):
            track = item.get("track")
            if track:
                artists = ", ".join([artist["name"] for artist in track.get("artists", [])])
                tracks.append({
                    "id": track.get("id"),
                    "name": track.get("name"),
                    "artist": artists,
                    "album": track.get("album", {}).get("name"),
                    "preview_url": track.get("preview_url"),
                    "image_url": track.get("album", {}).get("images", [{}])[0].get("url")
                })
        return tracks

# Instancia única del servicio
spotify_service = SpotifyService()