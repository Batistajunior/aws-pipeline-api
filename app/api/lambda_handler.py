from __future__ import annotations

import json
import os
from decimal import Decimal
from typing import Any, Dict

import boto3


dynamodb = boto3.resource("dynamodb")
TABLE_NAME = os.getenv("DYNAMODB_TABLE", "exchange_rates_gold")


class DecimalEncoder(json.JSONEncoder):
    def default(self, obj: Any) -> Any:
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)


def response(status_code: int, body: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
        "body": json.dumps(body, cls=DecimalEncoder),
    }


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    query_params = event.get("queryStringParameters") or {}

    base_currency = query_params.get("base", "EUR")
    target_currency = query_params.get("target", "BRL")

    table = dynamodb.Table(TABLE_NAME)

    key = {
        "currency_pair": f"{base_currency}_{target_currency}",
    }

    result = table.get_item(Key=key)

    if "Item" not in result:
        return response(
            404,
            {
                "message": "Cotação não encontrada",
                "base": base_currency,
                "target": target_currency,
            },
        )

    return response(
        200,
        {
            "message": "Cotação encontrada com sucesso",
            "data": result["Item"],
        },
    )
