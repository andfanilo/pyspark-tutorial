"""Phase 2 (Silver — SparkSQL) — Step 3: Mini graded challenge (windows & funnel)."""

from __future__ import annotations

from pyspark.sql import DataFrame, SparkSession


def customer_order_running_total(silver_orders_df: DataFrame) -> DataFrame:
    """Rank completed orders per customer and compute cumulative spend.

    Filter to ``status == "completed"``, partition by ``customer_id``, and
    order by ``(order_ts ASC, order_id ASC)`` to compute:
    - ``order_rank``: 1-based sequential order rank per customer (``row_number``).
    - ``cumulative_spend``: running sum of ``net_amount`` rounded to 2 decimals.

    Args:
        silver_orders_df: Cleaned Silver orders DataFrame.

    Returns:
        DataFrame with columns ``["customer_id", "order_id", "order_ts",
        "net_amount", "order_rank", "cumulative_spend"]``, ordered by
        ``customer_id ASC, order_rank ASC``.
    """
    raise NotImplementedError("TODO: implement customer_order_running_total")


def department_conversion_funnel(
    spark: SparkSession,
    silver_clickstream_df: DataFrame,
    silver_orders_df: DataFrame,
) -> DataFrame:
    """Build a per-department clickstream-to-order conversion funnel via SparkSQL.

    Aggregate non-null ``department_name`` metrics separately from
    ``silver_clickstream_df`` (``product_views`` where ``event_type = 'product_view'``
    and ``add_to_carts`` where ``event_type = 'add_to_cart'``) and from
    ``silver_orders_df`` (``completed_orders`` where ``status = 'completed'``),
    then combine with a **FULL OUTER JOIN** on ``department_name`` so
    click-only or order-only departments are never dropped.

    Fill missing counts with ``0`` and compute:
    ``cart_to_order_rate = round(completed_orders / add_to_carts, 4)`` when
    ``add_to_carts > 0`` else ``0.0``.

    Args:
        spark: Active SparkSession.
        silver_clickstream_df: Cleaned Silver clickstream DataFrame.
        silver_orders_df: Cleaned Silver orders DataFrame.

    Returns:
        DataFrame with columns ``["department_name", "product_views",
        "add_to_carts", "completed_orders", "cart_to_order_rate"]``,
        ordered by ``department_name ASC``.
    """
    raise NotImplementedError("TODO: implement department_conversion_funnel")


def top_product_per_department(silver_orders_df: DataFrame) -> DataFrame:
    """Find the #1 revenue-generating product in each department.

    Filter to ``status == "completed"``, aggregate ``total_revenue = round(sum(net_amount), 2)``
    by ``(department_name, product_id, product_name)``, and select the top
    product per ``department_name`` ordered by ``(total_revenue DESC, product_id ASC)``.

    Args:
        silver_orders_df: Cleaned Silver orders DataFrame.

    Returns:
        DataFrame with columns ``["department_name", "product_id",
        "product_name", "total_revenue"]``, ordered by ``department_name ASC``.
    """
    raise NotImplementedError("TODO: implement top_product_per_department")
