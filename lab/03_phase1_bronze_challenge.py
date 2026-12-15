"""Phase 1 (Bronze — RDD) — Étape 3 : Mini-défi noté (audit des bots et anomalies HTTP).

Implémentez toutes les analyses uniquement avec des transformations et actions
RDD PySpark. Les lignes malformées doivent être ignorées (exclues de tous les
comptages et dénominateurs). :func:`hourly_error_rate` et :func:`top_suspicious_ips`
portent sur toutes les lignes valides (bots inclus).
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
    """Classe les requêtes valides entre trafic bot et trafic humain.

    Une ligne valide est classée comme bot lorsque son ``user_agent`` contient
    un mot-clé de :data:`BOT_KEYWORDS` (insensible à la casse).

    Args:
        rdd: RDD de lignes de log brutes.

    Returns:
        Dictionnaire ``{"bot_requests": int, "human_requests": int,
        "bot_unique_ips": int}``.
    """
    raise NotImplementedError("À FAIRE : implémenter detect_bot_traffic")


def hourly_error_rate(rdd: RDD[str]) -> list[tuple[str, float]]:
    """Calcule le taux d'erreurs HTTP (``status >= 400``) par heure UTC.

    Parsez l'horodatage brut (ex. ``15/Jan/2026:14:22:09 +0000``) à l'aide de
    :data:`MONTH_MAP` (sans dépendre de la locale du système) et formatez la
    clé horaire UTC sous la forme ``"YYYY-MM-DD HH"``.

    Args:
        rdd: RDD de lignes de log brutes.

    Returns:
        Liste de tuples ``(utc_hour, error_rate)`` triés par ``utc_hour``
        croissant, avec ``error_rate = round(error_count / total_count, 4)``.
    """
    raise NotImplementedError("À FAIRE : implémenter hourly_error_rate")


def top_suspicious_ips(
    rdd: RDD[str],
    min_requests: int = 10,
    top_k: int = 5,
) -> list[tuple[str, int, float]]:
    """Identifie les ``top_k`` adresses IP ayant le taux d'erreurs HTTP le plus élevé.

    Inclut toutes les lignes valides (bots compris), ne conserve que les IP
    ayant au moins ``min_requests`` requêtes valides, et calcule
    ``error_rate = round(error_count / total_requests, 4)``.

    Les résultats sont triés selon ``(-error_rate, -total_requests, ip)``.

    Args:
        rdd: RDD de lignes de log brutes.
        min_requests: Nombre minimal de requêtes valides pour retenir une IP.
        top_k: Nombre maximal d'IP à retourner.

    Returns:
        Liste d'au plus ``top_k`` tuples ``(ip, total_requests, error_rate)``.
    """
    raise NotImplementedError("À FAIRE : implémenter top_suspicious_ips")
