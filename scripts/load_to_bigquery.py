"""Load the raw CSV files in data/raw/ into BigQuery, one table per file.

Every column is loaded as STRING on purpose. The raw layer keeps data
exactly as the source delivered it. Type casting happens later, in dbt
staging models, where it is versioned, tested, and visible.
"""
import os
from pathlib import Path

import pandas as pd
from google.cloud import bigquery

RAW_DIR = Path("data/raw")
DATASET = os.environ.get("BQ_RAW_DATASET", "raw_shopify")
LOCATION = "US"


def main() -> None:
    project = os.environ["GCP_PROJECT"]
    # The client finds the key file through GOOGLE_APPLICATION_CREDENTIALS.
    client = bigquery.Client(project=project)

    dataset_id = f"{project}.{DATASET}"
    dataset = bigquery.Dataset(dataset_id)
    dataset.location = LOCATION
    client.create_dataset(dataset, exists_ok=True)

    loaded_at = pd.Timestamp.now(tz="UTC")
    for csv_path in sorted(RAW_DIR.glob("*.csv")):
        df = pd.read_csv(csv_path, dtype=str)
        df["_loaded_at"] = loaded_at

        schema = [bigquery.SchemaField(col, "STRING") for col in df.columns if col != "_loaded_at"]
        schema.append(bigquery.SchemaField("_loaded_at", "TIMESTAMP"))
        job_config = bigquery.LoadJobConfig(schema=schema, write_disposition="WRITE_TRUNCATE")

        table_id = f"{dataset_id}.{csv_path.stem}"
        client.load_table_from_dataframe(df, table_id, job_config=job_config).result()
        rows = client.get_table(table_id).num_rows
        print(f"Loaded {rows:>6,} rows into {table_id}")


if __name__ == "__main__":
    main()
