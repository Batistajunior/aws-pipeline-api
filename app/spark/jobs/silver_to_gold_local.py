from __future__ import annotations

import io
import os

import boto3
import pandas as pd
from dotenv import load_dotenv


load_dotenv()


def get_env(name: str, default: str | None = None) -> str:
    value = os.getenv(name, default)

    if value is None:
        raise ValueError(f"Variável obrigatória não encontrada: {name}")

    return value


def read_parquet_from_s3(bucket: str, key: str, region: str) -> pd.DataFrame:
    s3 = boto3.client("s3", region_name=region)

    response = s3.get_object(
        Bucket=bucket,
        Key=key,
    )

    body = response["Body"].read()

    return pd.read_parquet(io.BytesIO(body), engine="pyarrow")


def write_parquet_to_s3(
    df: pd.DataFrame,
    bucket: str,
    key: str,
    region: str,
) -> None:
    s3 = boto3.client("s3", region_name=region)

    buffer = io.BytesIO()

    df.to_parquet(
        buffer,
        engine="pyarrow",
        index=False,
    )

    buffer.seek(0)

    s3.put_object(
        Bucket=bucket,
        Key=key,
        Body=buffer.getvalue(),
        ContentType="application/octet-stream",
    )


def main() -> None:
    region = get_env("AWS_REGION", "us-east-1")
    curated_bucket = get_env("CURATED_BUCKET")

    silver_key = "silver/exchange_rates/exchange_rates_silver.parquet"
    gold_key = "gold/exchange_rates/exchange_rates_gold.parquet"

    silver_df = read_parquet_from_s3(
        bucket=curated_bucket,
        key=silver_key,
        region=region,
    )

    gold_df = (
        silver_df
        .groupby(["base_currency", "target_currency"], as_index=False)
        .agg(
            avg_exchange_rate=("exchange_rate", "mean"),
            min_exchange_rate=("exchange_rate", "min"),
            max_exchange_rate=("exchange_rate", "max"),
            total_records=("exchange_rate", "count"),
        )
    )

    gold_df["currency_pair"] = (
        gold_df["base_currency"] + "_" + gold_df["target_currency"]
    )

    gold_df["updated_at"] = pd.Timestamp.utcnow()

    gold_df = gold_df[
        [
            "currency_pair",
            "base_currency",
            "target_currency",
            "avg_exchange_rate",
            "min_exchange_rate",
            "max_exchange_rate",
            "total_records",
            "updated_at",
        ]
    ]

    write_parquet_to_s3(
        df=gold_df,
        bucket=curated_bucket,
        key=gold_key,
        region=region,
    )

    print("=" * 80)
    print("GOLD CRIADA COM SUCESSO")
    print(f"Registros Gold: {len(gold_df)}")
    print(f"Arquivo salvo em: s3://{curated_bucket}/{gold_key}")
    print("=" * 80)


if __name__ == "__main__":
    main()
