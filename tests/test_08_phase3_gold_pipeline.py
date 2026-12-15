"""Tests Phase 3 (Gold — Datamart & ML) Étape 2 pour lab/08_phase3_gold_pipeline.py."""

from __future__ import annotations

from datetime import date

from pyspark.ml import Pipeline
from pyspark.ml.classification import LogisticRegression
from pyspark.ml.feature import VectorAssembler
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import (
    DateType,
    DoubleType,
    IntegerType,
    StringType,
    StructField,
    StructType,
)


def test_step1_build_daily_kpis(spark: SparkSession, load_lab) -> None:
    """Test unitaire Étape 1 : FULL OUTER JOIN sur la date, zéros et return_rate sûr."""
    mod = load_lab("08_phase3_gold_pipeline")

    clicks_df = spark.createDataFrame(
        [
            (date(2026, 1, 1), "10.0.0.1"),
            (date(2026, 1, 1), "10.0.0.1"),
            (date(2026, 1, 1), "10.0.0.2"),
            (date(2026, 1, 2), "10.0.0.3"),  # jour avec clics uniquement
        ],
        schema=StructType(
            [
                StructField("event_date", DateType(), False),
                StructField("ip", StringType(), False),
            ]
        ),
    )
    orders_df = spark.createDataFrame(
        [
            (date(2026, 1, 1), "completed", 100.0),
            (date(2026, 1, 1), "completed", 50.0),
            (date(2026, 1, 1), "returned", 40.0),
            (date(2026, 1, 3), "completed", 80.0),  # jour avec commandes uniquement
        ],
        schema=StructType(
            [
                StructField("order_date", DateType(), False),
                StructField("status", StringType(), False),
                StructField("net_amount", DoubleType(), False),
            ]
        ),
    )

    res = mod._step1_build_daily_kpis(clicks_df, orders_df)
    assert res.columns == [
        "kpi_date",
        "total_events",
        "unique_visitors",
        "completed_orders",
        "total_revenue",
        "avg_order_value",
        "return_rate",
    ]
    by_day = {r["kpi_date"]: r for r in res.collect()}
    assert set(by_day.keys()) == {date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 3)}

    d1 = by_day[date(2026, 1, 1)]
    assert d1["total_events"] == 3 and d1["unique_visitors"] == 2
    assert d1["completed_orders"] == 2 and d1["total_revenue"] == 150.0
    assert d1["avg_order_value"] == 75.0 and d1["return_rate"] == round(1 / 3, 4)

    d2 = by_day[date(2026, 1, 2)]
    assert (
        d2["completed_orders"] == 0
        and d2["avg_order_value"] == 0.0
        and d2["return_rate"] == 0.0
    )

    d3 = by_day[date(2026, 1, 3)]
    assert (
        d3["total_events"] == 0
        and d3["completed_orders"] == 1
        and d3["total_revenue"] == 80.0
    )


def test_step2_build_customer_360(spark: SparkSession, load_lab) -> None:
    """Test unitaire Étape 2 : le socle LEFT JOIN conserve les clients inactifs et calcule la cible."""
    mod = load_lab("08_phase3_gold_pipeline")

    customers_df = spark.createDataFrame(
        [
            ("C1", "FR", "gold"),
            ("C2", "DE", "bronze"),  # client inactif : 0 clic, 0 commande
        ],
        ["customer_id", "country", "loyalty_tier"],
    )
    clicks_df = spark.createDataFrame(
        [
            ("C1", "product_view", 10, 200, 1000),
            ("C1", "product_view", 20, 200, 800),
            ("C1", "add_to_cart", 10, 200, 500),
            ("C1", "checkout", None, 500, 200),
        ],
        schema=StructType(
            [
                StructField("customer_id", StringType(), True),
                StructField("event_type", StringType(), False),
                StructField("product_id", IntegerType(), True),
                StructField("status", IntegerType(), False),
                StructField("bytes_sent", IntegerType(), False),
            ]
        ),
    )
    orders_df = spark.createDataFrame(
        [
            ("C1", "completed", 100.0),
            ("C1", "completed", 50.0),
            ("C1", "returned", 30.0),
        ],
        schema=StructType(
            [
                StructField("customer_id", StringType(), False),
                StructField("status", StringType(), False),
                StructField("net_amount", DoubleType(), False),
            ]
        ),
    )

    res = mod._step2_build_customer_360(customers_df, clicks_df, orders_df)
    assert "customer_country" in res.columns
    assert "loyalty_tier" in res.columns
    by_id = {r["customer_id"]: r for r in res.collect()}
    assert set(by_id.keys()) == {"C1", "C2"}

    c1 = by_id["C1"]
    assert c1["customer_country"] == "FR"
    assert c1["loyalty_tier"] == "gold"
    assert c1["total_events"] == 4
    assert c1["product_views"] == 2
    assert c1["add_to_cart_events"] == 1
    assert c1["checkout_events"] == 1
    assert c1["error_events"] == 1
    assert c1["distinct_products_viewed"] == 2
    assert c1["total_bytes_sent"] == 2500
    assert c1["completed_orders"] == 2
    assert c1["returned_orders"] == 1
    assert c1["total_spend"] == 150.0
    assert c1["avg_order_value"] == 75.0
    assert c1["is_repeat_buyer"] == 1

    c2 = by_id["C2"]
    assert c2["customer_country"] == "DE"
    assert c2["loyalty_tier"] == "bronze"
    assert c2["total_events"] == 0
    assert c2["completed_orders"] == 0
    assert c2["total_spend"] == 0.0
    assert c2["is_repeat_buyer"] == 0


