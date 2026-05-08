"""Spark transform for output port iceberg://marketing.customer_360@v2.

Runtime: spark (paved road). Blends sales behavior, returns and campaign
engagement into a single confidential customer profile. Emits an OpenLineage
COMPLETE event naming all inputs + the output via the platform helper.
"""

from __future__ import annotations

import os

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

from datamesh.lineage import Dataset, LineageEmitter, RunState, build_run_event

PRODUCT_ID = "marketing.customer_360"
INPUTS = ["sales.orders", "sales.order_returns", "marketing.campaign_events"]


def build(spark: SparkSession) -> DataFrame:
    orders = spark.table("iceberg.sales.orders")
    returns = spark.table("iceberg.sales.order_returns")
    events = spark.table("iceberg.marketing.campaign_events")

    net = (
        orders.groupBy("customer_id")
        .agg(
            F.sum("net_amount").alias("lifetime_value"),
            F.countDistinct("order_id").alias("orders_count"),
        )
    )
    refunds = returns.groupBy("order_id").agg(F.sum("refund_amount").alias("refunds"))
    engagement = events.groupBy("customer_id").agg(
        F.avg("engagement").alias("engagement_score")
    )

    return (
        net.join(engagement, "customer_id", "left")
        .withColumn("snapshot_date", F.current_date())
        .withColumn(
            "segment",
            F.when(F.col("engagement_score") > 0.7, F.lit("champion"))
            .when(F.col("orders_count") >= 3, F.lit("loyal"))
            .when(F.col("engagement_score") < 0.2, F.lit("at_risk"))
            .otherwise(F.lit("new")),
        )
    )


def main() -> None:
    spark = SparkSession.builder.appName("customer_360").getOrCreate()
    emitter = LineageEmitter(offline=os.environ.get("OFFLINE") == "1")
    run = build_run_event(
        RunState.START, f"{PRODUCT_ID}.build", inputs=[Dataset("mesh", i) for i in INPUTS]
    )
    emitter.emit(run)
    try:
        out = build(spark)
        out.writeTo("iceberg.marketing.customer_360").using("iceberg").createOrReplace()
        emitter.emit(
            build_run_event(
                RunState.COMPLETE,
                f"{PRODUCT_ID}.build",
                run_id=run.run_id,
                inputs=[Dataset("mesh", i) for i in INPUTS],
                outputs=[Dataset("mesh", PRODUCT_ID)],
            )
        )
    except Exception:
        emitter.emit(build_run_event(RunState.FAIL, f"{PRODUCT_ID}.build", run_id=run.run_id))
        raise
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
