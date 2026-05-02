from __future__ import annotations

import datetime as dt
import json
import os
from typing import Dict, Any

import boto3
from dotenv import load_dotenv

from app.ingestion.exchange_client import ExchangeClient


load_dotenv()


def get_env(name: str, default: str | None = None) -> str:
    value = os.getenv(name, default)

    if value is None:
        raise ValueError(f"Variável de ambiente obrigatória não encontrada: {name}")

    return value


def upload_json_to_s3(
    payload: Dict[str, Any],
    bucket: str,
    key: str,
    region: str,
) -> None:
    s3 = boto3.client("s3", region_name=region)

    s3.put_object(
        Bucket=bucket,
        Key=key,
        Body=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        ContentType="application/json",
    )


def main() -> None:
    region = get_env("AWS_REGION", "us-east-1")
    raw_bucket = get_env("RAW_BUCKET")
    base_currency = get_env("BASE_CURRENCY", "EUR")
    target_currencies = get_env("TARGET_CURRENCIES", "USD,BRL,GBP").split(",")

    client = ExchangeClient()

    payload = client.get_latest_rates(
        base_currency=base_currency,
        target_currencies=target_currencies,
    )

    today = dt.datetime.utcnow()

    s3_key = (
        "bronze/exchange_rates/"
        f"year={today.year}/"
        f"month={today.month:02d}/"
        f"day={today.day:02d}/"
        f"exchange_rates_{today.strftime('%Y%m%d_%H%M%S')}.json"
    )

    upload_json_to_s3(
        payload=payload,
        bucket=raw_bucket,
        key=s3_key,
        region=region,
    )

    print(f"Arquivo enviado com sucesso para s3://{raw_bucket}/{s3_key}")


if __name__ == "__main__":
    main()