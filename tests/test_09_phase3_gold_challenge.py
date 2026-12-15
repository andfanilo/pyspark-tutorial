"""Tests Phase 3 (Gold — Datamart & ML) Étape 3 pour lab/09_phase3_gold_challenge.py."""

from __future__ import annotations

from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.types import IntegerType, StringType, StructField, StructType


def test_challenge_engineer_behavioral_features(spark: SparkSession, load_lab) -> None:
    mod = load_lab("09_phase3_gold_challenge")
    schema = StructType(
        [
            StructField("customer_id", StringType(), False),
            StructField("total_events", IntegerType(), False),
            StructField("product_views", IntegerType(), False),
            StructField("add_to_cart_events", IntegerType(), False),
            StructField("checkout_events", IntegerType(), False),
            StructField("error_events", IntegerType(), False),
        ]
    )
    df = spark.createDataFrame(
        [
            ("C1", 20, 10, 4, 2, 1),
            ("C2", 0, 0, 0, 0, 0),  # division par zéro sécurisée -> doit retourner 0.0
        ],
        schema=schema,
    )
    res = mod.engineer_behavioral_features(df)
    rows = {r["customer_id"]: r for r in res.collect()}

    assert abs(rows["C1"]["cart_per_view_ratio"] - 0.4) < 1e-6
    assert abs(rows["C1"]["checkout_per_cart_ratio"] - 0.5) < 1e-6
    assert abs(rows["C1"]["error_ratio"] - 0.05) < 1e-6

    assert rows["C2"]["cart_per_view_ratio"] == 0.0
    assert rows["C2"]["checkout_per_cart_ratio"] == 0.0
    assert rows["C2"]["error_ratio"] == 0.0


def test_challenge_compare_ml_models(
    spark: SparkSession,
    load_lab,
    sample_cache,
    tmp_path: Path,
) -> None:
    challenge_mod = load_lab("09_phase3_gold_challenge")
    gold_dir, _ = sample_cache.ensure_gold()
    out_dir = tmp_path / "gold_compare"

    # Suppression des colonnes de commandes pour empêcher structurellement toute fuite de cible
    c360_df = spark.read.parquet(str(gold_dir / "dm_customer_360")).drop(
        "completed_orders",
        "total_spend",
        "avg_order_value",
        "returned_orders",
    )
    results = challenge_mod.compare_ml_models(spark, c360_df, out_dir, seed=42)

    assert len(results) == 2
    model_names = {r["model_name"] for r in results}
    assert model_names == {"LogisticRegression", "RandomForestClassifier"}
    assert results[0]["roc_auc"] >= results[1]["roc_auc"]
    assert results[0]["roc_auc"] >= 0.70

    for item in results:
        assert 0.0 <= float(item["roc_auc"]) <= 1.0
        assert 0.0 <= float(item["pr_auc"]) <= 1.0
        assert 0.0 <= float(item["accuracy"]) <= 1.0

    comp_dir = out_dir / "model_comparison"
    assert list(comp_dir.glob("*.parquet")), (
        "Le Parquet model_comparison doit être écrit"
    )
    comp_df = spark.read.parquet(str(comp_dir))
    assert set(comp_df.columns) == {"model_name", "roc_auc", "pr_auc", "accuracy"}
    assert comp_df.count() == 2
