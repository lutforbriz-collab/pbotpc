import asyncio
import sys
import os

# Add backend to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.scraper.engine import run_all_scrapers

async def main():
    print("Starting Scraper Engine Verification...")
    results = await run_all_scrapers()
    
    print(f"\n--- Validation Report ---")
    print(f"Total Items Scraped: {len(results)}")
    
    # Check coverage
    sources = {}
    for item in results:
        site = item['source_site']
        sources[site] = sources.get(site, 0) + 1
        
    print("\nItems per Source:")
    for site, count in sources.items():
        print(f"  {site}: {count} items")
        
    print("\nSample Item:")
    if results:
        print(results[0])

if __name__ == "__main__":
    # Fix Unicode output for Windows console
    sys.stdout.reconfigure(encoding='utf-8')
    # Do NOT force WindowsSelectorEventLoopPolicy for Playwright on Windows
    # async_playwright handles the loop requirements automatically or expects Proactor (default)
    asyncio.run(main())
