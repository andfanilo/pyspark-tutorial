"""Tests Phase 3 (Gold — Datamart & ML) Étape 1 pour lab/07_phase3_gold_warmup.py."""

from __future__ import annotations

from datetime import date

from pyspark.ml.linalg import Vector
from pyspark.sql import SparkSession
from pyspark.sql.types import DateType, DoubleType, StringType, StructField, StructType


def test_warmup_daily_sales_summary(spark: SparkSession, load_lab) -> None:
    mod = load_lab("07_phase3_gold_warmup")
    schema = StructType(
        [
            StructField("order_date", DateType(), False),
            StructField("net_amount", DoubleType(), False),
            StructField("status", StringType(), False),
        ]
    )
    df = spark.createDataFrame(
        [
            (date(2026, 1, 2), 100.0, "completed"),
            (date(2026, 1, 1), 30.0, "completed"),
            (date(2026, 1, 1), 60.0, "completed"),
            (date(2026, 1, 1), 500.0, "returned"),
        ],
        schema=schema,
    )
    res = mod.daily_sales_summary(df)
    assert res.columns == [
        "order_date",
        "total_orders",
        "total_revenue",
        "avg_order_value",
    ]
    rows = [
        (r["order_date"], r["total_orders"], r["total_revenue"], r["avg_order_value"])
        for r in res.collect()
    ]
    assert rows == [
        (date(2026, 1, 1), 2, 90.0, 45.0),
        (date(2026, 1, 2), 1, 100.0, 100.0),
    ]


def test_warmup_assemble_customer_features(spark: SparkSession, load_lab) -> None:
    mod = load_lab("07_phase3_gold_warmup")
    df = spark.createDataFrame(
        [
            ("C1", 10, 3, "gold"),
            ("C2", 4, 1, "bronze"),
            ("C3", 25, 8, "platinum"),
        ],
        ["customer_id", "total_events", "product_views", "loyalty_tier"],
    )
    res = mod.assemble_customer_features(
        df,
        numeric_cols=["total_events", "product_views"],
        categorical_col="loyalty_tier",
    )
    assert "features" in res.columns
    rows = res.select("customer_id", "features").collect()
    assert len(rows) == 3
    for row in rows:
        assert isinstance(row["features"], Vector)
        assert len(row["features"]) >= 4
