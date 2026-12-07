-- one row per cohort month and month of first order
with customer_cohorts as (
    select
        customer_id,
        date_trunc(first_order_date, month) as cohort_month
    from {{ ref('dim_customers') }}
    where first_order_date is not null
),
cohort_sizes as (
    select
        cohort_month,
        count(*) as cohort_size
    from customer_cohorts
    group by cohort_month
),
customer_months as (
    select 
        distinct customer_id,
        date_trunc(order_date, month) as month_of_order
    from {{ ref('fct_orders') }}
    where customer_id is not null
),
activity as (
    select
        customer_cohorts.cohort_month,
        date_diff(customer_months.month_of_order, customer_cohorts.cohort_month, month) as month_since_first_order,
        count(*) as active_customers
    from customer_months
    join customer_cohorts
        on customer_months.customer_id = customer_cohorts.customer_id
    group by customer_cohorts.cohort_month, month_since_first_order
),
final as (
    select
        activity.cohort_month,
        month_since_first_order,
        cohort_size,
        active_customers,
        safe_divide(active_customers, cohort_size) as retention_rate
    from activity
    join cohort_sizes
        on activity.cohort_month = cohort_sizes.cohort_month
)
select * from final