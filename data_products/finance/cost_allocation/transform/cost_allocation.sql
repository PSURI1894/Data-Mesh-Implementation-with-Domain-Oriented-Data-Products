-- Output port: iceberg://finance.cost_allocation@v1
-- Slices the cloud billing export by resource tags (domain, data_product).
{{ config(materialized='table', partition_by=['billing_month']) }}

select
    date_trunc('month', usage_date)        as billing_month,
    tags['domain']                         as domain,
    tags['data_product']                   as data_product_id,
    resource_type                          as resource,
    sum(usage_quantity)                    as quantity,
    sum(unblended_cost)                    as cost,
    sum(coalesce(query_count, 0))          as queries
from {{ source('finops', 'cloud_billing') }}
where tags['managed_by'] = 'self-serve-platform'
group by 1, 2, 3, 4
