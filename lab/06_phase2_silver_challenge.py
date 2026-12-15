"""Phase 2 (Silver — SparkSQL) — Étape 3 : Mini-défi noté (fenêtres analytiques et tunnel)."""

from __future__ import annotations

from pyspark.sql import DataFrame, SparkSession


def customer_order_running_total(silver_orders_df: DataFrame) -> DataFrame:
    """Classe les commandes complétées par client et calcule le cumul des dépenses.

    Filtrez sur ``status == "completed"``, partitionnez par ``customer_id`` et
    triez par ``(order_ts ASC, order_id ASC)`` pour calculer :
    - ``order_rank`` : rang séquentiel commençant à 1 par client (``row_number``).
    - ``cumulative_spend`` : somme cumulée de ``net_amount`` arrondie à 2 décimales.

    Args:
        silver_orders_df: DataFrame nettoyé des commandes Silver.

    Returns:
        DataFrame avec les colonnes ``["customer_id", "order_id", "order_ts",
        "net_amount", "order_rank", "cumulative_spend"]``, trié par
        ``customer_id ASC, order_rank ASC``.
    """
    raise NotImplementedError("À FAIRE : implémenter customer_order_running_total")


def department_conversion_funnel(
    spark: SparkSession,
    silver_clickstream_df: DataFrame,
    silver_orders_df: DataFrame,
) -> DataFrame:
    """Construit un tunnel de conversion clickstream -> commande par département en SparkSQL.

    Agrégez séparément (en excluant ``department_name IS NULL``) les métriques
    de ``silver_clickstream_df`` (``product_views`` où ``event_type = 'product_view'``
    et ``add_to_carts`` où ``event_type = 'add_to_cart'``) et celles de
    ``silver_orders_df`` (``completed_orders`` où ``status = 'completed'``),
    puis combinez-les par un **FULL OUTER JOIN** sur ``department_name`` afin de
    ne perdre aucun département présent uniquement dans les clics ou les commandes.

    Remplacez les compteurs manquants par ``0`` et calculez :
    ``cart_to_order_rate = round(completed_orders / add_to_carts, 4)`` si
    ``add_to_carts > 0``, sinon ``0.0``.

    Args:
        spark: SparkSession active.
        silver_clickstream_df: DataFrame nettoyé Silver clickstream.
        silver_orders_df: DataFrame nettoyé Silver orders.

    Returns:
        DataFrame avec les colonnes ``["department_name", "product_views",
        "add_to_carts", "completed_orders", "cart_to_order_rate"]``,
        trié par ``department_name ASC``.
    """
    raise NotImplementedError("À FAIRE : implémenter department_conversion_funnel")


def top_product_per_department(silver_orders_df: DataFrame) -> DataFrame:
    """Identifie le produit numéro 1 en chiffre d'affaires dans chaque département.

    Filtrez sur ``status == "completed"``, agrégez
    ``total_revenue = round(sum(net_amount), 2)`` par
    ``(department_name, product_id, product_name)``, puis sélectionnez le
    meilleur produit par ``department_name`` trié par
    ``(total_revenue DESC, product_id ASC)``.

    Args:
        silver_orders_df: DataFrame nettoyé des commandes Silver.

    Returns:
        DataFrame avec les colonnes ``["department_name", "product_id",
        "product_name", "total_revenue"]``, trié par ``department_name ASC``.
    """
    raise NotImplementedError("À FAIRE : implémenter top_product_per_department")
