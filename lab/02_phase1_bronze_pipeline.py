"""Phase 1 (Bronze — RDD) — Étape 2 : Ingestion des logs bruts vers Bronze Parquet.

Implémentez d'abord les quatre fonctions auxiliaires privées ``_step1``..``_step4``
une par une (en testant chacune avec
``uv run pytest tests/test_02_phase1_bronze_pipeline.py -k step1`` jusqu'à ``step4``),
puis assemblez-les dans :func:`build_bronze_clickstream`.
"""

from __future__ import annotations

import argparse
import importlib
import re
import sys
from pathlib import Path
from typing import Any

from pyspark import RDD
from pyspark.sql import SparkSession
from pyspark.sql.types import IntegerType, StringType, StructField, StructType

# Format Apache Combined Log avec customer_id (ou '-') dans le 3e champ :
# 192.168.14.88 - C00042 [15/Jan/2026:14:22:09 +0000] "GET /product/245 HTTP/1.1" 200 1420 "-" "Mozilla/5.0 ..."
LOG_PATTERN: re.Pattern[str] = re.compile(
    r"^(?P<ip>\d{1,3}(?:\.\d{1,3}){3})\s+"
    r"\S+\s+"
    r"(?P<customer_id>\S+)\s+"
    r"\[(?P<event_ts_raw>[^\]]+)\]\s+"
    r'"(?P<method>[A-Z]+)\s+(?P<path>\S+)\s+HTTP/[\d.]+"\s+'
    r"(?P<status>\d{3})\s+"
    r"(?P<bytes_sent>\d+|-)\s+"
    r'"(?P<referer>[^"]*)"\s+'
    r'"(?P<user_agent>[^"]*)"$'
)

BRONZE_SCHEMA: StructType = StructType(
    [
        StructField("ip", StringType(), False),
        StructField("customer_id", StringType(), True),
        StructField("event_ts_raw", StringType(), False),
        StructField("method", StringType(), False),
        StructField("path", StringType(), False),
        StructField("status", IntegerType(), False),
        StructField("bytes_sent", IntegerType(), False),
        StructField("referer", StringType(), False),
        StructField("user_agent", StringType(), False),
        StructField("event_type", StringType(), False),
        StructField("product_id", IntegerType(), True),
    ]
)


def _step1_classify_path(path: str) -> tuple[str, int | None]:
    """Étape 1 : Associe un chemin URL ``path`` à ``(event_type, product_id)``.

    Règles de routage :
    - ``/departments`` -> ``("department_list", None)``
    - ``/department/{dept}/categories``, ``/department/{dept}/products``,
      ``/categories/{cat}/products`` -> ``("category_browse", None)``
    - ``/product/{id}`` -> ``("product_view", int(id))``
    - ``/add_to_cart/{id}`` -> ``("add_to_cart", int(id))``
    - ``/checkout`` -> ``("checkout", None)``
    - ``/login`` ou ``/logout`` -> ``("auth", None)``
    - ``/support`` -> ``("support", None)``
    - tout autre chemin -> ``("other", None)``
    """
    raise NotImplementedError("À FAIRE : implémenter _step1_classify_path")


def _step2_parse_log_line(line: str) -> dict[str, Any] | None:
    """Étape 2 : Parse une ligne Apache Combined Log en dictionnaire Bronze.

    Retourne ``None`` si ``line`` est vide ou ne correspond pas à :data:`LOG_PATTERN`.
    Convertit ``"-"`` dans ``customer_id`` en ``None``, ``"-"`` dans ``bytes_sent``
    en ``0``, caste ``status`` et ``bytes_sent`` en ``int``, et délègue la
    classification du chemin à :func:`_step1_classify_path`.
    """
    raise NotImplementedError("À FAIRE : implémenter _step2_parse_log_line")


def parse_log_line(line: str) -> dict[str, Any] | None:
    """Façade publique autour de :func:`_step2_parse_log_line`."""
    return _step2_parse_log_line(line)


