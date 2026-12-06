-- stg_shopify__customers: one row per customer, cleaned and typed
with source as(
    -- Read the raw table through source() so dbt tracks the lineage
    select * from {{ source('shopify', 'customers')}}
),

renamed as (
    select
        -- ids arrive as text, cast as int
        cast(id as int64) as customer_id,

        --10% of raw email have stray space and capital, clean
        lower(trim(email)) as email,
        
        first_name,
        last_name,

        -- A derived column: staging may add simple ones like this
        concat(first_name, ' ', last_name) as full_name,
        
        province,

        -- raw has text 'True' and 'False', cast to boolean
        cast(accepts_marketing as bool) as accepts_marketing,

        -- renamed so no clash with order dates
        cast(created_at as timestamp) as customer_created_at,
        _loaded_at as loaded_at
    
    from source
)

select * from renamed