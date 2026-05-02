CREATE EXTERNAL TABLE IF NOT EXISTS serasa_lakehouse.silver_exchange_rates (
    source string,
    base_currency string,
    target_currency string,
    exchange_rate double,
    reference_date date,
    api_ingested_at timestamp,
    processed_at timestamp
)
STORED AS PARQUET
LOCATION 's3://serasa-data-platform-curated-462622527252/silver/exchange_rates/';