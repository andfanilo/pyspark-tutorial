"""Tests Phase 2 (Silver — SparkSQL) Étape 3 pour lab/06_phase2_silver_challenge.py."""

from __future__ import annotations

from datetime import datetime

from pyspark.sql import SparkSession
from pyspark.sql.types import (
    DoubleType,
    IntegerType,
    StringType,
    StructField,
    StructType,
    TimestampType,
)


def test_challenge_customer_order_running_total(spark: SparkSession, load_lab) -> None:
    mod = load_lab("06_phase2_silver_challenge")
    schema = StructType(
        [
            StructField("customer_id", StringType(), False),
            StructField("order_id", StringType(), False),
            StructField("order_ts", TimestampType(), False),
            StructField("net_amount", DoubleType(), False),
            StructField("status", StringType(), False),
        ]
    )
    df = spark.createDataFrame(
        [
            ("C001", "ORD-2", datetime(2026, 1, 10, 12, 0), 40.0, "completed"),
            ("C001", "ORD-1", datetime(2026, 1, 5, 8, 0), 25.5, "completed"),
            ("C001", "ORD-3", datetime(2026, 1, 12, 9, 0), 99.0, "cancelled"),
            ("C002", "ORD-4", datetime(2026, 1, 3, 14, 0), 10.25, "completed"),
        ],
        schema=schema,
    )
    res = mod.customer_order_running_total(df)
    assert res.columns == [
        "customer_id",
        "order_id",
        "order_ts",
        "net_amount",
        "order_rank",
        "cumulative_spend",
    ]
    rows = [
        (r["customer_id"], r["order_id"], r["order_rank"], r["cumulative_spend"])
        for r in res.collect()
    ]
    assert rows == [
        ("C001", "ORD-1", 1, 25.5),
        ("C001", "ORD-2", 2, 65.5),
        ("C002", "ORD-4", 1, 10.25),
    ]


def test_challenge_department_conversion_funnel(spark: SparkSession, load_lab) -> None:
    mod = load_lab("06_phase2_silver_challenge")
    clicks_df = spark.createDataFrame(
        [
            ("Fitness", "product_view"),
            ("Fitness", "product_view"),
            ("Fitness", "add_to_cart"),
            ("Fitness", "add_to_cart"),
            (
                "Outdoors",
                "product_view",
            ),  # département présent uniquement dans les clics
            (None, "checkout"),  # département nul à exclure
        ],
        ["department_name", "event_type"],
    )
    orders_df = spark.createDataFrame(
        [
            ("Fitness", "completed"),
            ("Fitness", "cancelled"),
            ("Golf", "completed"),  # département présent uniquement dans les commandes
        ],
        ["department_name", "status"],
    )
    res = mod.department_conversion_funnel(spark, clicks_df, orders_df)
    assert res.columns == [
        "department_name",
        "product_views",
        "add_to_carts",
        "completed_orders",
        "cart_to_order_rate",
    ]
    rows = [
        (
            r["department_name"],
            r["product_views"],
            r["add_to_carts"],
            r["completed_orders"],
            r["cart_to_order_rate"],
        )
        for r in res.collect()
    ]
    assert rows == [
        ("Fitness", 2, 2, 1, 0.5),
        ("Golf", 0, 0, 1, 0.0),
        ("Outdoors", 1, 0, 0, 0.0),
    ]


def test_challenge_top_product_per_department(spark: SparkSession, load_lab) -> None:
    mod = load_lab("06_phase2_silver_challenge")
    schema = StructType(
        [
            StructField("department_name", StringType(), False),
            StructField("product_id", IntegerType(), False),
            StructField("product_name", StringType(), False),
            StructField("net_amount", DoubleType(), False),
            StructField("status", StringType(), False),
        ]
    )
    df = spark.createDataFrame(
        [
            ("Fitness", 10, "Mat", 100.0, "completed"),
            (
                "Fitness",
                20,
                "Bike",
                100.0,
                "completed",
            ),  # égalité -> plus petit product_id retenu
            ("Fitness", 30, "Bench", 500.0, "returned"),  # ignoré
            ("Golf", 5, "Putter", 80.0, "completed"),
            ("Golf", 5, "Putter", 45.5, "completed"),
            ("Golf", 6, "Driver", 90.0, "completed"),
        ],
        schema=schema,
    )
    res = mod.top_product_per_department(df)
    assert res.columns == [
        "department_name",
        "product_id",
        "product_name",
        "total_revenue",
    ]
    rows = [
        (r["department_name"], r["product_id"], r["product_name"], r["total_revenue"])
        for r in res.collect()
    ]
    assert rows == [
        ("Fitness", 10, "Mat", 100.0),
        ("Golf", 5, "Putter", 125.5),
    ]
