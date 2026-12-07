-- return rows from the mart where months_since_first_order = 0 and abs(retention_rate - 1) > 0.0001. Everyone in a cohort orders in their first month by definition.
with cohort_activity as (
    select
        cohort_month,
        month_since_first_order,
        retention_rate
    from {{ ref('mart_customer_cohorts') }}
    where month_since_first_order = 0
)
select * from cohort_activity
where abs(retention_rate - 1) > 0.0001