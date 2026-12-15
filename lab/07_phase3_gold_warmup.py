"""Phase 3 (Gold — Datamart & ML) — Étape 1 : Échauffement agrégations et transformeurs ML."""

from __future__ import annotations

from pyspark.sql import DataFrame


def daily_sales_summary(silver_orders_df: DataFrame) -> DataFrame:
    """Agrège les indicateurs journaliers de ventes complétées depuis Silver orders.

    Filtrez sur ``status == "completed"``, groupez par ``order_date`` et calculez :
    - ``total_orders`` : nombre de commandes complétées.
    - ``total_revenue`` : ``round(sum(net_amount), 2)``.
    - ``avg_order_value`` : ``round(avg(net_amount), 2)``.

    Args:
        silver_orders_df: DataFrame nettoyé des commandes Silver.

    Returns:
        DataFrame avec les colonnes ``["order_date", "total_orders",
        "total_revenue", "avg_order_value"]`` trié par ``order_date ASC``.
    """
    raise NotImplementedError("À FAIRE : implémenter daily_sales_summary")


def assemble_customer_features(
    customer_df: DataFrame,
    numeric_cols: list[str],
    categorical_col: str,
) -> DataFrame:
    """Encode une variable catégorielle et assemble un vecteur PySpark ML ``features``.

    Construisez et ajustez un ``pyspark.ml.Pipeline`` composé de :
    1. ``StringIndexer(inputCol=categorical_col, outputCol=..., handleInvalid="keep")``
    2. ``OneHotEncoder(inputCols=[...], outputCols=[...])``
    3. ``VectorAssembler(inputCols=numeric_cols + [encoded_col], outputCol="features")``

    Args:
        customer_df: DataFrame des caractéristiques clients.
        numeric_cols: Liste des colonnes numériques à inclure dans le vecteur.
        categorical_col: Nom de la colonne catégorielle à indexer puis encoder en one-hot.

    Returns:
        DataFrame transformé contenant une colonne vecteur ML ``features``.
    """
    raise NotImplementedError("À FAIRE : implémenter assemble_customer_features")
