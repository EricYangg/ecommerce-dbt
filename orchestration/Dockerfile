FROM astrocrpublic.azurecr.io/runtime:3.4-1
# Astro Runtime includes the following pre-installed providers packages: https://www.astronomer.io/docs/astro/runtime-image-architecture#provider-packages

# Install dbt and the pipeline scripts' packages in their own virtual
# environment, so they cannot clash with Airflow's own packages.
RUN python -m venv /usr/local/airflow/dbt_venv && \
    /usr/local/airflow/dbt_venv/bin/pip install --no-cache-dir \
    dbt-core==1.12.7 dbt-bigquery==1.12.3 pandas pyarrow