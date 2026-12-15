"""Phase 3 (Gold — Datamart & ML) — Étape 2 : Construction des datamarts Gold et du pipeline ML.

Implémentez d'abord les quatre fonctions auxiliaires privées ``_step1``..``_step4``
une par une (en testant chacune avec
``uv run pytest tests/test_08_phase3_gold_pipeline.py -k step1`` jusqu'à ``step4``),
puis assemblez-les dans :func:`build_gold_layer`.
"""

from __future__ import annotations

import argparse
import importlib
import sys
from pathlib import Path

from pyspark.ml import Pipeline
from pyspark.sql import DataFrame, SparkSession

# Uniquement des variables clickstream + profil client — aucune colonne issue des commandes (zéro fuite de cible !)
ML_NUMERIC_FEATURES: list[str] = [
    "total_events",
    "product_views",
    "add_to_cart_events",
    "checkout_events",
    "error_events",
    "distinct_products_viewed",
    "total_bytes_sent",
]

ML_CATEGORICAL_FEATURES: list[str] = [
    "loyalty_tier",
    "customer_country",
]


def _step1_build_daily_kpis(
    silver_clickstream_df: DataFrame,
    silver_orders_df: DataFrame,
) -> DataFrame:
    """Étape 1 : Construit ``dm_daily_kpis`` via un FULL OUTER JOIN sur la date.

    Combine les totaux journaliers du clickstream (par ``event_date``) et des
    commandes (par ``order_date``) en remplaçant les valeurs manquantes par 0.

    Colonnes retournées (triées par ``kpi_date ASC``) :
    ``kpi_date, total_events, unique_visitors (countDistinct(ip)),
    completed_orders, total_revenue (arrondi à 2 déc.), avg_order_value (arrondi à 2 déc. ou 0.0),
    return_rate (round(returned / (completed + returned), 4) ou 0.0)``.
    """
    raise NotImplementedError("À FAIRE : implémenter _step1_build_daily_kpis")


def _step2_build_customer_360(
    silver_customers_df: DataFrame,
    silver_clickstream_df: DataFrame,
    silver_orders_df: DataFrame,
) -> DataFrame:
    """Étape 2 : Construit ``dm_customer_360`` avec ``silver_customers_df`` comme socle LEFT JOIN.

    Conserve tous les clients de ``silver_customers_df`` (en complétant les
    métriques clickstream et commandes par 0), calcule
    ``error_events = count(status >= 400)``, et définit
    ``is_repeat_buyer = 1`` si ``completed_orders >= 2`` sinon ``0``.

    Colonnes retournées :
    ``customer_id, customer_country, loyalty_tier, total_events, product_views,
    add_to_cart_events, checkout_events, error_events, distinct_products_viewed,
    total_bytes_sent, completed_orders, returned_orders, total_spend,
    avg_order_value, is_repeat_buyer``.
    """
    raise NotImplementedError("À FAIRE : implémenter _step2_build_customer_360")


def _step3_build_ml_pipeline() -> Pipeline:
    """Étape 3 : Construit un ``Pipeline`` PySpark ML non ajusté et sans fuite de cible.

    Étapes :
    1. ``StringIndexer(handleInvalid="keep")`` pour chaque colonne de
       :data:`ML_CATEGORICAL_FEATURES`.
    2. ``OneHotEncoder`` encodant ces colonnes indexées.
    3. ``VectorAssembler`` assemblant :data:`ML_NUMERIC_FEATURES` et les
       colonnes encodées dans ``"features"`` (aucune variable de commande !).
    4. ``LogisticRegression(labelCol="is_repeat_buyer", featuresCol="features", maxIter=20)``.
    """
    raise NotImplementedError("À FAIRE : implémenter _step3_build_ml_pipeline")


def _step4_train_and_evaluate_model(
    customer_360_df: DataFrame,
    pipeline: Pipeline,
    seed: int = 42,
) -> tuple[DataFrame, float]:
    """Étape 4 : Sépare train/test, ajuste le modèle, évalue le ROC-AUC et formate ``ml_predictions``.

    - Découper ``customer_360_df`` via ``randomSplit([0.8, 0.2], seed=seed)``.
    - Ajuster ``pipeline`` sur train puis transformer test.
    - Évaluer le ROC-AUC avec
      ``BinaryClassificationEvaluator(labelCol="is_repeat_buyer", metricName="areaUnderROC")``.
    - Extraire ``probability_repeat`` via la fonction native
      ``pyspark.ml.functions.vector_to_array("probability")[1]`` (sans UDF Python).
    - Retourner ``(predictions_df, test_auc)`` où ``predictions_df`` a les colonnes
      ``customer_id, is_repeat_buyer, prediction, probability_repeat``.
    """
    raise NotImplementedError("À FAIRE : implémenter _step4_train_and_evaluate_model")


def build_gold_layer(
    spark: SparkSession,
    silver_dir: str | Path,
    gold_output_dir: str | Path,
) -> dict[str, int | float]:
    """Assemble les étapes 1 à 4 et écrit les tables Plain Parquet Gold.

    Lisez ``silver_clickstream``, ``silver_orders`` et ``silver_customers``
    depuis ``silver_dir``, enchaînez ``_step1``..``_step4``, écrivez
    ``dm_daily_kpis``, ``dm_customer_360`` et ``ml_predictions`` en Plain
    Parquet sous ``gold_output_dir``, puis retournez :
    ``{"daily_kpis_rows": int, "customer_360_rows": int,
    "predictions_rows": int, "test_auc": float}``.
    """
    raise NotImplementedError("À FAIRE : implémenter build_gold_layer")


def main() -> None:
    """Point d'entrée CLI pour exécuter le pipeline Phase 3 Gold."""
    if str(Path(__file__).resolve().parent) not in sys.path:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
    setup = importlib.import_module("00_spark_setup")

    parser = argparse.ArgumentParser(
        description="Exécute le pipeline Datamart & ML Phase 3 Gold."
    )
    parser.add_argument(
        "--dataset",
        choices=("sample", "big"),
        default="sample",
        help="Jeu de données à traiter (par défaut : sample).",
    )
    parser.add_argument(
        "--silver-dir",
        type=Path,
        default=None,
        help="Remplace le dossier Parquet Silver en entrée.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Remplace le dossier de sortie Gold.",
    )
    args = parser.parse_args()

    out_root = setup.DEFAULT_OUTPUT_DIR / args.dataset
    silver_dir = args.silver_dir or (out_root / "silver")
    gold_out = args.output or (out_root / "gold")

    spark = setup.get_spark(app_name=f"phase3-gold-{args.dataset}")
    try:
        metrics = build_gold_layer(
            spark,
            silver_dir=silver_dir,
            gold_output_dir=gold_out,
        )
        print(f"Pipeline Gold ({args.dataset}) terminé : {metrics}")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
