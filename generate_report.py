import asyncio
from backend.database import db
import json
from datetime import datetime

# Custom encoder not needed for basic types, but kept just in case
class DateTimeEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, datetime):
            return o.isoformat()
        return super().default(o)

# HTML Template with __PLACEHOLDERS__ to avoid f-string/format conflicts
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Scraped Data Report</title>
    <!-- DataTables CSS -->
    <link rel="stylesheet" type="text/css" href="https://cdn.datatables.net/1.13.7/css/jquery.dataTables.min.css">
    <link rel="stylesheet" type="text/css" href="https://cdn.datatables.net/buttons/2.4.2/css/buttons.dataTables.min.css">
    
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; padding: 20px; background: #f0f2f5; }
        .container { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { margin-top: 0; color: #333; }
        
        /* Excel-like Grid Styling */
        table.dataTable { border-collapse: collapse; width: 100%; }
        table.dataTable th { background-color: #f8f9fa; border-bottom: 2px solid #dee2e6; color: #495057; font-weight: 600; }
        table.dataTable td { border-bottom: 1px solid #eff2f5; font-size: 14px; color: #212529; }
        table.dataTable tr:hover td { background-color: #f1f3f5; }
        
        .badge { padding: 4px 8px; border-radius: 4px; font-size: 12px; font-weight: bold; }
        .badge-startech { background: #ffebee; color: #c62828; }
        .badge-ryans { background: #e3f2fd; color: #1565c0; }
        
        .price { font-family: 'Consolas', monospace; font-weight: bold; color: #2e7d32; }
        
        .specs-cell { font-size: 12px; color: #666; max-width: 400px; white-space: normal; }
        b { color: #000; }
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 Scraped Products Dump</h1>
        <p>Generated on: __DATE__ | Total Items: __COUNT__</p>
        
        <table id="productsTable" class="display" style="width:100%">
            <thead>
                <tr>
                    <th>Source</th>
                    <th>Image</th>
                    <th>Title</th>
                    <th>Price</th>
                    <th>Deep Specs (Raw)</th>
                    <th>Link</th>
                </tr>
            </thead>
            <tbody>
                __ROWS__
            </tbody>
        </table>
    </div>

    <!-- jQuery & DataTables JS -->
    <script src="https://code.jquery.com/jquery-3.7.0.js"></script>
    <script src="https://cdn.datatables.net/1.13.7/js/jquery.dataTables.min.js"></script>
    <script src="https://cdn.datatables.net/buttons/2.4.2/js/dataTables.buttons.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js"></script>
    <script src="https://cdn.datatables.net/buttons/2.4.2/js/buttons.html5.min.js"></script>

    <script>
        $(document).ready(function() {
            var table = $('#productsTable').DataTable({
                dom: 'Bfrtip',
                buttons: [
                    'copyHtml5',
                    'excelHtml5',
                    'csvHtml5'
                ],
                pageLength: 25,
                order: [[3, 'desc']]
            });
        });
    </script>
</body>
</html>
"""

async def main():
    print("Fetching data from MongoDB...")
    await db.connect()
    
    # Get all scraped products
    cursor = db.db["scraped_products"].find({})
    items = await cursor.to_list(length=None)
    
    rows = []
    for item in items:
        # Format Source Badge
        source = item.get('source_site', 'Unknown')
        source_class = "badge-startech" if "Star" in source else "badge-ryans"
        source_html = f'<span class="badge {source_class}">{source}</span>'
        
        # Format Image
        img_url = item.get('image_url') or 'https://via.placeholder.com/50'
        img_html = f'<img src="{img_url}" height="50" style="border-radius:4px;">'
        
        # Format Specs (Highlight key parts)
        specs = item.get('raw_specs', '') or ''
        # Replace | with <br/> and bullet
        specs_html = specs.replace(' | ', '<br/><b>&bull;</b> ')
        
        row = f"""
        <tr>
            <td>{source_html}</td>
            <td>{img_html}</td>
            <td style="font-weight:500;">{item.get('raw_title', 'N/A')}</td>
            <td class="price">{item.get('raw_price', 'N/A')}</td>
            <td class="specs-cell">{specs_html}</td>
            <td><a href="{item.get('url', '#')}" target="_blank">Visit</a></td>
        </tr>
        """
        rows.append(row)
    
    # Generate HTML using safe replacement
    full_html = HTML_TEMPLATE.replace("__DATE__", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    full_html = full_html.replace("__COUNT__", str(len(items)))
    full_html = full_html.replace("__ROWS__", "".join(rows))
    
    # Write to file
    with open("scraped_data_report.html", "w", encoding="utf-8") as f:
        f.write(full_html)
        
    print(f"✅ Report generated: scraped_data_report.html ({len(items)} items)")
    await db.close()

if __name__ == "__main__":
    asyncio.run(main())
