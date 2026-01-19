from fastapi import FastAPI, BackgroundTasks, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, List
from .database import db
from .models import Product
from .scraper.engine import run_all_scrapers
from .processor import ProductProcessor

app = FastAPI(title="Laptop Price Tracker API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_db_client():
    await db.connect()

@app.on_event("shutdown")
async def shutdown_db_client():
    await db.close()

@app.get("/")
def read_root():
    return {"status": "ok", "service": "Laptop Price Tracker API"}

# --- 1. PUBLIC SEARCH API ---
@app.get("/api/products/search")
async def search_products(
    q: Optional[str] = None,
    category: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    limit: int = 50
):
    """
    Search Golden Records.
    """
    query = {}
    
    # Text Search (Basic Regex for now, MongoDB Search Index is better for prod)
    if q:
        query["master_title"] = {"$regex": q, "$options": "i"}
        
    if category and category != "all":
        # Note: We need to store category in Product model (we added it recently)
        query["category"] = category
        
    if min_price or max_price:
        query["min_price"] = {}
        if min_price: query["min_price"]["$gte"] = min_price
        if max_price: query["min_price"]["$lte"] = max_price

    products = await db.db["products"].find(query).limit(limit).to_list(length=limit)
    return products

# --- 2. ADMIN: TRIGGER SCRAPE ---
async def background_scrape_task():
    print("🚀 Background Scrape Started...")
    scraped_data = await run_all_scrapers()
    
    # Save Raw
    if scraped_data:
        # (Assuming engine saves raw, but let's re-save or just process)
        # Process into Golden Records
        processor = ProductProcessor()
        # Load existing golden records to cache (naive approach)
        # For prod, processor should query DB, but let's stick to current verification flow
        # In real interaction: processor needs to Fetch All Products first
        existing_products = await db.db["products"].find().to_list(length=10000)
        # Convert dicts back to models
        processor.cached_products = [Product(**p) for p in existing_products]
        
        from .models import ScrapedProduct
        count = 0
        for item_dict in scraped_data:
            try:
                item = ScrapedProduct(**item_dict)
                processor.process_item(item)
                count += 1
            except:
                pass
        
        # Save Updates to DB
        for prod in processor.cached_products:
            # Upsert by master_title or some unique ID? 
            # Ideally use a UUID, but for now master_title + specs signature
            await db.db["products"].replace_one(
                {"master_title": prod.master_title},
                prod.dict(),
                upsert=True
            )
        print(f"✅ Background Scrape Complete. Processed {count} items.")

@app.post("/api/admin/scrape")
async def trigger_scrape(background_tasks: BackgroundTasks):
    background_tasks.add_task(background_scrape_task)
    return {"status": "accepted", "message": "Scraping started in background"}

# --- 3. CMS: MANUAL EDIT ---
@app.put("/api/products/{title}")
async def update_product_manual(title: str, update_data: dict):
    """
    Manually update a product. 
    Any field sent here will be LOCKED from future scraper updates.
    """
    existing = await db.db["products"].find_one({"master_title": title})
    if not existing:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Logic: Update fields AND add them to 'locked_fields'
    current_locks = set(existing.get("locked_fields", []))
    
    for key, value in update_data.items():
        if key in ["locked_fields", "scraped_product_ids"]: continue # Don't allow manual lock edits directly
        
        existing[key] = value
        current_locks.add(key)
        
    existing["locked_fields"] = list(current_locks)
    existing["is_manual"] = True
    existing["last_updated"] = datetime.utcnow()
    
    await db.db["products"].replace_one({"master_title": title}, existing)
    return {"status": "updated", "locked_fields": list(current_locks)}
