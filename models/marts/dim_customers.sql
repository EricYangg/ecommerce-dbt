-- dim_customers: one row per customer, with a few facts about their order history.

with customers as (

    select * from {{ ref('stg_shopify__customers') }}

),

-- Aggregate orders to ONE row per customer BEFORE joining.
-- Joining raw orders directly would repeat each customer once per order.
orders_by_customer as (

    select
        customer_id,
        min(order_date) as first_order_date,
        count(*)        as lifetime_orders
    from {{ ref('stg_shopify__orders') }}
    where customer_id is not null   -- guest orders have no customer
    group by customer_id

),

final as (

    select
        customers.customer_id,
        customers.email,
        customers.full_name,
        customers.province,
        customers.accepts_marketing,
        customers.customer_created_at,

        orders_by_customer.first_order_date,

        -- Customers with no orders get 0, not null.
        coalesce(orders_by_customer.lifetime_orders, 0) as lifetime_orders

    from customers
    left join orders_by_customer
        on customers.customer_id = orders_by_customer.customer_id

)

select * from final
