"""Phase 1 (Bronze — RDD) — Step 2: Raw access log ingestion to Bronze Parquet.

Implement the four private helpers ``_step1``..``_step4`` one by one (testing
each with ``uv run pytest tests/test_02_phase1_bronze_pipeline.py -k step1``
through ``step4``), then wire them together inside
:func:`build_bronze_clickstream`.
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

# Apache Combined Log Format with customer_id (or '-') in the 3rd field:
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
    """Step 1: Map a URL ``path`` to ``(event_type, product_id)``.

    Route rules:
    - ``/departments`` -> ``("department_list", None)``
    - ``/department/{dept}/categories``, ``/department/{dept}/products``,
      ``/categories/{cat}/products`` -> ``("category_browse", None)``
    - ``/product/{id}`` -> ``("product_view", int(id))``
    - ``/add_to_cart/{id}`` -> ``("add_to_cart", int(id))``
    - ``/checkout`` -> ``("checkout", None)``
    - ``/login`` or ``/logout`` -> ``("auth", None)``
    - ``/support`` -> ``("support", None)``
    - anything else -> ``("other", None)``
    """
    raise NotImplementedError("TODO: implement _step1_classify_path")


def _step2_parse_log_line(line: str) -> dict[str, Any] | None:
    """Step 2: Parse one Apache Combined Log line into a Bronze record dict.

    Returns ``None`` if ``line`` is empty or does not match :data:`LOG_PATTERN`.
    Maps ``"-"`` in ``customer_id`` to ``None``, ``"-"`` in ``bytes_sent`` to
    ``0``, casts ``status`` and ``bytes_sent`` to ``int``, and delegates route
    classification to :func:`_step1_classify_path`.
    """
    raise NotImplementedError("TODO: implement _step2_parse_log_line")


def parse_log_line(line: str) -> dict[str, Any] | None:
    """Public wrapper around :func:`_step2_parse_log_line`."""
    return _step2_parse_log_line(line)


def _step3_split_valid_and_malformed(
    raw_rdd: RDD[str],
) -> tuple[RDD[dict[str, Any]], RDD[str]]:
    """Step 3: Split raw log lines into ``(valid_records_rdd, malformed_lines_rdd)``.

    Use RDD ``.map`` and ``.filter`` with :func:`_step2_parse_log_line` so each
    valid line becomes a parsed dict in ``valid_records_rdd`` and each empty or
    malformed line remains as a raw string in ``malformed_lines_rdd``.
    """
    raise NotImplementedError("TODO: implement _step3_split_valid_and_malformed")


def _step4_write_bronze_parquet(
    spark: SparkSession,
    valid_rdd: RDD[dict[str, Any]],
    malformed_rdd: RDD[str],
    bronze_output_dir: str | Path,
    quarantine_output_dir: str | Path | None = None,
) -> dict[str, int]:
    """Step 4: Write valid records and optional quarantine lines to Plain Parquet.

    - Convert ``valid_rdd`` to a DataFrame with :data:`BRONZE_SCHEMA` and write
      Plain Parquet (``mode("overwrite")``) to ``bronze_output_dir``.
    - If ``quarantine_output_dir`` is provided, write ``malformed_rdd`` to Plain
      Parquet with a single string column ``raw_line``.
    - Return ``{"total_lines": int, "valid_rows": int, "malformed_rows": int}``
      where ``valid_rows + malformed_rows == total_lines``.
    """
    raise NotImplementedError("TODO: implement _step4_write_bronze_parquet")


def build_bronze_clickstream(
    spark: SparkSession,
    raw_log_path: str | Path,
    bronze_output_dir: str | Path,
    quarantine_output_dir: str | Path | None = None,
) -> dict[str, int]:
    """Wire Steps 1–4 together to ingest ``raw_log_path`` into Bronze Parquet.

    Read ``raw_log_path`` with ``spark.sparkContext.textFile(...)``, then
    compose :func:`_step3_split_valid_and_malformed` and
    :func:`_step4_write_bronze_parquet`.
    """
    raise NotImplementedError("TODO: implement build_bronze_clickstream")


def main() -> None:
    """CLI entrypoint for running the Phase 1 Bronze pipeline."""
    if str(Path(__file__).resolve().parent) not in sys.path:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
    setup = importlib.import_module("00_spark_setup")

    parser = argparse.ArgumentParser(description="Run Phase 1 Bronze RDD pipeline.")
    parser.add_argument(
        "--dataset",
        choices=("sample", "big"),
        default="sample",
        help="Dataset to process (default: sample).",
    )
    parser.add_argument(
        "--input", type=Path, default=None, help="Override raw access.log path."
    )
    parser.add_argument(
        "--output", type=Path, default=None, help="Override Bronze Parquet dir."
    )
    parser.add_argument(
        "--quarantine",
        type=Path,
        default=None,
        help="Override quarantine Parquet dir.",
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
        print(f"Bronze pipeline ({args.dataset}) complete: {metrics}")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
