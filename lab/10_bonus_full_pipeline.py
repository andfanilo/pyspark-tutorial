"""Final Graded Bonus Challenge — Full End-to-End Product Demand & Return-Risk Pipeline.

Combines all three medallion layers in a single new business workflow:
1. Mini-Bronze (RDD): extract per-(customer, product) interest from raw ``access.log``.
2. Mini-Silver (SparkSQL): join product clickstream interest, cleaned orders, and catalog.
3. Mini-Gold (PySpark ML): cluster products with ``StandardScaler`` + ``KMeans`` and
   flag high-return-risk items.
"""

from __future__ import annotations

import argparse
import importlib
import sys
from pathlib import Path

from pyspark.sql import SparkSession

BONUS_CLUSTER_FEATURES: list[str] = [
    "total_views",
    "total_carts",
    "completed_units",
    "net_revenue",
    "return_rate",
]


def extract_product_interest_rdd(
    spark: SparkSession,
    raw_log_path: str | Path,
    bronze_out_dir: str | Path,
) -> int:
    """Mini-Bronze (RDD): aggregate authenticated human product views and carts.

    Reads ``raw_log_path`` via ``spark.sparkContext.textFile(...)``, parses
    valid log lines, filters out bots and anonymous requests
    (``customer_id is not None``), keeps ``event_type in ("product_view",
    "add_to_cart")`` with non-null ``product_id``, aggregates counts per
    ``(customer_id, product_id)`` using ``reduceByKey``, and writes Plain
    Parquet to ``bronze_out_dir`` with columns:
    ``customer_id (string), product_id (int), view_count (int), cart_count (int)``.

    Args:
        spark: Active SparkSession.
        raw_log_path: Path to raw ``access.log``.
        bronze_out_dir: Output directory for Mini-Bronze Parquet.

    Returns:
        Number of rows written to ``bronze_out_dir``.
    """
    raise NotImplementedError("TODO: implement extract_product_interest_rdd")


def build_silver_product_performance(
    spark: SparkSession,
    bronze_interest_dir: str | Path,
    raw_data_dir: str | Path,
    silver_out_dir: str | Path,
) -> int:
    """Mini-Silver (SparkSQL): combine product clickstream interest with cleaned orders.

    Aggregates Mini-Bronze interest per ``product_id`` (``total_views``,
    ``total_carts``) and cleaned orders per ``product_id`` (``completed_units``,
    ``returned_units``, ``net_revenue`` for completed orders). Clean orders as
    in ``05_phase2_silver_pipeline``: filter them, deduplicate them on
    ``order_id`` after filtering, and keep only orders whose trimmed
    ``customer_id`` exists in ``customers.csv`` (INNER JOIN).

    Combines both aggregates via **FULL OUTER JOIN** on ``product_id`` so
    products with clicks-only or orders-only are preserved, inner-joins cleaned
    ``products.csv``, and zero-fills missing metrics.

    Computes ``return_rate = round(returned_units / (completed_units + returned_units), 4)``
    (``0.0`` when denominator is 0).

    Writes Plain Parquet to ``silver_out_dir`` with columns:
    ``product_id, product_name, category_name, department_name, unit_price,
    total_views, total_carts, completed_units, returned_units, net_revenue,
    return_rate``.

    Args:
        spark: Active SparkSession.
        bronze_interest_dir: Path to Mini-Bronze product interest Parquet.
        raw_data_dir: Directory containing ``orders.jsonl``, ``customers.csv``,
            and ``products.csv``.
        silver_out_dir: Output directory for Mini-Silver Parquet.

    Returns:
        Number of rows written to ``silver_out_dir``.
    """
    raise NotImplementedError("TODO: implement build_silver_product_performance")


def build_gold_product_risk(
    spark: SparkSession,
    silver_product_dir: str | Path,
    gold_out_dir: str | Path,
    k: int = 3,
    seed: int = 42,
) -> dict[str, int]:
    """Mini-Gold (PySpark ML): cluster products and flag high-return-risk items.

    Trains a PySpark ML ``Pipeline`` with:
    1. ``VectorAssembler(inputCols=BONUS_CLUSTER_FEATURES, outputCol="raw_features")``
    2. ``StandardScaler(inputCol="raw_features", outputCol="features", withMean=True, withStd=True)``
    3. ``KMeans(k=k, seed=seed, featuresCol="features", predictionCol="cluster_id")``

    Adds:
    - ``cluster_id`` (``int``)
    - ``high_return_risk`` (``int``: ``1`` if ``return_rate >= 0.15`` and
      ``returned_units >= 1`` else ``0``)

    Writes Plain Parquet to ``gold_out_dir`` (dropping intermediate vector columns
    or keeping clean scalar schema including all Silver columns + ``cluster_id``
    + ``high_return_risk``).

    Args:
        spark: Active SparkSession.
        silver_product_dir: Path to Mini-Silver product performance Parquet.
        gold_out_dir: Output directory for Mini-Gold Parquet.
        k: Number of KMeans clusters (default ``3``).
        seed: Random seed for KMeans (default ``42``).

    Returns:
        Dictionary ``{"gold_rows": int, "num_clusters": int}``.
    """
    raise NotImplementedError("TODO: implement build_gold_product_risk")


def run_bonus_pipeline(
    spark: SparkSession,
    raw_data_dir: str | Path,
    bonus_output_dir: str | Path,
) -> dict[str, int]:
    """Orchestrate the full Mini-Bronze -> Mini-Silver -> Mini-Gold bonus pipeline.

    Writes outputs into:
    - ``Path(bonus_output_dir) / "bronze_product_interest"``
    - ``Path(bonus_output_dir) / "silver_product_performance"``
    - ``Path(bonus_output_dir) / "gold_product_risk"``

    Args:
        spark: Active SparkSession.
        raw_data_dir: Raw dataset directory (``sample`` or unpacked ``big``).
        bonus_output_dir: Base output directory for bonus Parquet layers.

    Returns:
        Dictionary ``{"bronze_rows": int, "silver_rows": int,
        "gold_rows": int, "num_clusters": int}``.
    """
    raise NotImplementedError("TODO: implement run_bonus_pipeline")


def main() -> None:
    """CLI entrypoint for running the Final Graded Bonus pipeline."""
    if str(Path(__file__).resolve().parent) not in sys.path:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
    setup = importlib.import_module("00_spark_setup")

    parser = argparse.ArgumentParser(
        description="Run Final Graded Bonus product demand & return-risk pipeline."
    )
    parser.add_argument(
        "--dataset",
        choices=("sample", "big"),
        default="sample",
        help="Dataset to process (default: sample).",
    )
    parser.add_argument(
        "--raw-dir", type=Path, default=None, help="Override raw data dir."
    )
    parser.add_argument(
        "--output", type=Path, default=None, help="Override bonus output dir."
    )
    args = parser.parse_args()

    raw_dir = args.raw_dir or setup.resolve_dataset_dir(args.dataset)
    bonus_out = args.output or (setup.DEFAULT_OUTPUT_DIR / args.dataset / "bonus")

    spark = setup.get_spark(app_name=f"bonus-product-risk-{args.dataset}")
    try:
        metrics = run_bonus_pipeline(
            spark,
            raw_data_dir=raw_dir,
            bonus_output_dir=bonus_out,
        )
        print(f"Bonus pipeline ({args.dataset}) complete: {metrics}")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
