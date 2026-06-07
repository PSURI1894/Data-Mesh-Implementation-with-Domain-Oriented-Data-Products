-- Output port: iceberg://finance.revenue_recognition@v4 (ASC 606)
{{ config(materialized='incremental', unique_key=['fiscal_period','product_line','region'], partition_by=['fiscal_period']) }}

with gross as (
    select date_format(order_date, '%Y-%m') as fiscal_period,
           product_line, region, sum(net_amount) as gross_revenue
    from {{ ref('orders') }} o
    join {{ ref('product_dim') }} p on p.sku = o.sku
    group by 1, 2, 3
),
returns as (
    select date_format(return_date, '%Y-%m') as fiscal_period,
           product_line, region, sum(refund_amount) as returns_amount
    from {{ ref('order_returns') }} r
    join {{ ref('product_dim') }} p on p.sku = r.sku
    group by 1, 2, 3
),
deferrals as (
    select fiscal_period, product_line, region, sum(deferred_amount) as deferred_amount
    from {{ ref('deferral_schedule') }}
    group by 1, 2, 3
)
select
    g.fiscal_period, g.product_line, g.region,
    g.gross_revenue,
    coalesce(r.returns_amount, 0)                                          as returns_amount,
    coalesce(d.deferred_amount, 0)                                         as deferred_amount,
    g.gross_revenue - coalesce(r.returns_amount, 0) - coalesce(d.deferred_amount, 0) as recognized_revenue,
    'point_in_time'                                                        as revenue_policy
from gross g
left join returns r using (fiscal_period, product_line, region)
left join deferrals d using (fiscal_period, product_line, region)
