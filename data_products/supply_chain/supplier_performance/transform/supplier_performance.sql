-- Output port: iceberg://supply_chain.supplier_performance@v1
{{ config(materialized='table', partition_by=['week']) }}

select
    supplier_id,
    date_trunc('week', received_ts)                                  as week,
    avg(case when received_ts <= promised_ts and qty_received >= qty_ordered
             then 1.0 else 0.0 end)                                  as otif_pct,
    avg(date_diff('day', ordered_ts, received_ts))                   as lead_time_days,
    stddev_pop(date_diff('day', ordered_ts, received_ts))            as lead_time_variance,
    avg(coalesce(defect_qty, 0) * 1.0 / nullif(qty_received, 0))      as defect_rate,
    count(distinct purchase_order_id)                                as purchase_orders
from {{ source('procurement', 'goods_receipts') }}
group by supplier_id, date_trunc('week', received_ts)
