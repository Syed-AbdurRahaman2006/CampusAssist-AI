"""
Test script to verify MongoDB persistence of conversations
Tests that conversations are actually saved to MongoDB and persist across sessions
"""

import sys
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
DATABASE_NAME = "campusassist_db"

async def test_mongodb_persistence():
    """Test MongoDB persistence by checking actual database records"""
    
    print("=" * 70)
    print("MongoDB Persistence Test")
    print("=" * 70)
    
    # Connect to MongoDB
    try:
        client = AsyncIOMotorClient(MONGODB_URI)
        db = client[DATABASE_NAME]
        
        # Test connection
        await client.admin.command('ping')
        print("✓ Connected to MongoDB successfully")
        
    except Exception as e:
        print(f"✗ Failed to connect to MongoDB: {e}")
        return False
    
    # Check users collection
    try:
        users_count = await db.users.count_documents({})
        print(f"\n📊 Users Collection:")
        print(f"   Total users: {users_count}")
        
        if users_count > 0:
            users = await db.users.find({}, {"email": 1, "created_at": 1}).to_list(length=10)
            for user in users:
                print(f"   - {user['email']} (created: {user.get('created_at', 'N/A')})")
        
    except Exception as e:
        print(f"✗ Error checking users: {e}")
    
    # Check conversations collection
    try:
        conversations_count = await db.conversations.count_documents({})
        print(f"\n📊 Conversations Collection:")
        print(f"   Total conversations: {conversations_count}")
        
        if conversations_count > 0:
            conversations = await db.conversations.find({}).to_list(length=20)
            
            for conv in conversations:
                user_email = "unknown"
                try:
                    user = await db.users.find_one({"_id": conv['user_id']})
                    if user:
                        user_email = user['email']
                except:
                    pass
                
                msg_count = len(conv.get('messages', []))
                print(f"\n   Conversation: {conv.get('title', 'Untitled')}")
                print(f"   - ID: {conv['_id']}")
                print(f"   - User: {user_email}")
                print(f"   - Mode: {conv.get('mode', 'N/A')}")
                print(f"   - Messages: {msg_count}")
                print(f"   - Created: {conv.get('created_at', 'N/A')}")
                print(f"   - Updated: {conv.get('updated_at', 'N/A')}")
                
                # Show first 2 messages from each conversation
                if msg_count > 0:
                    print(f"   - First messages:")
                    for i, msg in enumerate(conv.get('messages', [])[:2]):
                        question_preview = msg.get('question', '')[:60]
                        print(f"     {i+1}. Q: {question_preview}{'...' if len(msg.get('question', '')) > 60 else ''}")
        else:
            print("   ⚠ No conversations found in database")
            print("   This means conversations are NOT being saved to MongoDB!")
            
    except Exception as e:
        print(f"✗ Error checking conversations: {e}")
    
    # Summary
    print("\n" + "=" * 70)
    print("Test Summary:")
    print("=" * 70)
    
    if conversations_count > 0:
        print(f"✓ PASS: Found {conversations_count} conversation(s) in MongoDB")
        print("✓ Chat persistence is working correctly")
    else:
        print("✗ FAIL: No conversations found in MongoDB")
        print("✗ Chat persistence is NOT working - messages are only in local state")
    
    client.close()
    return conversations_count > 0

if __name__ == "__main__":
    result = asyncio.run(test_mongodb_persistence())
    sys.exit(0 if result else 1)
