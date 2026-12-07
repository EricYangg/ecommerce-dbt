-- one row per calendar month
select 
    dim_date.month_start_date as month_start_date,
    count(*) as order_count,
    sum(subtotal_amount) as net_revenue,
    sum(refund_amount) as refund_amount,
    countif(is_refunded) as refunded_orders,
    safe_divide(countif(is_refunded), count(*)) as refund_rate,
    safe_divide(sum(subtotal_amount), count(*)) as avg_order_value,
    safe_divide(countif(is_guest_checkout), count(*)) as guest_order_share
from 
    {{ ref('fct_orders') }}
join {{ ref('dim_date') }}
    on dim_date.date_day = fct_orders.order_date
group by dim_date.month_start_date