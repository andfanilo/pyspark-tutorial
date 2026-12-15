"""Phase 2 (Silver — SparkSQL) — Étape 2 : Nettoyage, déduplication et jointures Silver.

Implémentez d'abord les quatre fonctions auxiliaires privées ``_step1``..``_step4``
une par une (en testant chacune avec
``uv run pytest tests/test_05_phase2_silver_pipeline.py -k step1`` jusqu'à ``step4``),
puis assemblez-les dans :func:`build_silver_layer`.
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
    """Étape 1 : Normalise ``customers.csv`` en table ``silver_customers``.

    Règles :
    - Nettoyer ``customer_id`` (exclure nul/vide) et nettoyer/mettre en minuscules ``email``.
    - Nettoyer et mettre en majuscules ``country``, en remplaçant ``"FRANCE"`` par ``"FR"``.
    - Nettoyer et mettre en minuscules ``loyalty_tier``.
    - Remplacer ``city`` nul ou vide par ``"Unknown"``.
    - Caster ``signup_date`` en ``DateType``.

    Colonnes retournées :
    ``customer_id, email, country, city, signup_date, loyalty_tier``.
    """
    raise NotImplementedError("À FAIRE : implémenter _step1_clean_customers")


def _step2_clean_products(products_df: DataFrame) -> DataFrame:
    """Étape 2 : Normalise ``products.csv`` (chaînes nettoyées et prix valides).

    Règles :
    - Supprimer les espaces en début/fin sur ``product_name``, ``category_name``
      et ``department_name``.
    - Caster ``product_id`` en ``int`` et ``unit_price`` en ``double``.
    - Ne conserver que les lignes avec ``product_id`` non nul et ``unit_price > 0``.

    Colonnes retournées :
    ``product_id, product_name, category_name, department_name, unit_price``.
    """
    raise NotImplementedError("À FAIRE : implémenter _step2_clean_products")


def _step3_clean_and_enrich_clickstream(
    bronze_df: DataFrame,
    clean_products_df: DataFrame,
    silver_customers_df: DataFrame,
) -> DataFrame:
    """Étape 3 : Filtre les bots, parse les timestamps et enrichit par LEFT JOIN.

    Règles :
    - Exclure les lignes dont ``user_agent`` contient un mot-clé de
      :data:`BOT_KEYWORDS` (insensible à la casse).
    - Parser ``event_ts_raw`` (``dd/MMM/yyyy:HH:mm:ss Z``) en ``event_ts``
      (``timestamp``) et ``event_date`` (``date``) avec ``TRY_TO_TIMESTAMP`` ;
      exclure les lignes où ``event_ts`` est nul.
    - Faire un **LEFT JOIN** avec ``clean_products_df`` sur ``product_id`` et un
      **LEFT JOIN** avec ``silver_customers_df`` sur ``customer_id`` afin de
      conserver les visites anonymes et les pages hors produit.

    Colonnes retournées :
    ``ip, customer_id, event_ts, event_date, method, path, status, bytes_sent,
    event_type, product_id, category_name, department_name, customer_country,
    loyalty_tier``.
    """
    raise NotImplementedError(
        "À FAIRE : implémenter _step3_clean_and_enrich_clickstream"
    )


def _step4_clean_and_enrich_orders(
    raw_orders_df: DataFrame,
    clean_products_df: DataFrame,
    silver_customers_df: DataFrame,
) -> DataFrame:
    """Étape 4 : Déduplique, valide et enrichit les commandes par INNER JOIN.

    Règles :
    - Appliquer ``trim`` sur ``order_id`` et ``customer_id``.
    - Normaliser ``status`` (trim + minuscules) et ne garder que :data:`VALID_ORDER_STATUSES`.
    - Garder ``quantity > 0`` et ``unit_price > 0`` (en conservant ``unit_price``
      issu de ``orders.jsonl`` — ne PAS l'écraser avec ``products.csv``).
    - Remplacer ``discount_pct`` nul par ``0.0`` et garder ``0.0 <= discount_pct <= 0.9``.
    - Parser ``order_timestamp`` en ``order_ts`` (``timestamp``) et
      ``order_date`` (``date``) avec ``TRY_TO_TIMESTAMP`` ; exclure les valeurs nulles.
    - Dédupliquer sur ``order_id`` seulement après le nettoyage et les filtres,
      pour qu'une copie corrompue d'une commande ne remplace jamais sa copie valide.
    - Faire un **INNER JOIN** avec ``silver_customers_df`` et ``clean_products_df``.
    - Calculer ``net_amount = round(quantity * unit_price * (1.0 - discount_pct), 2)``.

    Colonnes retournées :
    ``order_id, customer_id, product_id, product_name, category_name,
    department_name, quantity, unit_price, discount_pct, net_amount, order_ts,
    order_date, status, payment_method, customer_country, loyalty_tier``.
    """
    raise NotImplementedError("À FAIRE : implémenter _step4_clean_and_enrich_orders")


def build_silver_layer(
    spark: SparkSession,
    bronze_clickstream_dir: str | Path,
    raw_data_dir: str | Path,
    silver_output_dir: str | Path,
) -> dict[str, int]:
    """Assemble les étapes 1 à 4 et écrit les tables Plain Parquet Silver.

    Lisez le Parquet Bronze clickstream ainsi que ``customers.csv``, ``products.csv``
    et ``orders.jsonl`` depuis ``raw_data_dir``, enchaînez ``_step1``..``_step4``,
    écrivez les dossiers Plain Parquet ``silver_customers``, ``silver_orders`` et
    ``silver_clickstream`` sous ``silver_output_dir``, puis retournez :
    ``{"silver_clickstream_rows": int, "silver_orders_rows": int,
    "silver_customers_rows": int}``.
    """
    raise NotImplementedError("À FAIRE : implémenter build_silver_layer")


def main() -> None:
    """Point d'entrée CLI pour exécuter le pipeline Phase 2 Silver."""
    if str(Path(__file__).resolve().parent) not in sys.path:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
    setup = importlib.import_module("00_spark_setup")

    parser = argparse.ArgumentParser(
        description="Exécute le pipeline SparkSQL Phase 2 Silver."
    )
    parser.add_argument(
        "--dataset",
        choices=("sample", "big"),
        default="sample",
        help="Jeu de données à traiter (par défaut : sample).",
    )
    parser.add_argument(
        "--bronze-dir",
        type=Path,
        default=None,
        help="Remplace le dossier Parquet Bronze en entrée.",
    )
    parser.add_argument(
        "--raw-dir",
        type=Path,
        default=None,
        help="Remplace le dossier des fichiers bruts.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Remplace le dossier de sortie Silver.",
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
        print(f"Pipeline Silver ({args.dataset}) terminé : {metrics}")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
