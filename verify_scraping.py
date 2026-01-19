import asyncio
from playwright.async_api import async_playwright
import sys

# Set output to handle utf-8 (for currency symbols)
sys.stdout.reconfigure(encoding='utf-8')

# Targets to test
# Targets to test
TARGETS = [
    {
        "name": "Star Tech (Control)",
        "url": "https://www.startech.com.bd/laptop-notebook/laptop",
        "selector": ".p-item",
        "title_selector": ".p-item-name a",
        "price_selector": ".p-item-price span",
        "image_selector": ".p-item-img img",
        "specs_selector": ".short-description li" # List of specs
    },
    # {
    #     "name": "Ryans (Cloudflare Check)",
    #     "url": "https://www.ryans.com/category/laptop-all-laptop",
    #     "selector": ".category-single-product",
    #     "title_selector": ".product-name a",
    #     "price_selector": ".pr-text",
    #     "image_selector": ".card-img-top img, img",
    #     "specs_selector": "p.card-text" 
    # },
    # {
    #     "name": "EIT (Infinite Scroll Check)",
    #     "url": "https://www.eit.com.bd/laptop",
    #     "selector": ".product-card",
    #     "title_selector": ".product-title a",
    #     "price_selector": ".product-price",
    #     "image_selector": ".product-card-img img, img", 
    #     "specs_selector": ".short-desc" # May not exist on grid
    # },
    # {
    #     "name": "Apple Gadgets",
    #     "url": "https://www.applegadgetsbd.com/category/laptop-and-desktop",
    #     "selector": "article.border.rounded-3xl",
    #     "title_selector": "p.line-clamp-2",
    #     "price_selector": "span.text-gray-900.font-semibold",
    #     "image_selector": "img",
    #     "specs_selector": "p.text-xs" # Approx for specs
    # },
    # {
    #     "name": "Computer Village",
    #     "url": "https://www.computervillage.com.bd/laptop-notebook",
    #     "selector": ".product-layout",
    #     "title_selector": "h4 a", 
    #     "price_selector": ".price",
    #     "image_selector": ".image img",
    #     "specs_selector": ".description" 
    # }
]

from backend.scraper.engine import run_all_scrapers
from backend.processor import ProductProcessor

async def main():
    print("--- 1. SCRAPING PHASE ---")
    # Verify just the static scrapers for speed (Star Tech, UCC, etc) + Playwright
    # We will use the proper engine which handles everything
    scraped_items = await run_all_scrapers()
    
    # Convert Dicts to ScrapedProduct models
    from backend.models import ScrapedProduct
    
    if scraped_items:
        print("\n[VERIFICATION] First Scraped Item Specs Snippet:")
        print(scraped_items[0].get("raw_specs", "N/A")[:500] + "...")

    print("\n--- 2. PROCESSING PHASE (AI Matching) ---")
    processor = ProductProcessor()
    
    scraped_models = []
    for item in scraped_items:
        try:
            # Quick fixing key mismatch if any
            model = ScrapedProduct(**item)
            scraped_models.append(model)
        except Exception as e:
            pass # skip bad data

    for item in scraped_models:
        processor.process_item(item)
        
    print(f"\n--- 3. FINAL RESULTS ---")
    golden_records = processor.cached_products
    print(f"Scraped Items: {len(scraped_models)}")
    print(f"Unique Golden Records: {len(golden_records)}")
    
    # SAVE TO REAL DB
    from backend.database import db
    print("\n--- 4. SAVING TO MONGODB ---")
    await db.connect()
    # Clear for test purity (optional? better not clear if user has data, but for verification it's cleaner)
    # await db.db["products"].delete_many({}) 
    
    count = 0
    for prod in golden_records:
        # Upsert based on master_title
        await db.db["products"].replace_one(
            {"master_title": prod.master_title},
            prod.dict(),
            upsert=True
        )
        count += 1
    print(f"✅ Saved/Updated {count} products to local MongoDB.")
    await db.close()

    print("\n[Sample Golden Records]")
    for i, prod in enumerate(golden_records[:5]):
        print(f"{i+1}. {prod.master_title}")
        print(f"   Matches: {len(prod.scraped_product_ids)} sources")
        print(f"   Price Range: {prod.min_price} - {prod.max_price}")
        print(f"   Specs: {prod.specs}")
        print("-------------------------------")

if __name__ == "__main__":
    asyncio.run(main())
