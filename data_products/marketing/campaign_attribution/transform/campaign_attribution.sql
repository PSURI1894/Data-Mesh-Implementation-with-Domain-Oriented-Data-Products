-- Output port: iceberg://marketing.campaign_attribution@v1
-- Position-based (40/20/40) multi-touch attribution over the customer journey.
{{ config(materialized='incremental', unique_key=['attribution_date','campaign_id','customer_id'], partition_by=['attribution_date']) }}

with journey as (
    select
        customer_id,
        campaign_id,
        touch_ts,
        order_id,
        net_amount,
        row_number() over (partition by customer_id, order_id order by touch_ts) as touch_no,
        count(*)     over (partition by customer_id, order_id)                   as touches
    from {{ ref('customer_360_touches') }}
),

weighted as (
    select *,
        case
            when touches = 1 then 1.0
            when touch_no = 1 then 0.4
            when touch_no = touches then 0.4
            else 0.2 / nullif(touches - 2, 0)
        end as weight
    from journey
)

select
    cast(touch_ts as date)        as attribution_date,
    campaign_id,
    customer_id,
    case when touch_no = 1 then 'first'
         when touch_no = touches then 'last' else 'mid' end as touch_position,
    weight,
    weight * net_amount           as attributed_revenue
from weighted
