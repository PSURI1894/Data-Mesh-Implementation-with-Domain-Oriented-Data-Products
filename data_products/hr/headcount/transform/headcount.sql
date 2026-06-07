-- Output port: iceberg://hr.headcount@v1
-- CONFIDENTIAL + direct PII. org_scope carries the row-level filter key that
-- the mesh.access OPA policy enforces at read time.
{{ config(materialized='table', partition_by=['snapshot_date']) }}

select
    current_date                       as snapshot_date,
    employee_id,
    department,
    org_scope,
    job_level,
    location,
    employment_status = 'ACTIVE'       as is_active
from {{ source('hris', 'employee_snapshot') }}
where snapshot_valid = true
