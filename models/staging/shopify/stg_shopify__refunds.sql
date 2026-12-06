-- stg_shopify__refunds: one row per refund, cleaned and typed.

with source as (

    -- Read the raw table through source() so dbt tracks the lineage.
    select * from {{ source('shopify', 'refunds') }}

),

renamed as (

    select
        -- Ids arrive as text, so cast them to integers.
        cast(id as int64)                       as refund_id,
        cast(order_id as int64)                 as order_id,

        -- created_at carries a timezone offset. Casting to timestamp converts it to UTC.
        cast(created_at as timestamp)           as refunded_at,

        -- Same idea as order_date: the calendar date in the store's local time.
        date(cast(created_at as timestamp), 'America/Toronto') as refund_date,

        -- The refunded amount. It is calculated from the tax-inclusive order total.
        cast(amount as numeric)                 as refund_amount,

        reason                                  as refund_reason,

        _loaded_at                              as loaded_at

    from source

)

select * from renamed
