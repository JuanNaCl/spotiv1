from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

class MongoDB:
    client: AsyncIOMotorClient = None

db = MongoDB()

async def get_mongo_db():
    return db.client["guess_listener"]

async def connect_to_mongo():
    print("Conectando a MongoDB...")
    db.client = AsyncIOMotorClient(settings.MONGO_URL)
    print("Conexión a MongoDB exitosa.")

async def close_mongo_connection():
    print("Cerrando conexión con MongoDB...")
    db.client.close()
    print("Conexión con MongoDB cerrada.")