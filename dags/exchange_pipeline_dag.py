from __future__ import annotations

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator


ACCOUNT_ID = "462622527252"
MWAA_BUCKET = f"serasa-mwaa-{ACCOUNT_ID}"

PROJECT_ZIP_S3 = f"s3://{MWAA_BUCKET}/project/project.zip"
PROJECT_PATH = "/tmp/serasa-data-platform"

ATHENA_OUTPUT = "s3://serasa-data-platform-athena-results-462622527252/results/"


default_args = {
    "owner": "data-platform",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=3),
}


with DAG(
    dag_id="serasa_exchange_rates_data_product_mwaa",
    description="MWAA pipeline API -> S3 Bronze -> Silver -> Gold -> Athena -> DynamoDB",
    default_args=default_args,
    start_date=datetime(2026, 1, 1),
    schedule_interval=None,
    catchup=False,
    tags=[
        "serasa",
        "mwaa",
        "aws",
        "s3",
        "athena",
        "dynamodb",
        "data-product",
    ],
) as dag:

    prepare_project = BashOperator(
        task_id="prepare_project",
        bash_command=f"""
        rm -rf {PROJECT_PATH}
        mkdir -p {PROJECT_PATH}
        aws s3 cp {PROJECT_ZIP_S3} /tmp/project.zip
        unzip -o /tmp/project.zip -d {PROJECT_PATH}
        ls -la {PROJECT_PATH}
        """,
    )

    ingest_api_to_bronze = BashOperator(
        task_id="ingest_api_to_bronze",
        bash_command=f"""
        cd {PROJECT_PATH} &&
        python -m app.ingestion.batch_ingestion
        """,
    )

    bronze_to_silver = BashOperator(
        task_id="bronze_to_silver_parquet",
        bash_command=f"""
        cd {PROJECT_PATH} &&
        python -m app.spark.jobs.bronze_to_silver_local
        """,
    )

    silver_to_gold = BashOperator(
        task_id="silver_to_gold_parquet",
        bash_command=f"""
        cd {PROJECT_PATH} &&
        python -m app.spark.jobs.silver_to_gold_local
        """,
    )

    create_silver_athena_table = BashOperator(
        task_id="create_silver_athena_table",
        bash_command=f"""
        cd {PROJECT_PATH} &&
        aws athena start-query-execution \
          --query-string file://sql/01_create_silver_exchange_rates.sql \
          --query-execution-context Database=serasa_lakehouse \
          --result-configuration OutputLocation={ATHENA_OUTPUT}
        """,
    )

    create_gold_athena_table = BashOperator(
        task_id="create_gold_athena_table",
        bash_command=f"""
        cd {PROJECT_PATH} &&
        aws athena start-query-execution \
          --query-string file://sql/03_create_gold_exchange_rates.sql \
          --query-execution-context Database=serasa_lakehouse \
          --result-configuration OutputLocation={ATHENA_OUTPUT}
        """,
    )

    validate_gold_athena = BashOperator(
        task_id="validate_gold_athena",
        bash_command=f"""
        aws athena start-query-execution \
          --query-string "SELECT COUNT(*) FROM serasa_lakehouse.gold_exchange_rates;" \
          --query-execution-context Database=serasa_lakehouse \
          --result-configuration OutputLocation={ATHENA_OUTPUT}
        """,
    )

    load_gold_to_dynamodb = BashOperator(
        task_id="load_gold_to_dynamodb",
        bash_command=f"""
        cd {PROJECT_PATH} &&
        python -m app.spark.jobs.load_gold_to_dynamodb
        """,
    )

    (
        prepare_project
        >> ingest_api_to_bronze
        >> bronze_to_silver
        >> silver_to_gold
        >> create_silver_athena_table
        >> create_gold_athena_table
        >> validate_gold_athena
        >> load_gold_to_dynamodb
    )
