from app.ingestion.exchange_client import ExchangeClient


def test_get_latest_rates_returns_expected_fields():
    client = ExchangeClient(timeout_seconds=30)

    result = client.get_latest_rates(
        base_currency="EUR",
        target_currencies=["USD", "BRL"],
    )

    assert "source" in result
    assert "ingested_at" in result
    assert "base" in result
    assert "date" in result
    assert "rates" in result

    assert result["base"] == "EUR"
    assert "USD" in result["rates"]
    assert "BRL" in result["rates"]
    assert result["rates"]["USD"] > 0
    assert result["rates"]["BRL"] > 0