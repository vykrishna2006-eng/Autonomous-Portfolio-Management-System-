"""
Test MongoDB Atlas connection with proper TLS configuration.
"""
import certifi
from pymongo import MongoClient
from motor.motor_asyncio import AsyncIOMotorClient
import asyncio

# Your MongoDB URI
MONGODB_URI = "mongodb+srv://vykrishna2006_db_user:I3o3k8jTAJjoFUI5@yubiwealth.sc3uvlt.mongodb.net/?retryWrites=true&w=majority"

print("=" * 60)
print("Testing MongoDB Atlas Connection")
print("=" * 60)
print()

# Test 1: Synchronous connection
print("Test 1: Synchronous PyMongo Connection")
print("-" * 60)
try:
    client = MongoClient(
        MONGODB_URI,
        tls=True,
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=15000,
    )
    
    # Test connection
    client.admin.command('ping')
    print("✅ SUCCESS: Connected to MongoDB Atlas")
    print(f"   Server Info: {client.server_info()['version']}")
    
    # List databases
    dbs = client.list_database_names()
    print(f"   Databases: {dbs}")
    
    client.close()
    
except Exception as e:
    print(f"❌ FAILED: {e}")
    print(f"   Error Type: {type(e).__name__}")

print()

# Test 2: Async connection (what FastAPI uses)
print("Test 2: Async Motor Connection")
print("-" * 60)

async def test_async_connection():
    try:
        client = AsyncIOMotorClient(
            MONGODB_URI,
            tls=True,
            tlsCAFile=certifi.where(),
            serverSelectionTimeoutMS=15000,
            connectTimeoutMS=20000,
        )
        
        # Test connection
        await client.admin.command('ping')
        print("✅ SUCCESS: Connected to MongoDB Atlas (async)")
        
        # List databases
        dbs = await client.list_database_names()
        print(f"   Databases: {dbs}")
        
        client.close()
        
    except Exception as e:
        print(f"❌ FAILED: {e}")
        print(f"   Error Type: {type(e).__name__}")

asyncio.run(test_async_connection())

print()
print("=" * 60)
print("Connection tests complete")
print("=" * 60)
