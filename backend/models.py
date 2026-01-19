from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

class ScrapedProduct(BaseModel):
    source_site: str
    raw_title: str
    raw_price: str
    price: Optional[float]
    raw_specs: Optional[str] = None
    image_url: Optional[str] = None
    url: str
    scraped_at: datetime = Field(default_factory=datetime.utcnow)
    processed: bool = False

class Category(BaseModel):
    name: str
    parent_name: Optional[str] = None
    order_index: int = 0
    is_active: bool = True
    filterable_specs: List[str] = [] # e.g. ["ram", "cpu", "ssd"] for Laptops

class Product(BaseModel):
    master_title: str
    brand: str
    specs: Dict[str, Any] # {"ram": "8gb", "cpu": "i5..."}
    image_url: Optional[str]
    min_price: float
    max_price: float
    scraped_product_ids: List[str] # References to ScrapedProduct
    last_updated: datetime = Field(default_factory=datetime.utcnow)
    
    # CMS / Manual Control Fields
    is_manual: bool = False # Created manually, not scraped
    locked_fields: List[str] = [] # Fields edited by user, should not be auto-updated
    category: str = "general" # generalized category
    show_on_frontend: bool = True # Soft delete/hide

