import logging
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

logger = logging.getLogger("uvicorn.error")

class MongoDB:
    client: AsyncIOMotorClient = None
    db = None

db_instance = MongoDB()

async def connect_to_mongo():
    """Initializes the MongoDB client pool."""
    try:
        db_instance.client = AsyncIOMotorClient(
            settings.MONGODB_URL,
            serverSelectionTimeoutMS=5000
        )
        db_instance.db = db_instance.client.get_database("advanced_agent_db")
        
        await db_instance.client.admin.command('ping')
        logger.info("🔌 MongoDB connection established successfully.")
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        raise e

async def close_mongo_connection():
    """Closes the MongoDB client pool safely."""
    if db_instance.client:
        db_instance.client.close()
        logger.info("🔌 MongoDB connection closed.")

def get_database():
    """Dependency injection helper to access the raw database instance."""
    return db_instance.db