import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

load_dotenv("backend/.env")
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")

async def check():
    print(f"Testing connection to: {MONGO_URL}")
    try:
        client = AsyncIOMotorClient(MONGO_URL, serverSelectionTimeoutMS=2000)
        await client.server_info()
        print("✅ MongoDB is RUNNING!")
        return True
    except Exception as e:
        print(f"❌ MongoDB is NOT running. ({e})")
        return False

if __name__ == "__main__":
    asyncio.run(check())
