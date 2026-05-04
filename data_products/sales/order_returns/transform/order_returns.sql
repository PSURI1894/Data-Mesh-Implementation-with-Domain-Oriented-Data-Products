-- Output port: iceberg://sales.order_returns@v2
{{ config(materialized='incremental', unique_key='return_id', partition_by=['return_date']) }}

select
    r.return_id,
    r.order_id,
    r.order_line_id,
    r.quantity,
    r.refund_amount_minor as refund_amount,
    r.reason_code,
    cast(r.return_ts as date) as return_date
from {{ source('sales', 'raw_returns') }} r
join {{ ref('orders') }} o on o.order_line_id = r.order_line_id
{% if is_incremental() %}
  where r.return_ts > (select coalesce(max(return_date), date '1970-01-01') from {{ this }})
{% endif %}
