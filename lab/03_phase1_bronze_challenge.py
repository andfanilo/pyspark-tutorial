"""Phase 1 (Bronze — RDD) — Step 3: Mini graded challenge (bot & error audit).

Implement all analytics using pure PySpark RDD transformations and actions.
Malformed log lines must be ignored (excluded from all counts and denominators).
Both :func:`hourly_error_rate` and :func:`top_suspicious_ips` operate on all
valid log lines (including bot traffic).
"""

from __future__ import annotations

from pyspark import RDD

BOT_KEYWORDS: tuple[str, ...] = ("bot", "crawler", "spider", "curl")

MONTH_MAP: dict[str, str] = {
    "Jan": "01",
    "Feb": "02",
    "Mar": "03",
    "Apr": "04",
    "May": "05",
    "Jun": "06",
    "Jul": "07",
    "Aug": "08",
    "Sep": "09",
    "Oct": "10",
    "Nov": "11",
    "Dec": "12",
}


def detect_bot_traffic(rdd: RDD[str]) -> dict[str, int]:
    """Classify valid access log requests as bot vs human traffic.

    A valid log line is classified as bot traffic when its ``user_agent``
    contains any keyword in :data:`BOT_KEYWORDS` (case-insensitive).

    Args:
        rdd: RDD of raw log lines.

    Returns:
        Dictionary ``{"bot_requests": int, "human_requests": int,
        "bot_unique_ips": int}``.
    """
    raise NotImplementedError("TODO: implement detect_bot_traffic")


def hourly_error_rate(rdd: RDD[str]) -> list[tuple[str, float]]:
    """Compute the HTTP error rate (``status >= 400``) per UTC hour.

    Parse the raw timestamp (e.g. ``15/Jan/2026:14:22:09 +0000``) using
    :data:`MONTH_MAP` (never relying on OS locale) and format the UTC hour key
    as ``"YYYY-MM-DD HH"``.

    Args:
        rdd: RDD of raw log lines.

    Returns:
        List of ``(utc_hour, error_rate)`` sorted ascending by ``utc_hour``,
        where ``error_rate = round(error_count / total_count, 4)``.
    """
    raise NotImplementedError("TODO: implement hourly_error_rate")


def top_suspicious_ips(
    rdd: RDD[str],
    min_requests: int = 10,
    top_k: int = 5,
) -> list[tuple[str, int, float]]:
    """Identify the top ``top_k`` IPs with the highest HTTP error rates.

    Includes all valid log lines (including bots), keeps only IPs with at least
    ``min_requests`` valid requests, and computes
    ``error_rate = round(error_count / total_requests, 4)``.

    Results are sorted by ``(-error_rate, -total_requests, ip)``.

    Args:
        rdd: RDD of raw log lines.
        min_requests: Minimum valid requests required for an IP to qualify.
        top_k: Maximum number of IPs to return.

    Returns:
        List of up to ``top_k`` tuples ``(ip, total_requests, error_rate)``.
    """
    raise NotImplementedError("TODO: implement top_suspicious_ips")
