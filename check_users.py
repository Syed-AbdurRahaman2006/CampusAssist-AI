"""Check MongoDB users for testing."""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

load_dotenv()

async def check_users():
    client = AsyncIOMotorClient(os.getenv('MONGODB_URI'))
    db = client['campusassist_db']
    
    users_count = await db.users.count_documents({})
    print(f'Total users in database: {users_count}')
    
    test_user = await db.users.find_one({'email': 'testuser@example.com'})
    if test_user:
        print(f'\n✅ Test user found:')
        print(f'   Email: {test_user["email"]}')
        print(f'   Full name: {test_user.get("full_name", "N/A")}')
        print(f'   Created: {test_user["created_at"]}')
        print(f'   Active: {test_user.get("is_active", False)}')
    else:
        print('\n❌ Test user not found')
    
    # List all users
    print(f'\nAll users:')
    async for user in db.users.find({}, {'email': 1, 'created_at': 1}):
        print(f'  - {user["email"]} (created: {user["created_at"]})')
    
    client.close()

if __name__ == '__main__':
    asyncio.run(check_users())
