import asyncio
import datetime
from typing import List, Dict
from .base import BaseScraper
from .sites import SITES_CONFIG
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
import aiohttp
from fake_useragent import UserAgent

class ScraperEngine(BaseScraper):
    async def scrape(self) -> List[Dict]:
        items = []
        try:
            if self.config["type"] == "playwright":
                items = await self._scrape_playwright()
            else:
                items = await self._scrape_static()
        except Exception as e:
            print(f"Error scraping {self.name}: {e}")
        return items

    async def _scrape_static(self) -> List[Dict]:
        """Fast scraping for static sites using aiohttp + BeautifulSoup"""
        ua = UserAgent()
        headers = {'User-Agent': ua.random}
        items = []
        
        async with aiohttp.ClientSession() as session:
            # Phase 1: Listing Page
            async with session.get(self.url, headers=headers, timeout=30) as response:
                if response.status != 200:
                    print(f"Failed {self.name}: Status {response.status}")
                    return []
                html = await response.text()
                
            soup = BeautifulSoup(html, 'html.parser')
            products = soup.select(self.config["selector"])
            
            for p in products:
                try:
                    # Title
                    title_el = p.select_one(self.config["title"])
                    title = title_el.get_text(strip=True) if title_el else "No Title"
                    
                    # Price
                    price_el = p.select_one(self.config["price"])
                    price_str = price_el.get_text(strip=True) if price_el else None
                    
                    # Link
                    url = title_el['href'] if title_el and title_el.has_attr('href') else self.url
                    
                    # Image
                    img_el = p.select_one(self.config["image"])
                    img_src = img_el['src'] if img_el else None
                    
                    # Specs (Summary)
                    specs = "N/A"
                    if self.config.get("specs"):
                        specs_el = p.select(self.config["specs"])
                        if specs_el:
                             specs = ", ".join([s.get_text(strip=True) for s in specs_el])

                    if price_str:
                        items.append({
                            "source_site": self.name,
                            "raw_title": title,
                            "raw_price": price_str,
                            "price": self.normalize_price(price_str),
                            "raw_specs": specs,
                            "image_url": img_src,
                            "url": url,
                            "scraped_at": datetime.datetime.utcnow()
                        })
                except Exception as e:
                    continue

            # Phase 2: Deep Scrape (PDP)
            if self.config.get("pdp_specs") and items:
                print(f"[{self.name}] Deep Scraping {len(items)} items...")
                tasks = [self._fetch_pdp(session, item, headers) for item in items]
                await asyncio.gather(*tasks)

        return items

    async def _fetch_pdp(self, session, item, headers):
        """Fetch and parse PDP specs in-place"""
        try:
            async with session.get(item["url"], headers=headers, timeout=20) as response:
                if response.status == 200:
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    spec_table = soup.select_one(self.config["pdp_specs"])
                    if spec_table:
                        # Extract all rows
                        rows = spec_table.find_all("tr")
                        full_specs = []
                        for row in rows:
                            cols = row.find_all("td")
                            if len(cols) >= 2:
                                key = cols[0].get_text(strip=True)
                                val = cols[1].get_text(strip=True)
                                full_specs.append(f"{key}: {val}")
                        
                        if full_specs:
                            # Append High-Fidelity Specs to raw_specs
                            item["raw_specs"] += " | " + " | ".join(full_specs)
        except Exception as e:
            pass # Fail silently on PDP fetch, keep listing data

    async def _scrape_playwright(self) -> List[Dict]:
        """Robust scraping for dynamic sites using Playwright"""
        items = []
        async with async_playwright() as p:
            # Stealth args
            browser = await p.chromium.launch(
                headless=True, # Can switch to False if needed for debugging
                args=['--disable-blink-features=AutomationControlled']
            )
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                viewport={"width": 1920, "height": 1080}
            )
            # stealth script
            await context.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            page = await context.new_page()
            try:
                await page.goto(self.url, timeout=60000, wait_until='domcontentloaded')
                
                # Handle Infinite Scroll (EIT)
                if "EIT" in self.name:
                    for _ in range(5):
                        await page.mouse.wheel(0, 1000)
                        await page.wait_for_timeout(1000)
                
                # Wait for selector
                try:
                    await page.wait_for_selector(self.config["selector"], timeout=10000)
                except:
                    pass

                elements = await page.query_selector_all(self.config["selector"])
                
                for p in elements:
                    try:
                        title_el = await p.query_selector(self.config["title"])
                        price_el = await p.query_selector(self.config["price"])
                        
                        title = await title_el.inner_text() if title_el else "No Title"
                        price_str = await price_el.inner_text() if price_el else None
                        
                        # Link
                        url = await title_el.get_attribute('href') if title_el else self.url
                        if url and not url.startswith('http'):
                            # Handle relative URLs
                            base = "/".join(self.url.split("/")[:3])
                            url = base + url

                        # Image
                        img_el = await p.query_selector(self.config["image"])
                        img_src = await img_el.get_attribute('src') if img_el else None
                        
                        # Specs
                        specs = "N/A"
                        if self.config["specs"]:
                            sp_els = await p.query_selector_all(self.config["specs"])
                            specs_list = [await s.inner_text() for s in sp_els]
                            if specs_list:
                                specs = ", ".join(specs_list)

                        if price_str:
                             items.append({
                                "source_site": self.name,
                                "raw_title": title,
                                "raw_price": price_str,
                                "price": self.normalize_price(price_str),
                                "raw_specs": specs,
                                "image_url": img_src,
                                "url": url,
                                "scraped_at": datetime.datetime.utcnow()
                            })
                    except:
                        continue
            finally:
                await context.close()
                await browser.close()
        return items

async def run_all_scrapers():
    from backend.database import db
    await db.connect()
    
    tasks = []
    print("Dispatching scrapers...")
    for config in SITES_CONFIG:
        scraper = ScraperEngine(config)
        tasks.append(scraper.scrape())
    
    results = await asyncio.gather(*tasks)
    flat_results = [item for sublist in results for item in sublist]
    print(f"Total Scraped Items: {len(flat_results)}")
    
    # Save to DB (Graceful Degradation)
    if flat_results:
        try:
            collection = db.db["scraped_products"]
            count = 0
            for item in flat_results:
                await collection.replace_one(
                    {"url": item["url"]}, 
                    item, 
                    upsert=True
                )
                count += 1
            print(f"Saved/Updated {count} documents in MongoDB.")
        except Exception as e:
            print(f"⚠️ Warning: Database unavailable. Skipping save. ({e})")

    return flat_results
