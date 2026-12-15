"""Tests du défi bonus final noté pour lab/10_bonus_full_pipeline.py."""

from __future__ import annotations

from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import (
    DoubleType,
    IntegerType,
    StringType,
    StructField,
    StructType,
)


def test_bonus_silver_full_outer_join_edge_cases(
    spark: SparkSession,
    load_lab,
    tmp_path: Path,
) -> None:
    """Les produits avec clics seuls ou commandes seules sont conservés avec return_rate sûr."""
    mod = load_lab("10_bonus_full_pipeline")

    bronze_dir = tmp_path / "bronze_interest"
    spark.createDataFrame(
        [
            ("C00001", 10, 5, 2),  # clics + commandes
            ("C00001", 20, 3, 0),  # clics uniquement
        ],
        schema=StructType(
            [
                StructField("customer_id", StringType(), False),
                StructField("product_id", IntegerType(), False),
                StructField("view_count", IntegerType(), False),
                StructField("cart_count", IntegerType(), False),
            ]
        ),
    ).write.mode("overwrite").parquet(str(bronze_dir))

    raw_dir = tmp_path / "raw"
    raw_dir.mkdir()
    (raw_dir / "products.csv").write_text(
        "product_id,product_name,category_name,department_name,unit_price,is_active\n"
        "10,Item Ten,Cat A,Dept A,100.0,true\n"
        "20,Item Twenty,Cat A,Dept A,50.0,true\n"
        "30,Item Thirty,Cat B,Dept B,80.0,true\n",
        encoding="utf-8",
    )
    (raw_dir / "customers.csv").write_text(
        "customer_id,email,country,city,signup_date,loyalty_tier\n"
        "C00001,a@example.com,FR,Lyon,2025-01-01,gold\n",
        encoding="utf-8",
    )
    (raw_dir / "orders.jsonl").write_text(
        '{"order_id": "O1", "customer_id": "C00001", "product_id": 10, "quantity": 3, "unit_price": 100.0, "discount_pct": 0.0, "order_timestamp": "2026-01-10T10:00:00Z", "status": "completed", "payment_method": "card", "shipping_country": "FR"}\n'
        '{"order_id": "O2", "customer_id": "C00001", "product_id": 10, "quantity": 1, "unit_price": 100.0, "discount_pct": 0.0, "order_timestamp": "2026-01-11T10:00:00Z", "status": "returned", "payment_method": "card", "shipping_country": "FR"}\n'
        '{"order_id": "O3", "customer_id": "C00001", "product_id": 30, "quantity": 2, "unit_price": 80.0, "discount_pct": 0.1, "order_timestamp": "2026-01-12T10:00:00Z", "status": "completed", "payment_method": "card", "shipping_country": "FR"}\n',
        encoding="utf-8",
    )

    silver_dir = tmp_path / "silver_perf"
    rows_written = mod.build_silver_product_performance(
        spark, bronze_dir, raw_dir, silver_dir
    )
    assert rows_written == 3

    by_pid = {r["product_id"]: r for r in spark.read.parquet(str(silver_dir)).collect()}
    assert set(by_pid.keys()) == {10, 20, 30}
    assert by_pid[10]["return_rate"] == 0.25
    assert by_pid[20]["completed_units"] == 0 and by_pid[20]["return_rate"] == 0.0
    assert by_pid[30]["total_views"] == 0 and by_pid[30]["completed_units"] == 2
    assert by_pid[30]["net_revenue"] == 144.0


