-- stg_shopify__order_lines: one row per order line (one product on one order)
with source as(
    select * from {{ source('shopify', 'order_lines')}}
),

renamed as (
    select

        -- ids arrive as text, cast as int
        cast(id as int64) as order_line_id,
        cast(order_id as int64) as order_id,
        cast(product_id as int64) as product_id,

        title as product_title,

        cast(quantity as int64) as quantity,

        -- convert price to numeric. This is price of one unit
        cast(price as numeric) as unit_price_amount,

        cast(total_discount as numeric) as line_discount_amount,

        _loaded_at as loaded_at
        
    from source
)

select * from renamed