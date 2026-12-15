"""Phase 1 (Bronze — RDD) — Step 1: Warm-up manipulations on raw HTTP access logs.

All functions in this module must use PySpark RDD transformations and actions
(no DataFrames or SparkSQL yet).
"""

from __future__ import annotations

from pyspark import RDD


def count_lines_and_non_empty(rdd: RDD[str]) -> tuple[int, int]:
    """Count total lines and non-empty lines in a raw text RDD.

    A line is considered non-empty when ``line.strip() != ""``.

    Args:
        rdd: RDD of raw log lines read via ``spark.sparkContext.textFile(...)``.

    Returns:
        Tuple ``(total_lines, non_empty_lines)``.
    """
    raise NotImplementedError("TODO: implement count_lines_and_non_empty")


def extract_status_counts(rdd: RDD[str]) -> dict[int, int]:
    """Count occurrences of each HTTP status code across valid access log lines.

    Empty and malformed lines that do not match the Apache Combined Log format
    must be ignored.

    Args:
        rdd: RDD of raw log lines.

    Returns:
        Dictionary mapping integer HTTP status code (e.g. ``200``, ``404``)
        to its request count.
    """
    raise NotImplementedError("TODO: implement extract_status_counts")


def top_n_endpoints(rdd: RDD[str], n: int = 5) -> list[tuple[str, int]]:
    """Return the top ``n`` requested URL paths from valid access log lines.

    Empty and malformed lines must be ignored. Results are sorted by
    descending count, breaking ties alphabetically by path: ``(-count, path)``.

    Args:
        rdd: RDD of raw log lines.
        n: Maximum number of ``(path, count)`` pairs to return.

    Returns:
        List of up to ``n`` tuples ``(path, count)``.
    """
    raise NotImplementedError("TODO: implement top_n_endpoints")


def unique_ip_count(rdd: RDD[str]) -> int:
    """Count distinct client IP addresses across valid access log lines.

    Empty and malformed lines must be ignored.

    Args:
        rdd: RDD of raw log lines.

    Returns:
        Number of unique IP addresses.
    """
    raise NotImplementedError("TODO: implement unique_ip_count")
