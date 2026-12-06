with source as (

    select * from {{ source('shopify', 'orders') }}

),

deduplicated as (

    select
        *,
        row_number() over (partition by id order by _loaded_at desc) as row_num
    from source

),

renamed as (

    select
        cast(id as int64)                                      as order_id,
        cast(order_number as int64)                            as order_number,
        cast(customer_id as int64)                             as customer_id,
        cast(created_at as timestamp)                          as ordered_at,
        date(cast(created_at as timestamp), 'America/Toronto') as order_date,
        currency,
        financial_status,
        cast(subtotal_price as numeric)                        as subtotal_amount,
        cast(total_discounts as numeric)                       as discount_amount,
        cast(total_tax as numeric)                             as tax_amount,
        cast(total_price as numeric)                           as total_amount,
        customer_id is null                                    as is_guest_checkout,
        _loaded_at                                             as loaded_at

    from deduplicated
    where row_num = 1

)

select * from renamed
