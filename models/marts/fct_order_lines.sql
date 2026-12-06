-- fct_order_lines: one row per order line
with order_lines as(
    select * from {{ ref('stg_shopify__order_lines') }}
),

orders as (
    select order_id, customer_id, order_date, is_guest_checkout
    from {{ ref('stg_shopify__orders') }}
),

final as (
    select
        order_lines.order_line_id,
        order_lines.order_id,
        orders.customer_id,
        order_lines.product_id,
        orders.order_date,
        orders.is_guest_checkout,
        order_lines.quantity,
        order_lines.unit_price_amount,
        order_lines.quantity * order_lines.unit_price_amount as line_gross_amount,
        order_lines.line_discount_amount,
        (order_lines.quantity * order_lines.unit_price_amount) - order_lines.line_discount_amount as line_net_amount
    from order_lines
    left join orders
        on orders.order_id = order_lines.order_id
)

select * from final