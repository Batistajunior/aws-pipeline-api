from __future__ import annotations

import datetime as dt
from typing import Any, Dict, List

import requests


class ExchangeClient:
    """
    Cliente da API pública Frankfurter.

    Exemplo:
    https://api.frankfurter.app/latest?from=EUR&to=USD,BRL,GBP
    """

    BASE_URL = "https://api.frankfurter.app"

    def __init__(self, timeout_seconds: int = 30) -> None:
        self.timeout_seconds = timeout_seconds

    def get_latest_rates(
        self,
        base_currency: str = "EUR",
        target_currencies: List[str] | None = None,
    ) -> Dict[str, Any]:
        if target_currencies is None:
            target_currencies = ["USD", "BRL", "GBP"]

        params = {
            "from": base_currency,
            "to": ",".join(target_currencies),
        }

        response = requests.get(
            f"{self.BASE_URL}/latest",
            params=params,
            timeout=self.timeout_seconds,
        )

        response.raise_for_status()

        payload = response.json()

        return {
            "source": "frankfurter_api",
            "ingested_at": dt.datetime.utcnow().isoformat(),
            "base": payload.get("base"),
            "date": payload.get("date"),
            "rates": payload.get("rates", {}),
        }
