"""Tests Phase 1 (Bronze — RDD) Étape 3 pour lab/03_phase1_bronze_challenge.py."""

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


def test_challenge_detect_bot_traffic(
    spark: SparkSession,
    load_lab,
    sample_data_dir: Path,
) -> None:
    mod = load_lab("03_phase1_bronze_challenge")
    mini_rdd = spark.sparkContext.parallelize(MINI_LOGS, numSlices=1)
    assert mod.detect_bot_traffic(mini_rdd) == {
        "bot_requests": 2,
        "human_requests": 3,
        "bot_unique_ips": 1,
    }

    sample_rdd = spark.sparkContext.textFile(str(sample_data_dir / "access.log"))
    sample_res = mod.detect_bot_traffic(sample_rdd)
    assert sample_res["bot_requests"] > 100
    assert sample_res["human_requests"] > sample_res["bot_requests"]
    assert sample_res["bot_unique_ips"] >= 1


def test_challenge_hourly_error_rate(
    spark: SparkSession,
    load_lab,
    sample_data_dir: Path,
) -> None:
    mod = load_lab("03_phase1_bronze_challenge")
    mini_rdd = spark.sparkContext.parallelize(MINI_LOGS, numSlices=1)
    assert mod.hourly_error_rate(mini_rdd) == [
        ("2026-01-01 10", round(1 / 3, 4)),
        ("2026-01-01 11", 1.0),
    ]

    sample_rdd = spark.sparkContext.textFile(str(sample_data_dir / "access.log"))
    sample_rates = mod.hourly_error_rate(sample_rdd)
    assert len(sample_rates) > 24
    hours = [h for h, _ in sample_rates]
    assert hours == sorted(hours)
    assert all(0.0 <= rate <= 1.0 for _, rate in sample_rates)


def test_challenge_top_suspicious_ips(
    spark: SparkSession,
    load_lab,
    sample_data_dir: Path,
) -> None:
    mod = load_lab("03_phase1_bronze_challenge")
    mini_rdd = spark.sparkContext.parallelize(MINI_LOGS, numSlices=1)
    assert mod.top_suspicious_ips(mini_rdd, min_requests=2, top_k=5) == [
        ("45.33.12.10", 2, 1.0),
        ("192.168.1.10", 2, 0.0),
    ]

    sample_rdd = spark.sparkContext.textFile(str(sample_data_dir / "access.log"))
    sample_top = mod.top_suspicious_ips(sample_rdd, min_requests=10, top_k=5)
    assert 1 <= len(sample_top) <= 5
    for ip, total_reqs, err_rate in sample_top:
        assert isinstance(ip, str) and total_reqs >= 10
        assert 0.0 <= err_rate <= 1.0
    assert sample_top == sorted(sample_top, key=lambda x: (-x[2], -x[1], x[0]))
