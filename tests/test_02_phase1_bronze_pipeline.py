"""Tests Phase 1 (Bronze — RDD) Étape 2 pour lab/02_phase1_bronze_pipeline.py."""

from __future__ import annotations

from pathlib import Path

from pyspark.sql import SparkSession

MINI_LOGS: list[str] = [
    '192.168.1.10 - C00001 [01/Jan/2026:10:05:12 +0000] "GET /product/245 HTTP/1.1" 200 1420 "-" "Mozilla/5.0 Chrome/120.0"',
    '192.168.1.10 - C00001 [01/Jan/2026:10:06:00 +0000] "POST /add_to_cart/245 HTTP/1.1" 200 512 "-" "Mozilla/5.0 Chrome/120.0"',
    '192.168.1.11 - - [01/Jan/2026:10:15:44 +0000] "GET /departments HTTP/1.1" 404 - "-" "Mozilla/5.0 Firefox/121.0"',
    "",
    "CORRUPT_LOG_ENTRY missing fields",
]


def test_step1_classify_path(load_lab) -> None:
    """Test unitaire Étape 1 : correspondance des chemins URL vers (event_type, product_id)."""
    mod = load_lab("02_phase1_bronze_pipeline")
    assert mod._step1_classify_path("/departments") == ("department_list", None)
    assert mod._step1_classify_path("/department/fitness/categories") == (
        "category_browse",
        None,
    )
    assert mod._step1_classify_path("/department/fitness/products") == (
        "category_browse",
        None,
    )
    assert mod._step1_classify_path("/categories/basketball/products") == (
        "category_browse",
        None,
    )
    assert mod._step1_classify_path("/product/245") == ("product_view", 245)
    assert mod._step1_classify_path("/add_to_cart/42") == ("add_to_cart", 42)
    assert mod._step1_classify_path("/checkout") == ("checkout", None)
    assert mod._step1_classify_path("/login") == ("auth", None)
    assert mod._step1_classify_path("/logout") == ("auth", None)
    assert mod._step1_classify_path("/support") == ("support", None)
    assert mod._step1_classify_path("/unknown/route") == ("other", None)


def test_step2_parse_log_line(load_lab) -> None:
    """Test unitaire Étape 2 : parsing d'une ligne Apache Combined Log et gestion des erreurs."""
    mod = load_lab("02_phase1_bronze_pipeline")

    parsed_view = mod._step2_parse_log_line(MINI_LOGS[0])
    assert parsed_view is not None
    assert parsed_view["ip"] == "192.168.1.10"
    assert parsed_view["customer_id"] == "C00001"
    assert parsed_view["method"] == "GET"
    assert parsed_view["path"] == "/product/245"
    assert parsed_view["status"] == 200
    assert parsed_view["bytes_sent"] == 1420
    assert parsed_view["event_type"] == "product_view"
    assert parsed_view["product_id"] == 245

    # La façade publique délègue proprement à _step2_parse_log_line
    assert mod.parse_log_line(MINI_LOGS[1])["event_type"] == "add_to_cart"

    parsed_anon = mod._step2_parse_log_line(MINI_LOGS[2])
    assert parsed_anon is not None
    assert parsed_anon["customer_id"] is None
    assert parsed_anon["bytes_sent"] == 0
    assert parsed_anon["event_type"] == "department_list"
    assert parsed_anon["product_id"] is None

    assert mod._step2_parse_log_line("") is None
    assert mod._step2_parse_log_line("CORRUPT_LOG_ENTRY") is None


def test_step3_split_valid_and_malformed(spark: SparkSession, load_lab) -> None:
    """Test unitaire Étape 3 : séparation RDD en (valid_records_rdd, malformed_lines_rdd)."""
    mod = load_lab("02_phase1_bronze_pipeline")
    raw_rdd = spark.sparkContext.parallelize(MINI_LOGS, numSlices=1)
    valid_rdd, malformed_rdd = mod._step3_split_valid_and_malformed(raw_rdd)

    valid_items = valid_rdd.collect()
    malformed_items = malformed_rdd.collect()
    assert len(valid_items) == 3
    assert all(isinstance(rec, dict) and "event_type" in rec for rec in valid_items)
    assert malformed_items == ["", "CORRUPT_LOG_ENTRY missing fields"]


