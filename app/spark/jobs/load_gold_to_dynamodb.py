from __future__ import annotations

import io
import os
from decimal import Decimal
from typing import Any

import boto3
import pandas as pd
from dotenv import load_dotenv


load_dotenv()


def get_env(name: str, default: str | None = None) -> str:
    value = os.getenv(name, default)

    if value is None:
        raise ValueError(f"Variável obrigatória não encontrada: {name}")

    return value


def to_decimal(value: Any) -> Any:
    if pd.isna(value):
        return None

    if isinstance(value, float):
        return Decimal(str(round(value, 8)))

    if isinstance(value, int):
        return Decimal(str(value))

    return value


def read_gold_from_s3(bucket: str, key: str, region: str) -> pd.DataFrame:
    s3 = boto3.client("s3", region_name=region)

    response = s3.get_object(
        Bucket=bucket,
        Key=key,
    )

    body = response["Body"].read()

    return pd.read_parquet(io.BytesIO(body), engine="pyarrow")


def main() -> None:
    region = get_env("AWS_REGION", "us-east-1")
    curated_bucket = get_env("CURATED_BUCKET")
    dynamodb_table = get_env("DYNAMODB_TABLE")

    gold_key = "gold/exchange_rates/exchange_rates_gold.parquet"

    df = read_gold_from_s3(
        bucket=curated_bucket,
        key=gold_key,
        region=region,
    )

    dynamodb = boto3.resource("dynamodb", region_name=region)
    table = dynamodb.Table(dynamodb_table)

    inserted = 0

    for _, row in df.iterrows():
        item = {
            "currency_pair": str(row["currency_pair"]),
            "base_currency": str(row["base_currency"]),
            "target_currency": str(row["target_currency"]),
            "avg_exchange_rate": to_decimal(row["avg_exchange_rate"]),
            "min_exchange_rate": to_decimal(row["min_exchange_rate"]),
            "max_exchange_rate": to_decimal(row["max_exchange_rate"]),
            "total_records": to_decimal(int(row["total_records"])),
            "updated_at": str(row["updated_at"]),
        }

        table.put_item(Item=item)
        inserted += 1

    print("=" * 80)
    print("CARGA GOLD -> DYNAMODB FINALIZADA COM SUCESSO")
    print(f"Tabela DynamoDB: {dynamodb_table}")
    print(f"Registros inseridos: {inserted}")
    print("=" * 80)


if __name__ == "__main__":
    main()