def test_bonus_gold_clustering_standalone(
    spark: SparkSession,
    load_lab,
    tmp_path: Path,
) -> None:
    """Le clustering KMeans et l'indicateur high_return_risk fonctionnent sur une petite table Silver."""
    mod = load_lab("10_bonus_full_pipeline")
    silver_dir = tmp_path / "silver_perf"
    gold_dir = tmp_path / "gold_risk"

    schema = StructType(
        [
            StructField("product_id", IntegerType(), False),
            StructField("product_name", StringType(), False),
            StructField("category_name", StringType(), False),
            StructField("department_name", StringType(), False),
            StructField("unit_price", DoubleType(), False),
            StructField("total_views", IntegerType(), False),
            StructField("total_carts", IntegerType(), False),
            StructField("completed_units", IntegerType(), False),
            StructField("returned_units", IntegerType(), False),
            StructField("net_revenue", DoubleType(), False),
            StructField("return_rate", DoubleType(), False),
        ]
    )
    spark.createDataFrame(
        [
            (1, "Winner A", "Cat", "Dept", 100.0, 200, 80, 60, 1, 6000.0, 0.0164),
            (2, "Winner B", "Cat", "Dept", 120.0, 180, 75, 55, 1, 6600.0, 0.0179),
            (3, "Risky A", "Cat", "Dept", 90.0, 100, 35, 10, 8, 900.0, 0.4444),
            (4, "Risky B", "Cat", "Dept", 85.0, 95, 30, 12, 9, 1020.0, 0.4286),
            (5, "Tail A", "Cat", "Dept", 40.0, 5, 1, 1, 0, 40.0, 0.0),
            (6, "Tail B", "Cat", "Dept", 35.0, 3, 0, 0, 0, 0.0, 0.0),
        ],
        schema=schema,
    ).write.mode("overwrite").parquet(str(silver_dir))

    metrics = mod.build_gold_product_risk(spark, silver_dir, gold_dir, k=3, seed=42)
    assert metrics == {"gold_rows": 6, "num_clusters": 3}

    gold_df = spark.read.parquet(str(gold_dir))
    risk_by_id = {r["product_id"]: r["high_return_risk"] for r in gold_df.collect()}
    assert risk_by_id[3] == 1 and risk_by_id[4] == 1
    assert risk_by_id[1] == 0 and risk_by_id[5] == 0


def test_bonus_full_pipeline_end_to_end_sample(
    spark: SparkSession,
    load_lab,
    sample_data_dir: Path,
    tmp_path: Path,
) -> None:
    """Pipeline complet Mini-Bronze (RDD) -> Mini-Silver (SparkSQL) -> Mini-Gold (KMeans) sur sample."""
    mod = load_lab("10_bonus_full_pipeline")
    bonus_dir = tmp_path / "bonus"

    metrics = mod.run_bonus_pipeline(spark, sample_data_dir, bonus_dir)

    assert metrics["bronze_rows"] > 500
    assert metrics["silver_rows"] > 300
    assert metrics["gold_rows"] == metrics["silver_rows"]
    assert metrics["num_clusters"] == 3

    for subdir in (
        "bronze_product_interest",
        "silver_product_performance",
        "gold_product_risk",
    ):
        assert list((bonus_dir / subdir).glob("*.parquet")), (
            f"Parquet manquant dans {subdir}"
        )

    bronze_df = spark.read.parquet(str(bonus_dir / "bronze_product_interest"))
    assert set(bronze_df.columns) == {
        "customer_id",
        "product_id",
        "view_count",
        "cart_count",
    }
    assert bronze_df.filter(F.col("customer_id").isNull()).count() == 0

    gold_df = spark.read.parquet(str(bonus_dir / "gold_product_risk"))
    assert {
        "product_id",
        "product_name",
        "category_name",
        "department_name",
        "unit_price",
        "total_views",
        "total_carts",
        "completed_units",
        "returned_units",
        "net_revenue",
        "return_rate",
        "cluster_id",
        "high_return_risk",
    }.issubset(set(gold_df.columns))

    clusters = {
        r["cluster_id"] for r in gold_df.select("cluster_id").distinct().collect()
    }
    assert clusters == {0, 1, 2}

    flagged = gold_df.filter(F.col("high_return_risk") == 1)
    assert flagged.count() >= 1
    assert (
        flagged.filter(
            (F.col("return_rate") < 0.15) | (F.col("returned_units") < 1)
        ).count()
        == 0
    )
