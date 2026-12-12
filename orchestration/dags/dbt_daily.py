"""
## dbt_daily

Daily pipeline for the e-commerce dbt warehouse: generate the raw data,
load it into BigQuery, then build and test the dbt models.
"""

from datetime import timedelta

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import dag
from pendulum import datetime

PROJECT_DIR = "/usr/local/airflow/ecommerce-dbt"
VENV_BIN = "/usr/local/airflow/dbt_venv/bin"


@dag(
    start_date=datetime(2026, 12, 1),
    schedule="@daily",
    catchup=False,
    max_active_runs=1,  
    default_args={
        "owner": "eric",
        "retries": 1, 
        "retry_delay": timedelta(minutes=5),
    },
    doc_md=__doc__,
    tags=["dbt", "bigquery"],
)
def dbt_daily():
    generate_data = BashOperator(
        task_id="generate_data",
        bash_command=f"{VENV_BIN}/python scripts/generate_data.py",
        cwd=PROJECT_DIR,
    )
    load_to_bigquery = BashOperator(
        task_id="load_to_bigquery",
        bash_command=f"{VENV_BIN}/python scripts/load_to_bigquery.py",
        cwd=PROJECT_DIR,
    )
    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=f"{VENV_BIN}/dbt build",
        cwd=PROJECT_DIR,
    )
    generate_data >> load_to_bigquery >> dbt_build


dbt_daily()