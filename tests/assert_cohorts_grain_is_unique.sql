--return cohort_month, months_since_first_order and count(*) from the mart, grouped by the first two, with having count(*) > 1.
with cohort_activity as (
    select
        cohort_month,
        month_since_first_order,
        count(*) as active_customers
    from {{ ref('mart_customer_cohorts') }}
    group by cohort_month, month_since_first_order
)
select * from cohort_activity
where active_customers > 1