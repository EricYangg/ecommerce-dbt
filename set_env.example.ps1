# Copy this file to set_env.ps1 (which git ignores), fill in your values,
# then run it at the start of each session with:  . .\set_env.ps1
$env:GCP_PROJECT = "your-project-id"
$env:GOOGLE_APPLICATION_CREDENTIALS = "C:\Users\Eric\.gcp\ecommerce-dbt-key.json"
$env:DBT_DATASET = "dbt_dev"
