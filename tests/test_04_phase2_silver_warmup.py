"""Tests Phase 2 (Silver — SparkSQL) Étape 1 pour lab/04_phase2_silver_warmup.py."""

from __future__ import annotations

from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def test_warmup_summarize_orders_by_status(spark: SparkSession, load_lab) -> None:
    mod = load_lab("04_phase2_silver_warmup")
    df = spark.createDataFrame(
        [
            ("ORD-1", "completed"),
            ("ORD-2", " COMPLETED "),
            ("ORD-3", "returned"),
            ("ORD-4", " Returned "),
            ("ORD-5", None),
            ("ORD-6", "   "),
        ],
        ["order_id", "status"],
    )
    res = mod.summarize_orders_by_status(df)
    assert res.columns == ["status", "order_count"]
    rows = [(r["status"], r["order_count"]) for r in res.collect()]
    assert rows == [("completed", 2), ("returned", 2)]


def test_warmup_clean_products_df(
    spark: SparkSession,
    load_lab,
    sample_data_dir: Path,
) -> None:
    mod = load_lab("04_phase2_silver_warmup")
    raw_products = spark.read.option("header", True).csv(
        str(sample_data_dir / "products.csv")
    )
    cleaned = mod.clean_products_df(raw_products)

    assert cleaned.count() == 1000
    assert dict(cleaned.dtypes)["product_id"] == "int"
    assert dict(cleaned.dtypes)["unit_price"] == "double"
    assert cleaned.filter(F.col("unit_price") <= 0).count() == 0
    padded = cleaned.filter(
        (F.col("category_name") != F.trim(F.col("category_name")))
        | (F.col("department_name") != F.trim(F.col("department_name")))
    )
    assert padded.count() == 0


def test_warmup_revenue_by_department_sql(
    spark: SparkSession,
    load_lab,
    sample_data_dir: Path,
) -> None:
    mod = load_lab("04_phase2_silver_warmup")
    raw_orders = spark.read.json(str(sample_data_dir / "orders.jsonl"))
    raw_products = spark.read.option("header", True).csv(
        str(sample_data_dir / "products.csv")
    )
    res = mod.revenue_by_department_sql(spark, raw_orders, raw_products)

    assert res.columns == ["department_name", "gross_revenue", "order_count"]
    rows = res.collect()
    assert len(rows) > 0
    revenues = [r["gross_revenue"] for r in rows]
    assert revenues == sorted(revenues, reverse=True)
    assert all(r["gross_revenue"] > 0 and r["order_count"] > 0 for r in rows)
