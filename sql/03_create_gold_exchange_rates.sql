CREATE EXTERNAL TABLE IF NOT EXISTS serasa_lakehouse.gold_exchange_rates (
    currency_pair string,
    base_currency string,
    target_currency string,
    avg_exchange_rate double,
    min_exchange_rate double,
    max_exchange_rate double,
    total_records bigint,
    updated_at timestamp
)
STORED AS PARQUET
LOCATION 's3://serasa-data-platform-curated-462622527252/gold/exchange_rates/';