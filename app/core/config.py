from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Spotify
    SPOTIFY_CLIENT_ID: str
    SPOTIFY_CLIENT_SECRET: str
    SPOTIFY_REDIRECT_URI: str

    # YouTube Music
    YTMUSIC_CLIENT_ID: str
    YTMUSIC_CLIENT_SECRET: str
    YTMUSIC_REDIRECT_URI: str

    # MongoDB
    MONGO_URL: str
    MONGO_USER: str
    MONGO_PASS: str

    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str    

    # Carga las variables desde el archivo .env
    model_config = SettingsConfigDict(env_file=".env")

# Instancia única para ser importada en otros módulos
settings = Settings()