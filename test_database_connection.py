"""Test MongoDB connection."""

import asyncio
from database import connect_to_mongo, close_mongo_connection


async def test_connection():
    """Test database connection."""
    try:
        print("Testing MongoDB connection...")
        await connect_to_mongo()
        print("✅ Database connection successful!")
        await close_mongo_connection()
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False


if __name__ == "__main__":
    asyncio.run(test_connection())
