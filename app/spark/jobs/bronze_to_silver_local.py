from __future__ import annotations

import io
import json
import os
from typing import Any, Dict, List

import boto3
import pandas as pd
from dotenv import load_dotenv


load_dotenv()


def get_env(name: str, default: str | None = None) -> str:
    value = os.getenv(name, default)

    if value is None:
        raise ValueError(f"Variável obrigatória não encontrada: {name}")

    return value


def list_bronze_objects(bucket: str, prefix: str, region: str) -> List[str]:
    s3 = boto3.client("s3", region_name=region)

    response = s3.list_objects_v2(
        Bucket=bucket,
        Prefix=prefix,
    )

    objects = response.get("Contents", [])

    return [
        item["Key"]
        for item in objects
        if item["Key"].endswith(".json")
    ]


def read_json_from_s3(bucket: str, key: str, region: str) -> Dict[str, Any]:
    s3 = boto3.client("s3", region_name=region)

    response = s3.get_object(
        Bucket=bucket,
        Key=key,
    )

    body = response["Body"].read().decode("utf-8")

    return json.loads(body)


def normalize_exchange_payload(payload: Dict[str, Any]) -> pd.DataFrame:
    rows = []

    for target_currency, exchange_rate in payload.get("rates", {}).items():
        rows.append(
            {
                "source": payload.get("source"),
                "base_currency": payload.get("base"),
                "target_currency": target_currency,
                "exchange_rate": float(exchange_rate),
                "reference_date": payload.get("date"),
                "api_ingested_at": payload.get("ingested_at"),
            }
        )

    df = pd.DataFrame(rows)

    if df.empty:
        raise ValueError("Nenhum registro encontrado no payload da API.")

    df["reference_date"] = pd.to_datetime(df["reference_date"]).dt.date
    df["api_ingested_at"] = pd.to_datetime(df["api_ingested_at"])
    df["processed_at"] = pd.Timestamp.utcnow()

    return df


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
    raw_bucket = get_env("RAW_BUCKET")
    curated_bucket = get_env("CURATED_BUCKET")

    bronze_prefix = "bronze/exchange_rates/"

    objects = list_bronze_objects(
        bucket=raw_bucket,
        prefix=bronze_prefix,
        region=region,
    )

    if not objects:
        raise FileNotFoundError("Nenhum arquivo JSON encontrado na camada Bronze.")

    all_dfs = []

    for key in objects:
        payload = read_json_from_s3(
            bucket=raw_bucket,
            key=key,
            region=region,
        )

        df = normalize_exchange_payload(payload)
        all_dfs.append(df)

    silver_df = pd.concat(all_dfs, ignore_index=True)

    silver_df = silver_df.drop_duplicates(
        subset=["base_currency", "target_currency", "reference_date"]
    )

    output_key = "silver/exchange_rates/exchange_rates_silver.parquet"

    write_parquet_to_s3(
        df=silver_df,
        bucket=curated_bucket,
        key=output_key,
        region=region,
    )

    print("=" * 80)
    print("SILVER CRIADA COM SUCESSO")
    print(f"Registros processados: {len(silver_df)}")
    print(f"Arquivo salvo em: s3://{curated_bucket}/{output_key}")
    print("=" * 80)


if __name__ == "__main__":
    main()
