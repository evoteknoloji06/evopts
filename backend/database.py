from motor.motor_asyncio import AsyncIOMotorClient
import os
from typing import Optional

class Database:
    client: Optional[AsyncIOMotorClient] = None
    db = None

db_instance = Database()

async def connect_db():
    mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
    db_instance.client = AsyncIOMotorClient(mongo_url)
    db_instance.db = db_instance.client[os.environ.get('DB_NAME', 'plate_recognition_db')]
    print(f"Connected to MongoDB: {os.environ.get('DB_NAME')}")

async def close_db():
    if db_instance.client:
        db_instance.client.close()
        print("Closed MongoDB connection")

def get_db():
    return db_instance.db
