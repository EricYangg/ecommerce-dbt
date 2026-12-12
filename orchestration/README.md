# Orchestration

An Astro CLI project that runs the pipeline as a daily Airflow DAG (`dags/dbt_daily.py`). See the Orchestration section of the main README for the design choices.

## Run it

1. Install Docker Desktop and the Astro CLI.
2. Copy `docker-compose.override.example.yml` to `docker-compose.override.yml` and set the path to your copy of the repo and the folder that holds your service account key. Git ignores the copy.
3. Create `.env` in this folder (git ignores it) with:
   ```
   GCP_PROJECT=your-project-id
   GOOGLE_APPLICATION_CREDENTIALS=/usr/local/airflow/gcp/your-key-file.json
   DBT_DATASET=dbt_dev
   ```
4. Run `astro dev start`, open http://localhost:8080 and unpause `dbt_daily`. New DAGs start paused.
5. Run `astro dev pytest` to run the DAG tests.
6. Run `astro dev stop` when you are done.
