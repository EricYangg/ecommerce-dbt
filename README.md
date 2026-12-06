# E-commerce dbt warehouse on BigQuery

A dbt project that turns raw Shopify-style order data into a star schema and business metrics in BigQuery.

**Status: work in progress.** The staging layer and part of the star schema are built. The marts, docs, CI and a full write-up are still to come.

## What is here so far

- `scripts/` generates synthetic store data and loads it into BigQuery as raw tables.
- `models/staging/` cleans and types each raw table, with tests.
- `models/marts/` holds the star schema (dimensions and facts).

## Stack

Python, dbt-core 1.12 with dbt-bigquery, Google BigQuery.

A full README with setup steps, design choices and results will replace this page when the project is finished.
