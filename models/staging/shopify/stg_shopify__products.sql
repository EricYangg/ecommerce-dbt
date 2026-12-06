-- stg_shopify__products: one row per product, cleaned and typed
with source as(
    -- Read the raw table through source() so dbt tracks the lineage
    select * from {{ source('shopify', 'products')}}
),

renamed as(
    select
        -- id come as text, cast as int
        cast(id as int64) as product_id,

        title as product_title,
        product_type,

        -- cast as numeric
        cast(price as numeric) as price_amount,

        vendor,
        _loaded_at as loaded_at
    from source
)

select * from renamed
