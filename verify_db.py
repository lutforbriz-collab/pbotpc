import asyncio
from backend.database import db
from backend.models import Product

async def main():
    print("--- DATABASE VERIFICATION ---")
    
    # 1. Connect
    try:
        await db.connect()
        print("[OK] Connection established.")
    except Exception as e:
        print(f"[FAIL] Connection failed: {e}")
        return

    # 2. Insert Test Record
    test_product = Product(
        master_title="Test Product - Lenovo Legion 5",
        brand="Lenovo",
        image_url="https://example.com/image.jpg",
        specs={"ram": "16gb", "cpu": "ryzen 7"},
        scraped_product_ids=[],
        min_price=100000.0,
        max_price=120000.0,
        is_manual=True,
        category="laptop"
    )
    
    try:
        result = await db.db["products"].insert_one(test_product.dict())
        print(f"[OK] Inserted test record with ID: {result.inserted_id}")
    except Exception as e:
        print(f"[FAIL] Insert failed: {e}")

    # 3. Read Test Record
    try:
        saved_product = await db.db["products"].find_one({"master_title": "Test Product - Lenovo Legion 5"})
        if saved_product:
            print(f"[OK] Retrieved record: {saved_product['master_title']}")
            print(f"   Category: {saved_product.get('category')}")
        else:
            print("[FAIL] Record not found after insert.")
    except Exception as e:
        print(f"[FAIL] Read failed: {e}")

    # 4. Cleanup (Optional, but good for repetitive testing)
    # await db.db["products"].delete_one({"_id": result.inserted_id})
    # print("[OK] Cleaned up test record.")

    await db.close()

if __name__ == "__main__":
    asyncio.run(main())
