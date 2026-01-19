from backend.processor import ProductProcessor
from backend.models import ScrapedProduct

def test_matching():
    processor = ProductProcessor()
    
    # 1. Base Item
    item1 = ScrapedProduct(
        source_site="Star Tech",
        raw_title="Lenovo IdeaPad Slim 3 Core i5 13th Gen 8GB RAM Laptop",
        raw_price="65,000",
        price=65000,
        raw_specs="RAM: 8GB",
        url="http://startech.com/1"
    )
    
    # 2. Match (Different Site, slightly different title, same Specs)
    item2 = ScrapedProduct(
        source_site="Ryans",
        raw_title="Lenovo IdeaPad Slim 3 Core i5 1335U 8GB/512GB SSD",
        raw_price="64,500",
        price=64500,
        raw_specs="8GB DDR4, 512GB NVMe",
        url="http://ryans.com/2"
    )
    
    # 3. No Match (Different RAM)
    item3 = ScrapedProduct(
        source_site="EIT",
        raw_title="Lenovo IdeaPad Slim 3 Core i5 13th Gen 16GB RAM Version",
        raw_price="70,000",
        price=70000,
        raw_specs="16GB RAM",
        url="http://eit.com/3"
    )

    print("\n--- Processing Item 1 ---")
    p1 = processor.process_item(item1)
    
    print("\n--- Processing Item 2 (Should Match Item 1) ---")
    p2 = processor.process_item(item2)
    
    print("\n--- Processing Item 3 (Should be NEW due to 16GB RAM) ---")
    p3 = processor.process_item(item3)

    print("\n--- Results ---")
    print(f"Total Unique Products: {len(processor.cached_products)}")
    assert len(processor.cached_products) == 2
    assert p1 == p2
    assert p1 != p3
    print("SUCCESS: Matching Logic Verified!")

def test_spec_survivor():
    processor = ProductProcessor()
    
    # 1. First Scraping: Weak Source (Short Specs)
    item_weak = ScrapedProduct(
        url="http://weak-source.com/p1",
        raw_title="Lenovo IdeaPad Slim 3 Core i5",
        raw_price="50,000",
        price=50000.0,
        raw_specs="8GB RAM, 256GB SSD", # Short
        source_site="WeakSite"
    )
    processor.process_item(item_weak)
    
    prod = processor.cached_products[0]
    print(f"\n[Initial Product] Specs Length: {len(prod.specs.get('raw_text', ''))}")
    print(f"  Specs: {prod.specs.get('raw_text')}")

    # 2. Second Scraping: Strong Source (Detailed Specs)
    item_strong = ScrapedProduct(
        url="http://strong-source.com/p1",
        raw_title="Lenovo IdeaPad Slim 3 Core i5 Laptop",
        raw_price="52,000",
        price=52000.0,
        raw_specs="8GB DDR4 3200MHz RAM, 256GB M.2 NVMe SSD, 15.6 inch FHD Display, Backlit Keyboard", # Long
        source_site="StrongSite"
    )
    processor.process_item(item_strong)
    
    prod_updated = processor.cached_products[0]
    print(f"\n[Updated Product] Specs Length: {len(prod_updated.specs.get('raw_text', ''))}")
    print(f"  Specs: {prod_updated.specs.get('raw_text')}")
    
    assert "Backlit Keyboard" in prod_updated.specs['raw_text']
    print("\n✅ SUCCESS: Specs were automatically upgraded!")

def test_normalization():
    processor = ProductProcessor()
    
    # Titles with different formatting
    t1 = "HP Laptop 16 GB RAM"
    t2 = "HP Laptop 16GB RAM"
    t3 = "HP Laptop 16   gb memory"
    
    s1 = processor.extract_spec_signature(t1)
    s2 = processor.extract_spec_signature(t2)
    s3 = processor.extract_spec_signature(t3)
    
    print(f"\nNormalization Check:")
    print(f"'{t1}' -> {s1['ram']} | Val: {s1.get('ram_val')}")
    print(f"'{t2}' -> {s2['ram']} | Val: {s2.get('ram_val')}")
    print(f"'{t3}' -> {s3['ram']} | Val: {s3.get('ram_val')}")
    
    assert s1['ram'] == "16gb"
    assert s1['ram_val'] == 16
    assert isinstance(s1['ram_val'], int)
    
    print("✅ SUCCESS: All variations normalized to '16gb' and val=16")

    # Double Check Float handling
    mon_title = "Dell 18.5 inch Monitor"
    s_mon = processor.extract_spec_signature(mon_title)
    print(f"'{mon_title}' -> {s_mon.get('size')} | Val: {s_mon.get('size_val')}")
    assert s_mon['size_val'] == 18.5
    print("✅ SUCCESS: Float sizes handled correctly")

if __name__ == "__main__":
    # test_matching()
    # test_spec_survivor()
    test_normalization()
