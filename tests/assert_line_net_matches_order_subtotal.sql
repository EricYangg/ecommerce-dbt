-- Returns orders where the sum of line net amounts does not match the order subtotal.
-- Zero rows returned means the test passes.
with line_sums as (

    -- one row per order_id, with the sum of line_net_amount from fct_order_lines
    select
        order_id,
        sum(line_net_amount) as line_net_total
    from {{ ref('fct_order_lines') }}
    group by order_id
),

orders as (

    -- order_id and subtotal_amount from fct_orders
    select
        order_id,
        subtotal_amount
    from {{ ref('fct_orders') }}
)

select
    orders.order_id,
    orders.subtotal_amount,
    line_sums.line_net_total,
    orders.subtotal_amount - line_sums.line_net_total as difference
from orders
inner join line_sums
    on line_sums.order_id = orders.order_id
where abs(orders.subtotal_amount - line_sums.line_net_total) > 0.01
