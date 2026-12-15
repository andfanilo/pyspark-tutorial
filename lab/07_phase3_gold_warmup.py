"""Phase 3 (Gold — Datamart & ML) — Step 1: Warm-up with rollups and ML transformers."""

from __future__ import annotations

from pyspark.sql import DataFrame


def daily_sales_summary(silver_orders_df: DataFrame) -> DataFrame:
    """Aggregate daily completed sales metrics from Silver orders.

    Filter to ``status == "completed"``, group by ``order_date``, and compute:
    - ``total_orders``: count of completed orders.
    - ``total_revenue``: ``round(sum(net_amount), 2)``.
    - ``avg_order_value``: ``round(avg(net_amount), 2)``.

    Args:
        silver_orders_df: Cleaned Silver orders DataFrame.

    Returns:
        DataFrame with columns ``["order_date", "total_orders",
        "total_revenue", "avg_order_value"]`` ordered by ``order_date ASC``.
    """
    raise NotImplementedError("TODO: implement daily_sales_summary")


def assemble_customer_features(
    customer_df: DataFrame,
    numeric_cols: list[str],
    categorical_col: str,
) -> DataFrame:
    """Encode a categorical column and assemble a PySpark ML ``features`` vector.

    Build and fit a ``pyspark.ml.Pipeline`` with:
    1. ``StringIndexer(inputCol=categorical_col, outputCol=..., handleInvalid="keep")``
    2. ``OneHotEncoder(inputCols=[...], outputCols=[...])``
    3. ``VectorAssembler(inputCols=numeric_cols + [encoded_col], outputCol="features")``

    Args:
        customer_df: Customer features DataFrame.
        numeric_cols: Numeric column names to include in the vector.
        categorical_col: Single categorical string column to index and one-hot encode.

    Returns:
        Transformed DataFrame containing a ``features`` ML Vector column.
    """
    raise NotImplementedError("TODO: implement assemble_customer_features")
