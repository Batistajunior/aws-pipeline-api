import yaml


def test_data_contract_has_required_fields():
    with open("contracts/exchange_rates_contract.yml", "r", encoding="utf-8") as file:
        contract = yaml.safe_load(file)

    assert contract["dataset"] == "silver_exchange_rates"
    assert "schema" in contract
    assert "quality_rules" in contract

    fields = [field["name"] for field in contract["schema"]]

    required_fields = [
        "source",
        "base_currency",
        "target_currency",
        "exchange_rate",
        "reference_date",
        "api_ingested_at",
        "processed_at",
    ]

    for field in required_fields:
        assert field in fields