# Demonstration data

Scout generates all rows locally with Python's random.Random(42). No third-party catalogue, URL, licence, real offers, user reviews or downloaded photos are involved. Brand names illustrate matching only. Product combinations and availability are fictional. The 16 families each contribute 625 products at the 10,000 default. Each generated image_url is null. The client draws local category illustrations and falls back on image errors.

Each row has a positive integer id, name, brand, category, subcategory, description, integer price and original_price in rupees, rating from 0 to 5, non-negative review_count, optional HTTP(S) image_url, string tags and Boolean in_stock. Supply an array of these objects. Use trusted image hosts if adding URLs. The validator trims strings, limits lengths and amounts, enforces unique batch IDs and keeps one department per family. Correct invalid records before importing. Existing IDs are updated.

From the root, generate a UTF-8 example with PowerShell 7. Choose 1000, 5000, 10000, 25000 or 50000. For a different catalogue size use a new database path. A non-empty database is preserved by seed.

```powershell
python -m backend.scripts.generate_dataset --size 1000 | Set-Content -Encoding utf8 demo.json
$env:SCOUT_DB = 'demo.db'
python -m backend.database import --file demo.json
python -m backend.database seed
python -m uvicorn backend.main:app --port 8017
```

For a single change put one row in an array with the intended ID. Stop and restart the API after importing to rebuild the snapshot. Synthetic text is deliberately regular, so production vocabulary and ranking quality will differ.
