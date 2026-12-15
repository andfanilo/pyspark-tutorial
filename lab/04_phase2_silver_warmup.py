"""Phase 2 (Silver — SparkSQL) — Étape 1 : Échauffement DataFrames et SparkSQL."""

from __future__ import annotations

from pyspark.sql import DataFrame, SparkSession


def summarize_orders_by_status(orders_df: DataFrame) -> DataFrame:
    """Normalise les statuts de commande et compte les commandes par statut.

    Normalisez ``status`` en supprimant les espaces superflus et en passant en
    minuscules, filtrez les statuts nuls ou vides, puis comptez par statut.

    Args:
        orders_df: DataFrame de commandes brut ou nettoyé contenant ``status``.

    Returns:
        DataFrame avec les colonnes ``["status", "order_count"]`` trié par
        ``status ASC``.
    """
    raise NotImplementedError("À FAIRE : implémenter summarize_orders_by_status")


def clean_products_df(products_df: DataFrame) -> DataFrame:
    """Nettoie le catalogue produits : nettoyage des chaînes, types et filtre de prix.

    Règles :
    - Caster ``product_id`` en ``int`` et ``unit_price`` en ``double``.
    - Supprimer les espaces en début/fin sur ``product_name``, ``category_name``
      et ``department_name``.
    - Exclure les lignes dont ``product_id`` est nul ou ``unit_price <= 0`` (ou nul).

    Args:
        products_df: DataFrame brut lu depuis ``products.csv``.

    Returns:
        DataFrame produits nettoyé.
    """
    raise NotImplementedError("À FAIRE : implémenter clean_products_df")


def revenue_by_department_sql(
    spark: SparkSession,
    orders_df: DataFrame,
    products_df: DataFrame,
) -> DataFrame:
    """Calcule le chiffre d'affaires brut complété par département via ``spark.sql(...)``.

    Enregistrez des vues temporaires pour les commandes et les produits nettoyés,
    puis exécutez une requête SparkSQL joignant les commandes complétées
    (``status`` nettoyé ``= 'completed'``, ``quantity > 0``, ``unit_price > 0``)
    aux produits nettoyés sur ``product_id``.

    ``gross_revenue = round(sum(o.quantity * o.unit_price), 2)``.

    Args:
        spark: SparkSession active.
        orders_df: DataFrame des commandes.
        products_df: DataFrame des produits (brut ou nettoyé).

    Returns:
        DataFrame avec les colonnes ``["department_name", "gross_revenue", "order_count"]``
        trié par ``gross_revenue DESC, department_name ASC``.
    """
    raise NotImplementedError("À FAIRE : implémenter revenue_by_department_sql")
