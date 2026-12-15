"""Défi bonus final noté — Pipeline complet demande produit & risque de retour.

Enchaîne les trois couches médaillon sur un nouveau cas métier de bout en bout :
1. Mini-Bronze (RDD) : extraire l'intérêt par couple (client, produit) depuis ``access.log``.
2. Mini-Silver (SparkSQL) : croiser intérêt clickstream, commandes nettoyées et catalogue.
3. Mini-Gold (PySpark ML) : segmenter les produits avec ``StandardScaler`` + ``KMeans``
   et signaler les articles à fort risque de retour.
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
    """Mini-Bronze (RDD) : agrège les vues et ajouts au panier humains authentifiés.

    Lit ``raw_log_path`` via ``spark.sparkContext.textFile(...)``, parse les
    lignes valides, exclut les bots et les requêtes anonymes
    (``customer_id is not None``), conserve ``event_type in ("product_view",
    "add_to_cart")`` avec ``product_id`` non nul, agrège par
    ``(customer_id, product_id)`` avec ``reduceByKey``, et écrit en Plain
    Parquet dans ``bronze_out_dir`` avec les colonnes :
    ``customer_id (string), product_id (int), view_count (int), cart_count (int)``.

    Args:
        spark: SparkSession active.
        raw_log_path: Chemin vers le fichier brut ``access.log``.
        bronze_out_dir: Dossier de sortie du Parquet Mini-Bronze.

    Returns:
        Nombre de lignes écrites dans ``bronze_out_dir``.
    """
    raise NotImplementedError("À FAIRE : implémenter extract_product_interest_rdd")


def build_silver_product_performance(
    spark: SparkSession,
    bronze_interest_dir: str | Path,
    raw_data_dir: str | Path,
    silver_out_dir: str | Path,
) -> int:
    """Mini-Silver (SparkSQL) : combine l'intérêt clickstream et les commandes nettoyées.

    Agrège l'intérêt Mini-Bronze par ``product_id`` (``total_views``,
    ``total_carts``) et les commandes nettoyées par ``product_id``
    (``completed_units``, ``returned_units``, ``net_revenue`` des commandes
    complétées). Nettoie les commandes comme dans ``05_phase2_silver_pipeline`` :
    les filtre, les déduplique sur ``order_id`` après les filtres, et ne garde
    que les commandes dont le ``customer_id`` (après ``trim``) existe dans
    ``customers.csv`` (INNER JOIN).

    Combine les deux agrégats par un **FULL OUTER JOIN** sur ``product_id`` pour
    conserver les produits avec clics seuls ou commandes seules, fait un INNER
    JOIN sur ``products.csv`` nettoyé, et complète les métriques manquantes par 0.

    Calcule ``return_rate = round(returned_units / (completed_units + returned_units), 4)``
    (``0.0`` lorsque le dénominateur est nul).

    Écrit en Plain Parquet dans ``silver_out_dir`` avec les colonnes :
    ``product_id, product_name, category_name, department_name, unit_price,
    total_views, total_carts, completed_units, returned_units, net_revenue,
    return_rate``.

    Args:
        spark: SparkSession active.
        bronze_interest_dir: Chemin vers le Parquet Mini-Bronze.
        raw_data_dir: Dossier contenant ``orders.jsonl``, ``customers.csv``
            et ``products.csv``.
        silver_out_dir: Dossier de sortie du Parquet Mini-Silver.

    Returns:
        Nombre de lignes écrites dans ``silver_out_dir``.
    """
    raise NotImplementedError("À FAIRE : implémenter build_silver_product_performance")


def build_gold_product_risk(
    spark: SparkSession,
    silver_product_dir: str | Path,
    gold_out_dir: str | Path,
    k: int = 3,
    seed: int = 42,
) -> dict[str, int]:
    """Mini-Gold (PySpark ML) : segmente les produits et signale ceux à fort risque de retour.

    Entraîne un ``Pipeline`` PySpark ML composé de :
    1. ``VectorAssembler(inputCols=BONUS_CLUSTER_FEATURES, outputCol="raw_features")``
    2. ``StandardScaler(inputCol="raw_features", outputCol="features", withMean=True, withStd=True)``
    3. ``KMeans(k=k, seed=seed, featuresCol="features", predictionCol="cluster_id")``

    Ajoute :
    - ``cluster_id`` (``int``)
    - ``high_return_risk`` (``int`` : ``1`` si ``return_rate >= 0.15`` et
      ``returned_units >= 1``, sinon ``0``)

    Écrit en Plain Parquet dans ``gold_out_dir`` (en supprimant les colonnes
    vecteurs intermédiaires pour conserver un schéma scalaire propre incluant
    toutes les colonnes Silver + ``cluster_id`` + ``high_return_risk``).

    Args:
        spark: SparkSession active.
        silver_product_dir: Chemin vers le Parquet Mini-Silver.
        gold_out_dir: Dossier de sortie du Parquet Mini-Gold.
        k: Nombre de clusters KMeans (par défaut ``3``).
        seed: Graine aléatoire pour KMeans (par défaut ``42``).

    Returns:
        Dictionnaire ``{"gold_rows": int, "num_clusters": int}``.
    """
    raise NotImplementedError("À FAIRE : implémenter build_gold_product_risk")


def run_bonus_pipeline(
    spark: SparkSession,
    raw_data_dir: str | Path,
    bonus_output_dir: str | Path,
) -> dict[str, int]:
    """Orchestre le pipeline bonus complet Mini-Bronze -> Mini-Silver -> Mini-Gold.

    Écrit les sorties dans :
    - ``Path(bonus_output_dir) / "bronze_product_interest"``
    - ``Path(bonus_output_dir) / "silver_product_performance"``
    - ``Path(bonus_output_dir) / "gold_product_risk"``

    Args:
        spark: SparkSession active.
        raw_data_dir: Dossier des données brutes (``sample`` ou ``big`` décompressé).
        bonus_output_dir: Dossier parent des sorties Parquet du bonus.

    Returns:
        Dictionnaire ``{"bronze_rows": int, "silver_rows": int,
        "gold_rows": int, "num_clusters": int}``.
    """
    raise NotImplementedError("À FAIRE : implémenter run_bonus_pipeline")


def main() -> None:
    """Point d'entrée CLI pour exécuter le pipeline du défi bonus final."""
    if str(Path(__file__).resolve().parent) not in sys.path:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
    setup = importlib.import_module("00_spark_setup")

    parser = argparse.ArgumentParser(
        description="Exécute le pipeline bonus final demande produit & risque de retour."
    )
    parser.add_argument(
        "--dataset",
        choices=("sample", "big"),
        default="sample",
        help="Jeu de données à traiter (par défaut : sample).",
    )
    parser.add_argument(
        "--raw-dir",
        type=Path,
        default=None,
        help="Remplace le dossier des données brutes.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Remplace le dossier de sortie du bonus.",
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
        print(f"Pipeline bonus ({args.dataset}) terminé : {metrics}")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