def test_step4_write_bronze_parquet(
    spark: SparkSession,
    load_lab,
    tmp_path: Path,
) -> None:
    """Test unitaire Étape 4 : écriture des Parquet Bronze et quarantaine."""
    mod = load_lab("02_phase1_bronze_pipeline")
    valid_records = [
        {
            "ip": "192.168.1.10",
            "customer_id": "C00001",
            "event_ts_raw": "01/Jan/2026:10:05:12 +0000",
            "method": "GET",
            "path": "/product/245",
            "status": 200,
            "bytes_sent": 1420,
            "referer": "-",
            "user_agent": "Mozilla/5.0 Chrome/120.0",
            "event_type": "product_view",
            "product_id": 245,
        },
        {
            "ip": "192.168.1.11",
            "customer_id": None,
            "event_ts_raw": "01/Jan/2026:10:15:44 +0000",
            "method": "GET",
            "path": "/departments",
            "status": 404,
            "bytes_sent": 0,
            "referer": "-",
            "user_agent": "Mozilla/5.0 Firefox/121.0",
            "event_type": "department_list",
            "product_id": None,
        },
    ]
    valid_rdd = spark.sparkContext.parallelize(valid_records, numSlices=1)
    malformed_rdd = spark.sparkContext.parallelize(["CORRUPT_LINE"], numSlices=1)

    bronze_dir = tmp_path / "step4_bronze"
    quarantine_dir = tmp_path / "step4_quarantine"
    metrics = mod._step4_write_bronze_parquet(
        spark, valid_rdd, malformed_rdd, bronze_dir, quarantine_dir
    )

    assert metrics == {"total_lines": 3, "valid_rows": 2, "malformed_rows": 1}
    assert list(bronze_dir.glob("*.parquet"))
    assert list(quarantine_dir.glob("*.parquet"))
    assert spark.read.parquet(str(bronze_dir)).count() == 2
    assert spark.read.parquet(str(quarantine_dir)).columns == ["raw_line"]


def test_pipeline_build_bronze_clickstream_sample(
    spark: SparkSession,
    load_lab,
    sample_cache,
) -> None:
    """Test d'intégration du pipeline Bronze sur data/sample/access.log."""
    mod = load_lab("02_phase1_bronze_pipeline")
    bronze_dir, quarantine_dir, metrics = sample_cache.ensure_bronze()

    assert metrics["total_lines"] == 8000
    assert metrics["valid_rows"] > 7500
    assert metrics["malformed_rows"] > 0
    assert metrics["valid_rows"] + metrics["malformed_rows"] == metrics["total_lines"]

    assert list(bronze_dir.glob("*.parquet")), (
        "Les fichiers Parquet Bronze doivent être écrits"
    )
    assert list(quarantine_dir.glob("*.parquet")), (
        "Les fichiers Parquet de quarantaine doivent être écrits"
    )

    bronze_df = spark.read.parquet(str(bronze_dir))
    expected_cols = [field.name for field in mod.BRONZE_SCHEMA.fields]
    assert bronze_df.columns == expected_cols
    assert bronze_df.count() == metrics["valid_rows"]

    event_types = {
        r["event_type"] for r in bronze_df.select("event_type").distinct().collect()
    }
    assert {
        "product_view",
        "add_to_cart",
        "checkout",
        "department_list",
        "category_browse",
    }.issubset(event_types)

    quarantine_df = spark.read.parquet(str(quarantine_dir))
    assert quarantine_df.columns == ["raw_line"]
    assert quarantine_df.count() == metrics["malformed_rows"]
