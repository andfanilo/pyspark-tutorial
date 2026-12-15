"""Phase 2 (Silver — SparkSQL) — Step 1: Warm-up with DataFrames and SparkSQL."""

from __future__ import annotations

from pyspark.sql import DataFrame, SparkSession


def summarize_orders_by_status(orders_df: DataFrame) -> DataFrame:
    """Normalize order statuses and count orders per status.

    Normalize ``status`` by trimming whitespace and lowercasing, filter out
    null or empty statuses, and aggregate counts per status.

    Args:
        orders_df: Raw or cleaned orders DataFrame with a ``status`` column.

    Returns:
        DataFrame with columns ``["status", "order_count"]`` ordered by
        ``status ASC``.
    """
    raise NotImplementedError("TODO: implement summarize_orders_by_status")


def clean_products_df(products_df: DataFrame) -> DataFrame:
    """Clean raw products data by trimming strings, casting types, and filtering prices.

    Rules:
    - Cast ``product_id`` to ``int`` and ``unit_price`` to ``double``.
    - Trim leading/trailing whitespace on ``product_name``, ``category_name``,
      and ``department_name``.
    - Filter out rows where ``product_id`` is null or ``unit_price <= 0`` (or null).

    Args:
        products_df: Raw products DataFrame read from ``products.csv``.

    Returns:
        Cleaned products DataFrame.
    """
    raise NotImplementedError("TODO: implement clean_products_df")


def revenue_by_department_sql(
    spark: SparkSession,
    orders_df: DataFrame,
    products_df: DataFrame,
) -> DataFrame:
    """Compute completed gross revenue per department using ``spark.sql(...)``.

    Register temporary views for orders and cleaned products, then execute a
    SparkSQL query joining completed orders (trimmed/lowercased
    ``status = 'completed'``, ``quantity > 0``, ``unit_price > 0``) to cleaned
    products on ``product_id``.

    ``gross_revenue = round(sum(o.quantity * o.unit_price), 2)``.

    Args:
        spark: Active SparkSession.
        orders_df: Orders DataFrame.
        products_df: Products DataFrame (raw or cleaned).

    Returns:
        DataFrame with columns ``["department_name", "gross_revenue", "order_count"]``
        ordered by ``gross_revenue DESC, department_name ASC``.
    """
    raise NotImplementedError("TODO: implement revenue_by_department_sql")
