-- Output port: kafka://supply_chain.inventory_positions.events@v2 (+ Iceberg mirror)
-- Runtime: flink (paved road, streaming). Continuous reconciliation of WMS
-- movements against sales depletion, emitting position-changed events.

CREATE TABLE wms_movements (
    sku STRING,
    warehouse_id STRING,
    delta_qty BIGINT,
    movement_type STRING,
    event_time TIMESTAMP(3),
    WATERMARK FOR event_time AS event_time - INTERVAL '15' SECOND
) WITH (
    'connector' = 'kafka',
    'topic' = 'supply_chain.wms_movements.events',
    'properties.bootstrap.servers' = '${KAFKA_BOOTSTRAP_SERVERS}',
    'format' = 'protobuf',
    'scan.startup.mode' = 'group-offsets'
);

CREATE TABLE inventory_positions (
    sku STRING,
    warehouse_id STRING,
    on_hand_qty BIGINT,
    reserved_qty BIGINT,
    available_qty BIGINT,
    effective_time TIMESTAMP(3),
    PRIMARY KEY (sku, warehouse_id) NOT ENFORCED
) WITH (
    'connector' = 'upsert-kafka',
    'topic' = 'supply_chain.inventory_positions.events',
    'properties.bootstrap.servers' = '${KAFKA_BOOTSTRAP_SERVERS}',
    'key.format' = 'json',
    'value.format' = 'protobuf'
);

INSERT INTO inventory_positions
SELECT
    sku,
    warehouse_id,
    SUM(CASE WHEN movement_type <> 'RESERVE' THEN delta_qty ELSE 0 END) AS on_hand_qty,
    SUM(CASE WHEN movement_type  = 'RESERVE' THEN delta_qty ELSE 0 END) AS reserved_qty,
    SUM(CASE WHEN movement_type <> 'RESERVE' THEN delta_qty ELSE -delta_qty END) AS available_qty,
    MAX(event_time) AS effective_time
FROM wms_movements
GROUP BY sku, warehouse_id;
