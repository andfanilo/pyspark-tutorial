"""Tests Phase 1 (Bronze — RDD) Étape 1 pour lab/01_phase1_bronze_warmup.py."""

from __future__ import annotations

from pathlib import Path

from pyspark.sql import SparkSession

MINI_LOGS: list[str] = [
    '192.168.1.10 - C00001 [01/Jan/2026:10:05:12 +0000] "GET /product/245 HTTP/1.1" 200 1420 "-" "Mozilla/5.0 Chrome/120.0"',
    '192.168.1.10 - C00001 [01/Jan/2026:10:06:00 +0000] "POST /add_to_cart/245 HTTP/1.1" 200 512 "-" "Mozilla/5.0 Chrome/120.0"',
    '192.168.1.11 - - [01/Jan/2026:10:15:44 +0000] "GET /departments HTTP/1.1" 404 210 "-" "Mozilla/5.0 Firefox/121.0"',
    '45.33.12.10 - - [01/Jan/2026:11:01:02 +0000] "GET /product/245 HTTP/1.1" 503 128 "-" "Mozilla/5.0 (compatible; Googlebot/2.1)"',
    '45.33.12.10 - - [01/Jan/2026:11:02:02 +0000] "GET /checkout HTTP/1.1" 404 128 "-" "curl/8.4.0"',
    "",
    "CORRUPT_LOG_ENTRY missing fields",
]


def test_warmup_count_lines_and_non_empty(spark: SparkSession, load_lab) -> None:
    mod = load_lab("01_phase1_bronze_warmup")
    rdd = spark.sparkContext.parallelize(MINI_LOGS, numSlices=1)
    total, non_empty = mod.count_lines_and_non_empty(rdd)
    assert total == 7
    assert non_empty == 6


def test_warmup_extract_status_counts(spark: SparkSession, load_lab) -> None:
    mod = load_lab("01_phase1_bronze_warmup")
    rdd = spark.sparkContext.parallelize(MINI_LOGS, numSlices=1)
    counts = mod.extract_status_counts(rdd)
    assert counts == {200: 2, 404: 2, 503: 1}


def test_warmup_top_n_endpoints(spark: SparkSession, load_lab) -> None:
    mod = load_lab("01_phase1_bronze_warmup")
    rdd = spark.sparkContext.parallelize(MINI_LOGS, numSlices=1)
    top3 = mod.top_n_endpoints(rdd, n=3)
    assert top3 == [
        ("/product/245", 2),
        ("/add_to_cart/245", 1),
        ("/checkout", 1),
    ]


def test_warmup_unique_ip_count(
    spark: SparkSession, load_lab, sample_data_dir: Path
) -> None:
    mod = load_lab("01_phase1_bronze_warmup")
    mini_rdd = spark.sparkContext.parallelize(MINI_LOGS, numSlices=1)
    assert mod.unique_ip_count(mini_rdd) == 3

    sample_rdd = spark.sparkContext.textFile(str(sample_data_dir / "access.log"))
    assert mod.unique_ip_count(sample_rdd) > 50
