"""Read a data product output port from DuckDB — engine-agnostic via Iceberg.

Demonstrates the multi-engine access principle: the same iceberg://sales.orders
output port that Trino and Spark read is also readable from a laptop with
DuckDB, no copying. Requires `pip install '.[duckdb]'` + the iceberg extension.
"""

from __future__ import annotations


def main() -> None:
    import duckdb

    con = duckdb.connect()
    con.execute("INSTALL iceberg; LOAD iceberg;")
    con.execute("SET s3_endpoint='localhost:9000'; SET s3_use_ssl=false;")
    df = con.execute(
        """
        SELECT channel, COUNT(*) AS lines, SUM(net_amount) AS revenue
        FROM iceberg_scan('s3://lakehouse/warehouse/sales/orders')
        GROUP BY channel
        ORDER BY revenue DESC
        """
    ).fetchdf()
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
