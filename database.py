"""Database configuration and connection for MongoDB Atlas."""

import os
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConnectionFailure
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# MongoDB configuration
MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DATABASE = os.getenv("MONGODB_DATABASE", "campusassist_db")

# Global database client
client = None
database = None


async def connect_to_mongo():
    """Connect to MongoDB Atlas."""
    global client, database
    
    if not MONGODB_URI:
        raise ValueError("MONGODB_URI not found in environment variables")
    
    try:
        client = AsyncIOMotorClient(MONGODB_URI)
        # Test connection
        await client.admin.command('ping')
        database = client[MONGODB_DATABASE]
        print(f"✅ Connected to MongoDB: {MONGODB_DATABASE}")
        return True
    except ConnectionFailure as e:
        print(f"❌ Failed to connect to MongoDB: {e}")
        raise
    except Exception as e:
        print(f"❌ Database connection error: {e}")
        raise


async def close_mongo_connection():
    """Close MongoDB connection."""
    global client
    if client:
        client.close()
        print("MongoDB connection closed")


def get_database():
    """Get database instance."""
    return database
