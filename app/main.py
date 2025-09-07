from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.api.v1.api import api_router
from app.db.mongodb import connect_to_mongo, close_mongo_connection

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Al iniciar la aplicación
    await connect_to_mongo()
    yield
    # Al apagar la aplicación
    await close_mongo_connection()

app = FastAPI(
    title="Guess the Listener - Spotify Data Service",
    lifespan=lifespan
)

# Incluir los routers de la API con un prefijo de versión
app.include_router(api_router, prefix="/api/v1")

@app.get("/", tags=["Root"])
async def read_root():
    return {"message": "Bienvenido al Microservicio de Datos de Spotify para 'Guess the Listener'"}