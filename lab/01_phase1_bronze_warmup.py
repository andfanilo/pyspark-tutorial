"""Phase 1 (Bronze — RDD) — Étape 1 : Échauffement sur les logs HTTP bruts.

Toutes les fonctions de ce module doivent utiliser uniquement des
transformations et actions RDD PySpark (pas de DataFrame ni de SparkSQL ici).
"""

from __future__ import annotations

from pyspark import RDD


def count_lines_and_non_empty(rdd: RDD[str]) -> tuple[int, int]:
    """Compte le nombre total de lignes et le nombre de lignes non vides d'un RDD texte.

    Une ligne est considérée non vide lorsque ``line.strip() != ""``.

    Args:
        rdd: RDD de lignes de log brutes lu via ``spark.sparkContext.textFile(...)``.

    Returns:
        Tuple ``(total_lines, non_empty_lines)``.
    """
    raise NotImplementedError("À FAIRE : implémenter count_lines_and_non_empty")


def extract_status_counts(rdd: RDD[str]) -> dict[int, int]:
    """Compte le nombre d'occurrences de chaque code HTTP sur les lignes valides.

    Les lignes vides ou malformées ne correspondant pas au format Apache
    Combined Log doivent être ignorées.

    Args:
        rdd: RDD de lignes de log brutes.

    Returns:
        Dictionnaire associant chaque code HTTP entier (ex. ``200``, ``404``)
        à son nombre de requêtes.
    """
    raise NotImplementedError("À FAIRE : implémenter extract_status_counts")


def top_n_endpoints(rdd: RDD[str], n: int = 5) -> list[tuple[str, int]]:
    """Retourne les ``n`` chemins URL les plus demandés parmi les lignes valides.

    Les lignes vides ou malformées doivent être ignorées. Les résultats sont
    triés par nombre décroissant, puis par ordre alphabétique sur le chemin en
    cas d'égalité : ``(-count, path)``.

    Args:
        rdd: RDD de lignes de log brutes.
        n: Nombre maximal de paires ``(path, count)`` à retourner.

    Returns:
        Liste d'au plus ``n`` tuples ``(path, count)``.
    """
    raise NotImplementedError("À FAIRE : implémenter top_n_endpoints")


def unique_ip_count(rdd: RDD[str]) -> int:
    """Compte le nombre d'adresses IP clientes distinctes dans les lignes valides.

    Les lignes vides ou malformées doivent être ignorées.

    Args:
        rdd: RDD de lignes de log brutes.

    Returns:
        Nombre d'adresses IP uniques.
    """
    raise NotImplementedError("À FAIRE : implémenter unique_ip_count")
