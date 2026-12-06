-- fct_orders: one row per order
with orders as(
    select * from {{ ref('stg_shopify__orders')}}
),

line_totals as(
    select 
        order_id,
        count(*) as line_count,
        SUM(quantity) as item_count
    from {{ ref('stg_shopify__order_lines')}}
    where order_id is not null
    group by order_id
),

refund_totals as (
    select 
        order_id,
        sum(refund_amount) as refund_amount
    from {{ ref('stg_shopify__refunds')}}
    group by order_id
),

final as(
    select
        orders.order_id,
        orders.customer_id,
        orders.ordered_at,
        orders.order_date,
        orders.is_guest_checkout,
        orders.financial_status,
        orders.subtotal_amount,
        orders.discount_amount,
        orders.tax_amount,
        orders.total_amount,
        line_totals.line_count,
        line_totals.item_count,
        coalesce(refund_totals.refund_amount, 0) as refund_amount,
        case when coalesce(refund_totals.refund_amount, 0) > 0 then true
            else false 
            end as is_refunded
    from orders
    left join line_totals
        on line_totals.order_id = orders.order_id
    left join refund_totals
        on refund_totals.order_id = orders.order_id
)
select * from final