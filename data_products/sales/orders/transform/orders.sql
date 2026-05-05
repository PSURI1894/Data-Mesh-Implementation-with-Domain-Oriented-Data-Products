-- Output port: iceberg://sales.orders@v3
-- Curated, deduplicated order lines with amounts in reporting currency.
{{ config(materialized='incremental', unique_key='order_line_id', partition_by=['order_date']) }}

with raw as (
    select * from {{ source('sales', 'raw_orders') }}
    {% if is_incremental() %}
      where ingested_at > (select coalesce(max(ingested_at), timestamp '1970-01-01') from {{ this }})
    {% endif %}
),

fx as (
    select currency_code, rate from {{ ref('fx_rates') }}
),

deduped as (
    select *,
           row_number() over (partition by order_line_id order by ingested_at desc) as rn
    from raw
)

select
    d.order_id,
    d.order_line_id,
    d.customer_id,
    d.sku,
    d.quantity,
    d.gross_amount_minor                              as gross_amount,
    d.gross_amount_minor - coalesce(d.line_discount_minor, 0) as net_amount,
    cast(d.order_ts as date)                          as order_date,
    d.channel,
    d.promotion_code,
    d.ingested_at
from deduped d
join fx on fx.currency_code = d.currency_code
where d.rn = 1