def _step3_split_valid_and_malformed(
    raw_rdd: RDD[str],
) -> tuple[RDD[dict[str, Any]], RDD[str]]:
    """Étape 3 : Sépare les lignes brutes en ``(valid_records_rdd, malformed_lines_rdd)``.

    Utilisez ``.map`` et ``.filter`` sur le RDD avec :func:`_step2_parse_log_line`
    afin que chaque ligne valide devienne un dictionnaire dans ``valid_records_rdd``
    et chaque ligne vide ou malformée reste en chaîne brute dans ``malformed_lines_rdd``.
    """
    raise NotImplementedError("À FAIRE : implémenter _step3_split_valid_and_malformed")


def _step4_write_bronze_parquet(
    spark: SparkSession,
    valid_rdd: RDD[dict[str, Any]],
    malformed_rdd: RDD[str],
    bronze_output_dir: str | Path,
    quarantine_output_dir: str | Path | None = None,
) -> dict[str, int]:
    """Étape 4 : Écrit les enregistrements valides et la quarantaine en Plain Parquet.

    - Convertit ``valid_rdd`` en DataFrame avec :data:`BRONZE_SCHEMA` et écrit
      en Plain Parquet (``mode("overwrite")``) dans ``bronze_output_dir``.
    - Si ``quarantine_output_dir`` est fourni, écrit ``malformed_rdd`` en Plain
      Parquet avec une seule colonne chaîne ``raw_line``.
    - Retourne ``{"total_lines": int, "valid_rows": int, "malformed_rows": int}``
      tel que ``valid_rows + malformed_rows == total_lines``.
    """
    raise NotImplementedError("À FAIRE : implémenter _step4_write_bronze_parquet")


def build_bronze_clickstream(
    spark: SparkSession,
    raw_log_path: str | Path,
    bronze_output_dir: str | Path,
    quarantine_output_dir: str | Path | None = None,
) -> dict[str, int]:
    """Assemble les étapes 1 à 4 pour ingérer ``raw_log_path`` en Parquet Bronze.

    Lisez ``raw_log_path`` avec ``spark.sparkContext.textFile(...)``, puis
    enchaînez :func:`_step3_split_valid_and_malformed` et
    :func:`_step4_write_bronze_parquet`.
    """
    raise NotImplementedError("À FAIRE : implémenter build_bronze_clickstream")


def main() -> None:
    """Point d'entrée CLI pour exécuter le pipeline Phase 1 Bronze."""
    if str(Path(__file__).resolve().parent) not in sys.path:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
    setup = importlib.import_module("00_spark_setup")

    parser = argparse.ArgumentParser(
        description="Exécute le pipeline RDD Phase 1 Bronze."
    )
    parser.add_argument(
        "--dataset",
        choices=("sample", "big"),
        default="sample",
        help="Jeu de données à traiter (par défaut : sample).",
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=None,
        help="Remplace le chemin vers access.log brut.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Remplace le dossier Parquet Bronze de sortie.",
    )
    parser.add_argument(
        "--quarantine",
        type=Path,
        default=None,
        help="Remplace le dossier Parquet de quarantaine.",
    )
    args = parser.parse_args()

    data_dir = setup.resolve_dataset_dir(args.dataset)
    raw_log = args.input or (data_dir / "access.log")
    out_root = setup.DEFAULT_OUTPUT_DIR / args.dataset
    bronze_out = args.output or (out_root / "bronze" / "clickstream")
    quarantine_out = args.quarantine or (out_root / "bronze" / "quarantine")

    spark = setup.get_spark(app_name=f"phase1-bronze-{args.dataset}")
    try:
        metrics = build_bronze_clickstream(
            spark,
            raw_log_path=raw_log,
            bronze_output_dir=bronze_out,
            quarantine_output_dir=quarantine_out,
        )
        print(f"Pipeline Bronze ({args.dataset}) terminé : {metrics}")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
