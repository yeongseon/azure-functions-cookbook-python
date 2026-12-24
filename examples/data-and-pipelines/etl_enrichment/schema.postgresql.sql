CREATE TABLE IF NOT EXISTS enriched_customers (
    customer_id TEXT NOT NULL,
    source_blob TEXT NOT NULL,
    city TEXT NOT NULL,
    country_code TEXT NOT NULL,
    region TEXT NOT NULL,
    market_tier TEXT NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL
);
