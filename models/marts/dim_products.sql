-- dim_products: one row per product. Descriptive attributes only, no measures.

select
    product_id,
    product_title,
    product_type,
    vendor,

    -- Renamed to make clear this is the current list price, not what a customer paid.
    -- What was actually paid lives on the fact table (unit_price_amount).
    price_amount as list_price_amount

from {{ ref('stg_shopify__products') }}
