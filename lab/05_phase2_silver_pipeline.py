"""Phase 2 (Silver — SparkSQL) — Step 2: Clean, deduplicate, and join into Silver Parquet.

Implement the four private helpers ``_step1``..``_step4`` one by one (testing
each with ``uv run pytest tests/test_05_phase2_silver_pipeline.py -k step1``
through ``step4``), then wire them together inside :func:`build_silver_layer`.
"""

from __future__ import annotations

import argparse
import importlib
import sys
from pathlib import Path

from pyspark.sql import DataFrame, SparkSession

VALID_ORDER_STATUSES: tuple[str, ...] = (
    "completed",
    "cancelled",
    "returned",
    "pending",
)

BOT_KEYWORDS: tuple[str, ...] = ("bot", "crawler", "spider", "curl")


def _step1_clean_customers(customers_df: DataFrame) -> DataFrame:
    """Step 1: Normalize ``customers.csv`` into ``silver_customers``.

    Rules:
    - Trim ``customer_id`` (drop null/blank) and trim/lowercase ``email``.
    - Trim & uppercase ``country``, mapping ``"FRANCE"`` -> ``"FR"``.
    - Trim & lowercase ``loyalty_tier``.
    - Coalesce null or blank ``city`` to ``"Unknown"``.
    - Cast ``signup_date`` to ``DateType``.

    Returns columns:
    ``customer_id, email, country, city, signup_date, loyalty_tier``.
    """
    raise NotImplementedError("TODO: implement _step1_clean_customers")


def _step2_clean_products(products_df: DataFrame) -> DataFrame:
    """Step 2: Normalize ``products.csv`` by trimming strings and filtering invalid prices.

    Rules:
    - Trim ``product_name``, ``category_name``, and ``department_name``.
    - Cast ``product_id`` to ``int`` and ``unit_price`` to ``double``.
    - Keep only rows with non-null ``product_id`` and ``unit_price > 0``.

    Returns columns:
    ``product_id, product_name, category_name, department_name, unit_price``.
    """
    raise NotImplementedError("TODO: implement _step2_clean_products")


def _step3_clean_and_enrich_clickstream(
    bronze_df: DataFrame,
    clean_products_df: DataFrame,
    silver_customers_df: DataFrame,
) -> DataFrame:
    """Step 3: Filter bots, parse timestamps, and LEFT JOIN catalog & customers.

    Rules:
    - Filter out rows where ``user_agent`` matches any keyword in
      :data:`BOT_KEYWORDS` (case-insensitive).
    - Parse ``event_ts_raw`` (``dd/MMM/yyyy:HH:mm:ss Z``) into ``event_ts``
      (``timestamp``) and ``event_date`` (``date``) using ``TRY_TO_TIMESTAMP``;
      drop rows where ``event_ts`` is null.
    - **LEFT JOIN** ``clean_products_df`` on ``product_id`` and **LEFT JOIN**
      ``silver_customers_df`` on ``customer_id`` so anonymous and non-product
      events are preserved.

    Returns columns:
    ``ip, customer_id, event_ts, event_date, method, path, status, bytes_sent,
    event_type, product_id, category_name, department_name, customer_country,
    loyalty_tier``.
    """
    raise NotImplementedError("TODO: implement _step3_clean_and_enrich_clickstream")


def _step4_clean_and_enrich_orders(
    raw_orders_df: DataFrame,
    clean_products_df: DataFrame,
    silver_customers_df: DataFrame,
) -> DataFrame:
    """Step 4: Deduplicate, validate, and INNER JOIN orders with products & customers.

    Rules:
    - Trim ``order_id`` and ``customer_id``.
    - Normalize ``status`` (trim + lower) and keep only :data:`VALID_ORDER_STATUSES`.
    - Keep ``quantity > 0`` and ``unit_price > 0`` (preserving ``unit_price``
      from ``orders.jsonl`` — do NOT overwrite with ``products.csv``).
    - Coalesce null ``discount_pct`` to ``0.0`` and keep ``0.0 <= discount_pct <= 0.9``.
    - Parse ``order_timestamp`` into ``order_ts`` (``timestamp``) and
      ``order_date`` (``date``) using ``TRY_TO_TIMESTAMP``; drop null timestamps.
    - Deduplicate on ``order_id`` only after cleaning and filtering, so a
      corrupt copy of an order can never replace its valid copy.
    - **INNER JOIN** ``silver_customers_df`` and ``clean_products_df``.
    - Compute ``net_amount = round(quantity * unit_price * (1.0 - discount_pct), 2)``.

    Returns columns:
    ``order_id, customer_id, product_id, product_name, category_name,
    department_name, quantity, unit_price, discount_pct, net_amount, order_ts,
    order_date, status, payment_method, customer_country, loyalty_tier``.
    """
    raise NotImplementedError("TODO: implement _step4_clean_and_enrich_orders")


def build_silver_layer(
    spark: SparkSession,
    bronze_clickstream_dir: str | Path,
    raw_data_dir: str | Path,
    silver_output_dir: str | Path,
) -> dict[str, int]:
    """Wire Steps 1–4 together and write Silver Plain Parquet tables.

    Read Bronze clickstream Parquet plus ``customers.csv``, ``products.csv``,
    and ``orders.jsonl`` from ``raw_data_dir``, compose ``_step1``..``_step4``,
    write ``silver_customers``, ``silver_orders``, and ``silver_clickstream``
    Plain Parquet directories under ``silver_output_dir``, and return:
    ``{"silver_clickstream_rows": int, "silver_orders_rows": int,
    "silver_customers_rows": int}``.
    """
    raise NotImplementedError("TODO: implement build_silver_layer")


def main() -> None:
    """CLI entrypoint for running the Phase 2 Silver pipeline."""
    if str(Path(__file__).resolve().parent) not in sys.path:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
    setup = importlib.import_module("00_spark_setup")

    parser = argparse.ArgumentParser(
        description="Run Phase 2 Silver SparkSQL pipeline."
    )
    parser.add_argument(
        "--dataset",
        choices=("sample", "big"),
        default="sample",
        help="Dataset to process (default: sample).",
    )
    parser.add_argument(
        "--bronze-dir", type=Path, default=None, help="Override Bronze Parquet dir."
    )
    parser.add_argument(
        "--raw-dir", type=Path, default=None, help="Override raw data dir."
    )
    parser.add_argument(
        "--output", type=Path, default=None, help="Override Silver output dir."
    )
    args = parser.parse_args()

    raw_dir = args.raw_dir or setup.resolve_dataset_dir(args.dataset)
    out_root = setup.DEFAULT_OUTPUT_DIR / args.dataset
    bronze_dir = args.bronze_dir or (out_root / "bronze" / "clickstream")
    silver_out = args.output or (out_root / "silver")

    spark = setup.get_spark(app_name=f"phase2-silver-{args.dataset}")
    try:
        metrics = build_silver_layer(
            spark,
            bronze_clickstream_dir=bronze_dir,
            raw_data_dir=raw_dir,
            silver_output_dir=silver_out,
        )
        print(f"Silver pipeline ({args.dataset}) complete: {metrics}")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