def test_step3_build_ml_pipeline(load_lab) -> None:
    """Test unitaire Étape 3 : structure du Pipeline ML sans fuite de cible."""
    mod = load_lab("08_phase3_gold_pipeline")
    pipeline = mod._step3_build_ml_pipeline()
    assert isinstance(pipeline, Pipeline)

    stages = pipeline.getStages()
    assert any(isinstance(s, LogisticRegression) for s in stages)
    assemblers = [s for s in stages if isinstance(s, VectorAssembler)]
    assert len(assemblers) == 1
    input_cols = set(assemblers[0].getInputCols())
    # Vérifie l'absence totale de variables issues des commandes dans le VectorAssembler
    forbidden = {
        "completed_orders",
        "returned_orders",
        "total_spend",
        "avg_order_value",
        "is_repeat_buyer",
    }
    assert input_cols.isdisjoint(forbidden), (
        f"Fuite de cible détectée : {input_cols & forbidden}"
    )
    assert set(mod.ML_NUMERIC_FEATURES).issubset(input_cols)


def test_step4_train_and_evaluate_model(spark: SparkSession, load_lab) -> None:
    """Test unitaire Étape 4 : entraînement/évaluation et format de ml_predictions."""
    mod = load_lab("08_phase3_gold_pipeline")
    rows = []
    for i in range(40):
        high = i % 2 == 0
        rows.append(
            (
                f"C{i:03d}",
                "FR" if high else "DE",
                "gold" if high else "bronze",
                30 + (i % 5) if high else 4 + (i % 3),
                12 if high else 1,
                5 if high else 0,
                3 if high else 0,
                0 if high else 2,
                8 if high else 1,
                25000 if high else 3000,
                1 if high else 0,
            )
        )
    schema = StructType(
        [
            StructField("customer_id", StringType(), False),
            StructField("customer_country", StringType(), False),
            StructField("loyalty_tier", StringType(), False),
            StructField("total_events", IntegerType(), False),
            StructField("product_views", IntegerType(), False),
            StructField("add_to_cart_events", IntegerType(), False),
            StructField("checkout_events", IntegerType(), False),
            StructField("error_events", IntegerType(), False),
            StructField("distinct_products_viewed", IntegerType(), False),
            StructField("total_bytes_sent", IntegerType(), False),
            StructField("is_repeat_buyer", IntegerType(), False),
        ]
    )
    df = spark.createDataFrame(rows, schema=schema)
    pipeline = mod._step3_build_ml_pipeline()
    preds_df, auc = mod._step4_train_and_evaluate_model(df, pipeline, seed=42)

    assert preds_df.columns == [
        "customer_id",
        "is_repeat_buyer",
        "prediction",
        "probability_repeat",
    ]
    assert preds_df.count() > 0
    assert 0.8 <= auc <= 1.0
    assert (
        preds_df.filter(
            F.col("probability_repeat").isNull()
            | (F.col("probability_repeat") < 0.0)
            | (F.col("probability_repeat") > 1.0)
        ).count()
        == 0
    )


def test_pipeline_build_gold_layer_sample(
    spark: SparkSession,
    sample_cache,
) -> None:
    """Test d'intégration Bronze -> Silver -> Gold sur data/sample/."""
    gold_dir, metrics = sample_cache.ensure_gold()

    assert metrics["daily_kpis_rows"] == 31
    assert metrics["customer_360_rows"] == 300
    assert metrics["predictions_rows"] > 0
    assert metrics["test_auc"] >= 0.70

    for table in ("dm_daily_kpis", "dm_customer_360", "ml_predictions"):
        assert list((gold_dir / table).glob("*.parquet")), (
            f"Parquet manquant pour {table}"
        )

    kpis_df = spark.read.parquet(str(gold_dir / "dm_daily_kpis"))
    assert set(kpis_df.columns) == {
        "kpi_date",
        "total_events",
        "unique_visitors",
        "completed_orders",
        "total_revenue",
        "avg_order_value",
        "return_rate",
    }
    assert (
        kpis_df.filter(
            (F.col("return_rate") < 0.0) | (F.col("return_rate") > 1.0)
        ).count()
        == 0
    )

    c360_df = spark.read.parquet(str(gold_dir / "dm_customer_360"))
    assert c360_df.count() == 300
    assert {
        "customer_id",
        "customer_country",
        "loyalty_tier",
        "total_events",
        "product_views",
        "add_to_cart_events",
        "checkout_events",
        "error_events",
        "distinct_products_viewed",
        "total_bytes_sent",
        "completed_orders",
        "returned_orders",
        "total_spend",
        "avg_order_value",
        "is_repeat_buyer",
    }.issubset(set(c360_df.columns))

    preds_df = spark.read.parquet(str(gold_dir / "ml_predictions"))
    assert set(preds_df.columns) == {
        "customer_id",
        "is_repeat_buyer",
        "prediction",
        "probability_repeat",
    }
    assert (
        preds_df.filter(
            F.col("probability_repeat").isNull()
            | (F.col("probability_repeat") < 0.0)
            | (F.col("probability_repeat") > 1.0)
        ).count()
        == 0
    )
