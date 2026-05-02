from __future__ import annotations

import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    explode,
    map_entries,
    current_timestamp,
    to_date,
)


def create_spark_session() -> SparkSession:
    warehouse_path = os.getenv(
        "ICEBERG_WAREHOUSE",
        "s3://serasa-data-platform-curated-dev/warehouse/",
    )

    return (
        SparkSession.builder
        .appName("bronze-to-silver-exchange-rates")
        .config("spark.sql.catalog.glue_catalog", "org.apache.iceberg.spark.SparkCatalog")
        .config("spark.sql.catalog.glue_catalog.catalog-impl", "org.apache.iceberg.aws.glue.GlueCatalog")
        .config("spark.sql.catalog.glue_catalog.warehouse", warehouse_path)
        .config("spark.sql.catalog.glue_catalog.io-impl", "org.apache.iceberg.aws.s3.S3FileIO")
        .config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions")
        .getOrCreate()
    )


def main() -> None:
    raw_bucket = os.getenv("RAW_BUCKET", "serasa-data-platform-raw-dev")
    glue_database = os.getenv("GLUE_DATABASE", "serasa_lakehouse")

    bronze_path = f"s3://{raw_bucket}/bronze/exchange_rates/"

    spark = create_spark_session()

    spark.sql(f"CREATE DATABASE IF NOT EXISTS glue_catalog.{glue_database}")

    raw_df = spark.read.json(bronze_path)

    silver_df = (
        raw_df
        .select(
            col("source"),
            col("ingested_at"),
            col("base"),
            col("date"),
            explode(map_entries(col("rates"))).alias("rate_item"),
        )
        .select(
            col("source"),
            col("base").alias("base_currency"),
            col("rate_item.key").alias("target_currency"),
            col("rate_item.value").cast("double").alias("exchange_rate"),
            to_date(col("date")).alias("reference_date"),
            col("ingested_at").cast("timestamp").alias("api_ingested_at"),
            current_timestamp().alias("processed_at"),
        )
        .dropDuplicates(["base_currency", "target_currency", "reference_date"])
    )

    (
        silver_df.writeTo(f"glue_catalog.{glue_database}.silver_exchange_rates")
        .using("iceberg")
        .tableProperty("format-version", "2")
        .partitionedBy("reference_date")
        .createOrReplace()
    )

    print("Tabela Silver Iceberg criada/atualizada com sucesso.")

    spark.stop()


if __name__ == "__main__":
    main()