"""Phase 3 (Gold — Datamart & ML) — Step 3: Mini graded challenge (features & models)."""

from __future__ import annotations

from pathlib import Path

from pyspark.sql import DataFrame, SparkSession


def engineer_behavioral_features(customer_360_df: DataFrame) -> DataFrame:
    """Add clickstream conversion and error ratio features without target leakage.

    Adds three ``double`` columns to ``customer_360_df`` using safe
    divide-by-zero guards (returning ``0.0`` when the denominator is ``<= 0``):
    - ``cart_per_view_ratio``: ``add_to_cart_events / product_views``
    - ``checkout_per_cart_ratio``: ``checkout_events / add_to_cart_events``
    - ``error_ratio``: ``error_events / total_events``

    Args:
        customer_360_df: Gold ``dm_customer_360`` DataFrame.

    Returns:
        DataFrame with all existing columns plus the three ratio columns.
    """
    raise NotImplementedError("TODO: implement engineer_behavioral_features")


def compare_ml_models(
    spark: SparkSession,
    customer_360_df: DataFrame,
    output_dir: str | Path,
    seed: int = 42,
) -> list[dict[str, object]]:
    """Train and compare ``LogisticRegression`` and ``RandomForestClassifier``.

    Applies :func:`engineer_behavioral_features`, splits ``[0.8, 0.2]`` with
    ``seed``, and trains both models strictly on clickstream + engineered ratio
    + customer profile features (zero order-derived leakage) to predict
    ``is_repeat_buyer``.

    Evaluates each model on the test set for:
    - ``roc_auc`` (``BinaryClassificationEvaluator(metricName="areaUnderROC")``)
    - ``pr_auc`` (``BinaryClassificationEvaluator(metricName="areaUnderPR")``)
    - ``accuracy`` (``MulticlassClassificationEvaluator(metricName="accuracy")``)

    Writes a Plain Parquet table at ``Path(output_dir) / "model_comparison"``
    with columns ``["model_name", "roc_auc", "pr_auc", "accuracy"]``.
    ``model_name`` is exactly ``"LogisticRegression"`` or
    ``"RandomForestClassifier"``.

    Args:
        spark: Active SparkSession.
        customer_360_df: Gold ``dm_customer_360`` DataFrame.
        output_dir: Directory under which ``model_comparison`` Parquet is written.
        seed: Random split and classifier seed.

    Returns:
        List of result dictionaries with keys ``model_name``, ``roc_auc``,
        ``pr_auc`` and ``accuracy``, sorted by ``roc_auc`` descending.
    """
    raise NotImplementedError("TODO: implement compare_ml_models")
