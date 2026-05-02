from __future__ import annotations

import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    avg,
    max as spark_max,
    min as spark_min,
    count,
    current_timestamp,
)


def create_spark_session() -> SparkSession:
    warehouse_path = os.getenv(
        "ICEBERG_WAREHOUSE",
        "s3://serasa-data-platform-curated-dev/warehouse/",
    )

    return (
        SparkSession.builder
        .appName("silver-to-gold-exchange-rates")
        .config("spark.sql.catalog.glue_catalog", "org.apache.iceberg.spark.SparkCatalog")
        .config("spark.sql.catalog.glue_catalog.catalog-impl", "org.apache.iceberg.aws.glue.GlueCatalog")
        .config("spark.sql.catalog.glue_catalog.warehouse", warehouse_path)
        .config("spark.sql.catalog.glue_catalog.io-impl", "org.apache.iceberg.aws.s3.S3FileIO")
        .config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions")
        .getOrCreate()
    )


def main() -> None:
    glue_database = os.getenv("GLUE_DATABASE", "serasa_lakehouse")

    spark = create_spark_session()

    silver_table = f"glue_catalog.{glue_database}.silver_exchange_rates"
    gold_table = f"glue_catalog.{glue_database}.gold_exchange_rates_summary"

    silver_df = spark.table(silver_table)

    gold_df = (
        silver_df
        .groupBy("base_currency", "target_currency")
        .agg(
            avg("exchange_rate").alias("avg_exchange_rate"),
            spark_min("exchange_rate").alias("min_exchange_rate"),
            spark_max("exchange_rate").alias("max_exchange_rate"),
            count("*").alias("total_records"),
        )
        .withColumn("updated_at", current_timestamp())
    )

    (
        gold_df.writeTo(gold_table)
        .using("iceberg")
        .tableProperty("format-version", "2")
        .createOrReplace()
    )

    print("Tabela Gold Iceberg criada/atualizada com sucesso.")

    spark.stop()


if __name__ == "__main__":
    main()