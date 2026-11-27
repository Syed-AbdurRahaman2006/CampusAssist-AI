"""
End-to-end test for chat persistence
Verifies that conversations survive page refresh by testing the full flow
"""

import sys
import asyncio
import httpx
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
DATABASE_NAME = "campusassist_db"
BASE_URL = "http://localhost:8001"

async def test_e2e_persistence():
    """Test end-to-end persistence flow"""
    
    print("=" * 70)
    print("End-to-End Chat Persistence Test")
    print("=" * 70)
    
    # Connect to MongoDB
    try:
        mongo_client = AsyncIOMotorClient(MONGODB_URI)
        db = mongo_client[DATABASE_NAME]
        await mongo_client.admin.command('ping')
        print("✓ Connected to MongoDB")
    except Exception as e:
        print(f"✗ Failed to connect to MongoDB: {e}")
        return False
    
    # Create test user
    test_email = f"e2etest_{int(asyncio.get_event_loop().time())}@example.com"
    test_password = "test123456"
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            # Step 1: Register user
            print(f"\n1️⃣  Registering test user: {test_email}")
            register_response = await client.post(
                f"{BASE_URL}/auth/register",
                json={"email": test_email, "password": test_password}
            )
            
            if register_response.status_code not in [200, 201]:
                print(f"✗ Registration failed (status {register_response.status_code}): {register_response.text}")
                return False
            
            response_data = register_response.json()
            token = response_data.get("access_token")
            if not token:
                print(f"✗ No access token in response: {response_data}")
                return False
            headers = {"Authorization": f"Bearer {token}"}
            print("✓ User registered and auto-logged in")
            
            # Step 2: Create a conversation (simulate first message)
            print("\n2️⃣  Creating conversation with first message")
            conv_title = "Test: Library hours"
            conv_mode = "retrieval"
            
            create_conv_response = await client.post(
                f"{BASE_URL}/conversations",
                json={"title": conv_title, "mode": conv_mode},
                headers=headers
            )
            
            if create_conv_response.status_code not in [200, 201]:
                print(f"✗ Conversation creation failed (status {create_conv_response.status_code}): {create_conv_response.text}")
                return False
            
            conversation = create_conv_response.json()
            conv_id = conversation["id"]
            print(f"✓ Conversation created: {conv_id}")
            print(f"  Title: {conv_title}")
            print(f"  Mode: {conv_mode}")
            
            # Step 3: Send messages to the conversation
            print("\n3️⃣  Sending messages to conversation")
            test_questions = [
                "What are the library hours?",
                "Can I book a study room?",
                "How do I renew books?"
            ]
            
            for i, question in enumerate(test_questions, 1):
                send_msg_response = await client.post(
                    f"{BASE_URL}/conversations/{conv_id}/messages",
                    json={"question": question},
                    headers=headers
                )
                
                if send_msg_response.status_code != 200:
                    print(f"✗ Message {i} failed: {send_msg_response.text}")
                    return False
                
                print(f"✓ Message {i} sent: {question[:50]}...")
            
            # Step 4: Verify in MongoDB
            print("\n4️⃣  Verifying persistence in MongoDB")
            
            # Find user in DB
            user_doc = await db.users.find_one({"email": test_email})
            if not user_doc:
                print("✗ User not found in MongoDB")
                return False
            print(f"✓ User found in MongoDB: {user_doc['_id']}")
            
            # Find conversation in DB
            from bson import ObjectId
            conv_doc = await db.conversations.find_one({"_id": ObjectId(conv_id)})
            if not conv_doc:
                print("✗ Conversation not found in MongoDB")
                return False
            
            print(f"✓ Conversation found in MongoDB")
            print(f"  ID: {conv_doc['_id']}")
            print(f"  Title: {conv_doc['title']}")
            print(f"  Mode: {conv_doc['mode']}")
            print(f"  Messages: {len(conv_doc['messages'])}")
            print(f"  User ID: {conv_doc['user_id']}")
            
            # Expect 2 messages per question (user + assistant)
            expected_message_count = len(test_questions) * 2
            
            if len(conv_doc['messages']) != expected_message_count:
                print(f"✗ Expected {expected_message_count} messages ({len(test_questions)} Q&A pairs), found {len(conv_doc['messages'])}")
                return False
            
            # Verify message content
            print("\n  📝 Stored messages (Q&A pairs):")
            for i in range(0, len(conv_doc['messages']), 2):
                user_msg = conv_doc['messages'][i]
                asst_msg = conv_doc['messages'][i+1] if i+1 < len(conv_doc['messages']) else None
                print(f"    {i//2 + 1}. Q: {user_msg['content'][:50]}...")
                if asst_msg:
                    answer = asst_msg.get('data', {}).get('answer', 'N/A') if isinstance(asst_msg.get('data'), dict) else str(asst_msg.get('data', 'N/A'))
                    print(f"       A: {str(answer)[:50]}...")
            
            # Step 5: Simulate page refresh - fetch conversations
            print("\n5️⃣  Simulating page refresh - fetching conversations")
            
            get_convs_response = await client.get(
                f"{BASE_URL}/conversations",
                headers=headers
            )
            
            if get_convs_response.status_code != 200:
                print(f"✗ Failed to fetch conversations: {get_convs_response.text}")
                return False
            
            conversations = get_convs_response.json()
            print(f"✓ Fetched {len(conversations)} conversation(s)")
            
            # Find our test conversation
            test_conv = None
            for conv in conversations:
                if conv['id'] == conv_id:
                    test_conv = conv
                    break
            
            if not test_conv:
                print("✗ Test conversation not found in fetched list")
                return False
            
            print("✓ Test conversation found in list")
            
            # Step 6: Load full conversation with messages
            print("\n6️⃣  Loading full conversation (simulate clicking in sidebar)")
            
            get_conv_response = await client.get(
                f"{BASE_URL}/conversations/{conv_id}",
                headers=headers
            )
            
            if get_conv_response.status_code != 200:
                print(f"✗ Failed to load conversation: {get_conv_response.text}")
                return False
            
            full_conv = get_conv_response.json()
            print(f"✓ Full conversation loaded")
            print(f"  Title: {full_conv['title']}")
            print(f"  Mode: {full_conv['mode']}")
            print(f"  Messages: {len(full_conv['messages'])}")
            
            # Expect 2 messages per question (user + assistant)
            expected_message_count = len(test_questions) * 2
            
            if len(full_conv['messages']) != expected_message_count:
                print(f"✗ Expected {expected_message_count} messages ({len(test_questions)} Q&A pairs), got {len(full_conv['messages'])}")
                return False
            
            # Verify all messages are intact
            print("\n  📝 Retrieved messages (Q&A pairs):")
            for i in range(0, len(full_conv['messages']), 2):
                user_msg = full_conv['messages'][i]
                asst_msg = full_conv['messages'][i+1] if i+1 < len(full_conv['messages']) else None
                print(f"    {i//2 + 1}. Q: {user_msg.get('content', 'N/A')}")
                if asst_msg:
                    answer = asst_msg.get('data', {}).get('answer', 'N/A') if isinstance(asst_msg.get('data'), dict) else str(asst_msg.get('data', 'N/A'))
                    print(f"       A: {str(answer)[:50]}...")
            
            # Step 7: Clean up - delete test conversation
            print("\n7️⃣  Cleaning up - deleting test conversation")
            
            delete_response = await client.delete(
                f"{BASE_URL}/conversations/{conv_id}",
                headers=headers
            )
            
            if delete_response.status_code != 204:
                print(f"⚠ Failed to delete conversation: {delete_response.status_code}")
            else:
                print("✓ Test conversation deleted")
            
        except Exception as e:
            print(f"✗ Test failed with exception: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    # Final summary
    print("\n" + "=" * 70)
    print("Test Summary:")
    print("=" * 70)
    print("✓ PASS: Chat persistence working correctly!")
    print("✓ Conversations survive page refresh")
    print("✓ Messages are saved to MongoDB")
    print("✓ Conversations can be loaded from sidebar")
    print("✓ All messages are retrieved correctly")
    
    mongo_client.close()
    return True

if __name__ == "__main__":
    result = asyncio.run(test_e2e_persistence())
    sys.exit(0 if result else 1)
