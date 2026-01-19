from backend.database import db
from backend.models import Category
import asyncio

CATEGORIES = [
    {
        "name": "Laptop",
        "subs": ["All Laptop", "Gaming Laptop", "Premium Ultrabook", "Laptop Bag", "Laptop Accessories"],
        "filters": ["ram", "cpu", "ssd"]
    },
    {
        "name": "Desktop",
        "subs": ["Star PC", "Gaming PC", "Brand PC", "All-in-One PC", "Portable Mini PC", "Apple Mac"],
        "filters": ["ram", "cpu", "ssd"]
    },
    {
        "name": "Component",
        "subs": ["Processor", "Motherboard", "Graphics Card", "RAM", "Power Supply", "HDD", "SSD", "Casing", "Cooler"],
        "filters": ["capacity"]
    },
    {
        "name": "Monitor",
        "subs": ["Gaming Monitor", "4K Monitor", "Curved Monitor", "Touch Monitor"],
        "filters": ["size", "hz"]
    },
    {
        "name": "Accessories",
        "subs": ["Keyboard", "Mouse", "Headphone", "Speaker", "Webcam", "Pen Drive", "UPS"],
        "filters": []
    }
]

async def seed():
    print("[INFO] Connecting to MongoDB...")
    await db.connect()
    
    # Clear existing to avoid duplicates during dev
    await db.db["categories"].delete_many({})
    
    print("[INFO] Seeding Categories...")
    order = 0
    for cat in CATEGORIES:
        # Parent
        p = Category(
            name=cat["name"], 
            order_index=order, 
            is_active=True,
            filterable_specs=cat.get("filters", [])
        )
        await db.db["categories"].insert_one(p.dict())
        order += 1
        
        # Children
        for sub in cat["subs"]:
            s = Category(
                name=sub, 
                parent_name=cat["name"], 
                order_index=order, 
                is_active=True,
                filterable_specs=cat.get("filters", []) # Inherit filters? Optional.
            )
            await db.db["categories"].insert_one(s.dict())
            order += 1
            
    print("[SUCCESS] Seeding Complete!")
    await db.close()

if __name__ == "__main__":
    asyncio.run(seed())
