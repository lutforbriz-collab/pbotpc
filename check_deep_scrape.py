import asyncio
from backend.database import db

async def main():
    await db.connect()
    
    # Check if any scraped product has the " Deep Scrape" signature (we added " | " separator)
    count = await db.db["scraped_products"].count_documents({
        "raw_specs": {"$regex": " \\| "}
    })
    
    print(f"Items with Deep Scraped Specs: {count}")
    
    if count > 0:
        item = await db.db["scraped_products"].find_one({"raw_specs": {"$regex": " \\| "}})
        print("\n[Sample Deep Specs]")
        print(item["raw_specs"][:500] + "...")
    else:
        print("❌ No deep scraped data found.")

    await db.close()

if __name__ == "__main__":
    asyncio.run(main())
