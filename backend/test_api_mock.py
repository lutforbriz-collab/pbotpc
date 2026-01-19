from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock, MagicMock
import pytest
from backend.main import app
from backend.models import Product

# Mock DB before client starts
with patch("backend.database.db.client", new_callable=AsyncMock) as mock_db_client:
    client = TestClient(app)

def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

@patch("backend.main.db.db")
def test_search_api(mock_db):
    # Mock Cursor Behavior
    # 1. to_list() is async and returns the data
    async def mock_to_list(length=None):
        return [{
            "master_title": "Test Laptop",
            "brand": "Lenovo",
            "specs": {"ram": "8gb"},
            "min_price": 50000,
            "max_price": 50000,
            "scraped_product_ids": [],
            "image_url": "http://img.com", 
            "category": "laptop",
            "is_manual": False,
            "locked_fields": []
        }]

    # 2. limit() returns the cursor itself (chainable)
    mock_cursor = MagicMock()
    mock_cursor.to_list = AsyncMock(side_effect=mock_to_list)
    mock_cursor.limit.return_value = mock_cursor

    # 3. find() returns the cursor
    mock_db.__getitem__.return_value.find.return_value = mock_cursor

    response = client.get("/api/products/search?q=Test")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["master_title"] == "Test Laptop"
    print("\n✅ Search API verified")

@patch("backend.main.run_all_scrapers")
@patch("backend.main.db.db") 
def test_trigger_scrape(mock_db, mock_run_scrapers):
    # Mock Scraper Return (Async)
    mock_run_scrapers.return_value = [
        {"url": "u1", "raw_title": "T1", "raw_price": "100", "source_site": "S1"}
    ]
    
    # Mock DB replace_one (async)
    mock_db.__getitem__.return_value.replace_one = AsyncMock()
    # Mock find() for existing products during scrape (returns empty list)
    mock_cursor = AsyncMock()
    mock_cursor.to_list.return_value = []
    mock_db.__getitem__.return_value.find.return_value = mock_cursor

    response = client.post("/api/admin/scrape")
    assert response.status_code == 200
    assert "started" in response.json()["message"]
    print("\n✅ Scrape Trigger API verified")

if __name__ == "__main__":
    # Manually run tests since pytest might not be installed in env
    try:
        test_read_main()
        # Note: mocking 'db' globally is tricky without pytest fixtures
        # We will use simplified manual calls if pytest fails
        print("Basic Health Check Passed.")
    except Exception as e:
        print(f"Test Failed: {e}")
