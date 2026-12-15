"""Phase 3 (Gold — Datamart & ML) — Étape 3 : Mini-défi noté (ingénierie de variables et modèles)."""

from __future__ import annotations

from pathlib import Path

from pyspark.sql import DataFrame, SparkSession


def engineer_behavioral_features(customer_360_df: DataFrame) -> DataFrame:
    """Ajoute des ratios comportementaux de conversion et d'erreur sans fuite de cible.

    Ajoute trois colonnes ``double`` à ``customer_360_df`` en protégeant chaque
    division par zéro (retourne ``0.0`` lorsque le dénominateur est ``<= 0``) :
    - ``cart_per_view_ratio`` : ``add_to_cart_events / product_views``
    - ``checkout_per_cart_ratio`` : ``checkout_events / add_to_cart_events``
    - ``error_ratio`` : ``error_events / total_events``

    Args:
        customer_360_df: DataFrame Gold ``dm_customer_360``.

    Returns:
        DataFrame contenant toutes les colonnes existantes plus les trois ratios.
    """
    raise NotImplementedError("À FAIRE : implémenter engineer_behavioral_features")


def compare_ml_models(
    spark: SparkSession,
    customer_360_df: DataFrame,
    output_dir: str | Path,
    seed: int = 42,
) -> list[dict[str, object]]:
    """Entraîne et compare ``LogisticRegression`` et ``RandomForestClassifier``.

    Applique :func:`engineer_behavioral_features`, découpe en ``[0.8, 0.2]``
    avec ``seed``, et entraîne les deux modèles uniquement sur les variables
    clickstream + ratios construits + profil client (zéro fuite issue des
    commandes) pour prédire ``is_repeat_buyer``.

    Évalue chaque modèle sur le jeu de test selon :
    - ``roc_auc`` (``BinaryClassificationEvaluator(metricName="areaUnderROC")``)
    - ``pr_auc`` (``BinaryClassificationEvaluator(metricName="areaUnderPR")``)
    - ``accuracy`` (``MulticlassClassificationEvaluator(metricName="accuracy")``)

    Écrit une table Plain Parquet dans ``Path(output_dir) / "model_comparison"``
    avec les colonnes ``["model_name", "roc_auc", "pr_auc", "accuracy"]``.
    ``model_name`` vaut exactement ``"LogisticRegression"`` ou
    ``"RandomForestClassifier"``.

    Args:
        spark: SparkSession active.
        customer_360_df: DataFrame Gold ``dm_customer_360``.
        output_dir: Dossier parent où écrire le Parquet ``model_comparison``.
        seed: Graine aléatoire pour le découpage et les classifieurs.

    Returns:
        Liste de dictionnaires de résultats avec les clés ``model_name``,
        ``roc_auc``, ``pr_auc`` et ``accuracy``, triés par ``roc_auc`` décroissant.
    """
    raise NotImplementedError("À FAIRE : implémenter compare_ml_models")
