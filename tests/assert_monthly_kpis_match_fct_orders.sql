-- Returns row if monthly totals don't equal the fact table.
-- Compare sum(order_count) and sum(net_revenue) against count(*) and sum(subtotal_amount)
-- Zero rows returned means the test passes.
with mart as (
    -- one row: totals across all months in the mart
    select
        sum(order_count) as order_count,
        sum(net_revenue) as net_revenue
    from {{ ref('mart_monthly_kpis') }}
),

fact as (
    -- one row: totals straight from fct_orders
    select
        count(*) as order_count,
        sum(subtotal_amount) as net_revenue
    from {{ ref('fct_orders') }}
)

select
    mart.order_count as mart_order_count,
    fact.order_count as fact_order_count,
    mart.net_revenue as mart_net_revenue,
    fact.net_revenue as fact_net_revenue
from mart
cross join fact
where mart.order_count != fact.order_count
    or abs(mart.net_revenue - fact.net_revenue) > 0.01