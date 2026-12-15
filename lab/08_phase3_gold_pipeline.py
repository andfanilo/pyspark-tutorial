"""Phase 3 (Gold — Datamart & ML) — Step 2: Build Gold datamarts and repeat-buyer ML pipeline.

Implement the four private helpers ``_step1``..``_step4`` one by one (testing
each with ``uv run pytest tests/test_08_phase3_gold_pipeline.py -k step1``
through ``step4``), then wire them together inside :func:`build_gold_layer`.
"""

from __future__ import annotations

import argparse
import importlib
import sys
from pathlib import Path

from pyspark.ml import Pipeline
from pyspark.sql import DataFrame, SparkSession

# Strictly clickstream + profile features — zero order-derived columns (no target leakage!)
ML_NUMERIC_FEATURES: list[str] = [
    "total_events",
    "product_views",
    "add_to_cart_events",
    "checkout_events",
    "error_events",
    "distinct_products_viewed",
    "total_bytes_sent",
]

ML_CATEGORICAL_FEATURES: list[str] = [
    "loyalty_tier",
    "customer_country",
]


def _step1_build_daily_kpis(
    silver_clickstream_df: DataFrame,
    silver_orders_df: DataFrame,
) -> DataFrame:
    """Step 1: Build ``dm_daily_kpis`` via FULL OUTER JOIN on date.

    Combines daily clickstream totals (by ``event_date``) and daily order
    metrics (by ``order_date``) with zero-filled missing values.

    Returns columns (ordered by ``kpi_date ASC``):
    ``kpi_date, total_events, unique_visitors (countDistinct(ip)),
    completed_orders, total_revenue (round 2), avg_order_value (round 2 or 0.0),
    return_rate (round(returned / (completed + returned), 4) or 0.0)``.
    """
    raise NotImplementedError("TODO: implement _step1_build_daily_kpis")


def _step2_build_customer_360(
    silver_customers_df: DataFrame,
    silver_clickstream_df: DataFrame,
    silver_orders_df: DataFrame,
) -> DataFrame:
    """Step 2: Build ``dm_customer_360`` with ``silver_customers_df`` as LEFT JOIN spine.

    Preserves every customer in ``silver_customers_df`` (zero-filling all
    clickstream and order metrics), sets ``error_events = count(status >= 400)``,
    and computes ``is_repeat_buyer = 1 if completed_orders >= 2 else 0``.

    Returns columns:
    ``customer_id, customer_country, loyalty_tier, total_events, product_views,
    add_to_cart_events, checkout_events, error_events, distinct_products_viewed,
    total_bytes_sent, completed_orders, returned_orders, total_spend,
    avg_order_value, is_repeat_buyer``.
    """
    raise NotImplementedError("TODO: implement _step2_build_customer_360")


def _step3_build_ml_pipeline() -> Pipeline:
    """Step 3: Construct an unfitted leak-free PySpark ML ``Pipeline``.

    Stages:
    1. ``StringIndexer(handleInvalid="keep")`` for each column in
       :data:`ML_CATEGORICAL_FEATURES`.
    2. ``OneHotEncoder`` encoding those indexed columns.
    3. ``VectorAssembler`` combining :data:`ML_NUMERIC_FEATURES` and the
       one-hot encoded columns into ``"features"`` (zero order-derived leakage!).
    4. ``LogisticRegression(labelCol="is_repeat_buyer", featuresCol="features", maxIter=20)``.
    """
    raise NotImplementedError("TODO: implement _step3_build_ml_pipeline")


def _step4_train_and_evaluate_model(
    customer_360_df: DataFrame,
    pipeline: Pipeline,
    seed: int = 42,
) -> tuple[DataFrame, float]:
    """Step 4: Split, fit, evaluate ROC-AUC, and format ``ml_predictions``.

    - Split ``customer_360_df`` with ``randomSplit([0.8, 0.2], seed=seed)``.
    - Fit ``pipeline`` on train and transform test.
    - Evaluate ROC-AUC with
      ``BinaryClassificationEvaluator(labelCol="is_repeat_buyer", metricName="areaUnderROC")``.
    - Extract ``probability_repeat`` via built-in
      ``pyspark.ml.functions.vector_to_array("probability")[1]`` (no Python UDF).
    - Return ``(predictions_df, test_auc)`` where ``predictions_df`` has columns
      ``customer_id, is_repeat_buyer, prediction, probability_repeat``.
    """
    raise NotImplementedError("TODO: implement _step4_train_and_evaluate_model")


def build_gold_layer(
    spark: SparkSession,
    silver_dir: str | Path,
    gold_output_dir: str | Path,
) -> dict[str, int | float]:
    """Wire Steps 1–4 together and write Gold Plain Parquet tables.

    Read ``silver_clickstream``, ``silver_orders``, and ``silver_customers``
    from ``silver_dir``, compose ``_step1``..``_step4``, write
    ``dm_daily_kpis``, ``dm_customer_360``, and ``ml_predictions`` Plain
    Parquet directories under ``gold_output_dir``, and return:
    ``{"daily_kpis_rows": int, "customer_360_rows": int,
    "predictions_rows": int, "test_auc": float}``.
    """
    raise NotImplementedError("TODO: implement build_gold_layer")


def main() -> None:
    """CLI entrypoint for running the Phase 3 Gold pipeline."""
    if str(Path(__file__).resolve().parent) not in sys.path:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
    setup = importlib.import_module("00_spark_setup")

    parser = argparse.ArgumentParser(
        description="Run Phase 3 Gold datamart & ML pipeline."
    )
    parser.add_argument(
        "--dataset",
        choices=("sample", "big"),
        default="sample",
        help="Dataset to process (default: sample).",
    )
    parser.add_argument(
        "--silver-dir", type=Path, default=None, help="Override Silver dir."
    )
    parser.add_argument(
        "--output", type=Path, default=None, help="Override Gold output dir."
    )
    args = parser.parse_args()

    out_root = setup.DEFAULT_OUTPUT_DIR / args.dataset
    silver_dir = args.silver_dir or (out_root / "silver")
    gold_out = args.output or (out_root / "gold")

    spark = setup.get_spark(app_name=f"phase3-gold-{args.dataset}")
    try:
        metrics = build_gold_layer(
            spark,
            silver_dir=silver_dir,
            gold_output_dir=gold_out,
        )
        print(f"Gold pipeline ({args.dataset}) complete: {metrics}")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
