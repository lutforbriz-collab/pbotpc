from abc import ABC, abstractmethod
from typing import List, Dict, Optional
import datetime

class BaseScraper(ABC):
    def __init__(self, config: Dict):
        self.config = config
        self.name = config.get("name", "Unknown")
        self.url = config.get("url", "")
        
    @abstractmethod
    async def scrape(self) -> List[Dict]:
        """
        Scrape the site and return a list of product dictionaries.
        Each dict should contain:
        - raw_title
        - raw_price (extracted string)
        - raw_specs (optional)
        - image_url (optional)
        - product_url
        - source (self.name)
        - scraped_at (datetime)
        """
        pass

    def normalize_price(self, price_str: str) -> Optional[float]:
        """
        Robust price extraction using Regex.
        Handles: '52,000৳', 'Tk 50000', '50.5k', etc.
        """
        if not price_str:
            return None
        
        # Remove commas
        clean = price_str.replace(",", "")
        
        # Extract first number found (float or int)
        import re
        match = re.search(r'(\d+(\.\d+)?)', clean)
        
        if match:
            try:
                val = float(match.group(1))
                return val
            except:
                pass
        return None
