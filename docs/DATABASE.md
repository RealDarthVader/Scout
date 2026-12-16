# Storage model

SQLAlchemy Core defines two independent tables. SQLite assigns integer primary keys and UTC creation timestamps. No user table or event-to-product foreign key is needed because a search can return many products or none.

|Table|Columns and meaning|
|---|---|
|products|id integer, name/brand/category/subcategory/description text, price/original_price integer INR, rating real, review_count integer, image_url nullable text, tags JSON, in_stock Boolean, created_at timestamp|
|search_events|id integer, query and normalized_query text, corrected_query nullable text, category text for an explicit filter, result_count integer, execution_time_ms real, created_at timestamp|

SQLite B-trees on category, brand, price and rating can narrow equality or range predicates in SQL. Leading-wildcard LIKE lacks a fixed start key. Scout's active search uses in-memory metadata for filtering and a different mapping from a normalized term to document IDs. Startup still reads all products.

Seed only fills an empty table. The import command validates before writing, checks category consistency, and executes SQLite ON CONFLICT UPDATE inside one transaction. Created timestamps survive updates. Use the [dataset guide](../backend/data/DATASET.md) for commands.

Only completed nonempty /search requests are recorded. Repeating, paging or refreshing them counts another request. Durations stop before the event write. Avoid entering sensitive strings. Stop the API and run `python -m backend.database clear-history` to erase all event rows in SCOUT_DB. Use Clear history in the search menu for this browser's localStorage. Neither action removes catalogue rows.
