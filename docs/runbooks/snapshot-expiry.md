# Runbook: Iceberg snapshot expiry & manifest rewrite

At 100s–1000s of products, **metadata** is the scaling bottleneck, not data.
Unbounded snapshots bloat manifests and slow planning.

## Symptoms
- Slow query planning; large `metadata/` prefixes.
- Trino planning latency climbing on a hot product.

## Routine maintenance (scheduled per product)
```sql
-- expire snapshots older than the product's retention (default 7d)
ALTER TABLE iceberg.sales.orders EXECUTE expire_snapshots(retention_threshold => '7d');
-- compact small files / rewrite manifests
ALTER TABLE iceberg.sales.orders EXECUTE optimize(file_size_threshold => '128MB');
ALTER TABLE iceberg.sales.orders EXECUTE remove_orphan_files(retention_threshold => '7d');
```

The `iceberg_table` Terraform module sets
`history.expire.max-snapshot-age-ms` from `snapshot_retention_days`; a platform
cron runs the procedures above.

## Caution
Expiry destroys time-travel beyond the threshold. Regulated products
(finance.revenue_recognition) use a longer retention — verify before expiring.
