# Configuration for all 19 verified sites
SITES_CONFIG = [
    # Tier 1: Major Retailers
    {
        "name": "Star Tech",
        "url": "https://www.startech.com.bd/laptop-notebook/laptop",
        "type": "static", # fast
        "selector": ".p-item",
        "title": ".p-item-name a",
        "price": ".p-item-price span",
        "image": ".p-item-img img",
        "specs": ".short-description li",
        "pdp_specs": "table.data-table" # Detailed specs table
    },
    {
        "name": "Ryans",
        "url": "https://www.ryans.com/category/laptop-all-laptop",
        "type": "playwright", # needs stealth
        "selector": ".category-single-product",
        "title": ".product-name a",
        "price": ".pr-text",
        "image": ".card-img-top img", 
        "specs": "p.card-text"
    },
    {
        "name": "Computer Village",
        "url": "https://www.computervillage.com.bd/laptop-notebook",
        "type": "playwright", # needs link scanning logic
        "selector": ".product-layout",
        "title": "h4 a", # logic fallback required
        "price": ".price",
        "image": ".image img",
        "specs": ".description"
    },
    {
        "name": "UCC",
        "url": "https://www.ucc.com.bd/laptops",
        "type": "static",
        "selector": ".product-layout",
        "title": ".name a",
        "price": ".price-normal",
        "image": ".image img",
        "specs": ".description"
    },
    {
        "name": "Global Brand",
        "url": "https://www.globalbrand.com.bd/laptop",
        "type": "static",
        "selector": ".product-layout",
        "title": ".name a",
        "price": ".price",
        "image": ".image img",
        "specs": ".description"
    },

    # Tier 2: Specialized
    {
        "name": "Apple Gadgets",
        "url": "https://www.applegadgetsbd.com/category/laptop-and-desktop",
        "type": "playwright",
        "selector": "article.border.rounded-3xl",
        "title": "p.line-clamp-2",
        "price": "span.text-gray-900.font-semibold",
        "image": "img",
        "specs": "p.text-xs"
    },
    {
        "name": "EIT",
        "url": "https://www.eit.com.bd/laptop",
        "type": "playwright", # infinite scroll
        "selector": ".product-card",
        "title": ".product-title a",
        "price": ".product-price",
        "image": ".product-card-img img",
        "specs": ".short-desc"
    },
    {
        "name": "Sumash Tech",
        "url": "https://www.sumashtech.com/category/laptop",
        "type": "static",
        "selector": ".product-thumb",
        "title": "h4 a",
        "price": ".price",
        "image": ".image img",
        "specs": ".description"
    },
    {
        "name": "Pickaboo",
        "url": "https://www.pickaboo.com/product/laptop-notebook",
        "type": "playwright",
        "selector": ".product-item", 
        "title": ".product-item-name a",
        "price": ".price",
        "image": ".product-image-photo",
        "specs": "" 
    },
    {
        "name": "Dazzle",
        "url": "https://dazzle.com.bd/categories/laptop",
        "type": "playwright",
        "selector": ".product-card", # need to check exact class
        "title": "h3",
        "price": ".price",
        "image": "img",
        "specs": ""
    },
    {
        "name": "PQS",
        "url": "https://www.pqs.com.bd/laptop",
        "type": "static",
        "selector": ".product-layout",
        "title": ".name a",
        "price": ".price",
        "image": ".image img",
        "specs": ".description"
    },
    {
        "name": "SmartBD",
        "url": "https://smartbd.com/product-category/laptop/",
        "type": "static",
        "selector": ".product-type-simple",
        "title": ".woocommerce-loop-product__title",
        "price": ".woocommerce-Price-amount",
        "image": ".attachment-woocommerce_thumbnail",
        "specs": ""
    },
    {
        "name": "Eerna",
        "url": "https://eerna.com.bd/laptop",
        "type": "static",
        "selector": ".product-layout",
        "title": ".name a",
        "price": ".price",
        "image": ".image img",
        "specs": ".description"
    },

    # Tier 3: Others
    {
        "name": "Computer Zone",
        "url": "https://computerzone.com.bd/product-category/used-laptop/",
        "type": "static",
        "selector": ".product-type-simple",
        "title": ".woocommerce-loop-product__title",
        "price": ".woocommerce-Price-amount",
        "image": "img",
        "specs": ""
    },
    {
        "name": "Computer Source",
        "url": "https://computersource.com.bd/laptop",
        "type": "static",
        "selector": ".product-layout",
        "title": "h4 a",
        "price": ".price",
        "image": ".image img",
        "specs": ".caption p"
    },
    {
        "name": "Four Star IT",
        "url": "https://fourstarit.com.bd/laptop-bangladesh",
        "type": "static",
        "selector": ".product-layout",
        "title": "h4 a",
        "price": ".price",
        "image": ".image img",
        "specs": ".caption p"
    },
    {
        "name": "Potaka IT",
        "url": "https://potakait.com/laptops",
        "type": "static",
        "selector": ".product-layout",
        "title": "h4 a",
        "price": ".price",
        "image": ".image img",
        "specs": ".caption p"
    },
    {
        "name": "Binary Logic",
        "url": "https://www.binarylogic.com.bd/laptop",
        "type": "static",
        "selector": ".product-layout",
        "title": ".name a",
        "price": ".price",
        "image": ".image img",
        "specs": ".description"
    },
    {
        "name": "Monarch IT",
        "url": "https://www.monarchit.com.bd/laptop",
        "type": "static",
        "selector": ".product-layout",
        "title": ".name a",
        "price": ".price",
        "image": ".image img",
        "specs": ".description"
    }
]
