"""Fixtures pytest partagées pour le TP PySpark Médaillon E-Commerce."""

from __future__ import annotations

import importlib
import os
import sys
from collections.abc import Callable, Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from pyspark.sql import SparkSession

LAB_DIR = Path(__file__).resolve().parent.parent / "lab"
if str(LAB_DIR) not in sys.path:
    sys.path.insert(0, str(LAB_DIR))

spark_setup = importlib.import_module("00_spark_setup")


class SamplePipelineCache:
    """Cache paresseux (portée session) pour les sorties Bronze -> Silver -> Gold sur sample.

    Appeler ``ensure_*`` à l'intérieur du corps du test (plutôt que dans une
    fixture pytest) garantit que les fonctions non encore implémentées échouent
    proprement avec ``NotImplementedError`` (et non une erreur de fixture), tout
    en évitant de reconstruire les mêmes couches plusieurs fois une fois codées.
    """

    def __init__(
        self,
        spark: SparkSession,
        sample_data_dir: Path,
        base_dir: Path,
        loader: Callable[[str], ModuleType],
    ) -> None:
        self._spark = spark
        self._sample_data_dir = sample_data_dir
        self._base_dir = base_dir
        self._loader = loader
        self._bronze: tuple[Path, Path, dict[str, int]] | None = None
        self._silver: tuple[Path, dict[str, int]] | None = None
        self._gold: tuple[Path, dict[str, Any]] | None = None

    def ensure_bronze(self) -> tuple[Path, Path, dict[str, int]]:
        if self._bronze is None:
            mod = self._loader("02_phase1_bronze_pipeline")
            bronze_dir = self._base_dir / "bronze_clickstream"
            quarantine_dir = self._base_dir / "bronze_quarantine"
            metrics = mod.build_bronze_clickstream(
                self._spark,
                raw_log_path=self._sample_data_dir / "access.log",
                bronze_output_dir=bronze_dir,
                quarantine_output_dir=quarantine_dir,
            )
            self._bronze = (bronze_dir, quarantine_dir, metrics)
        return self._bronze

    def ensure_silver(self) -> tuple[Path, dict[str, int]]:
        if self._silver is None:
            bronze_dir, _, _ = self.ensure_bronze()
            mod = self._loader("05_phase2_silver_pipeline")
            silver_dir = self._base_dir / "silver"
            metrics = mod.build_silver_layer(
                self._spark,
                bronze_clickstream_dir=bronze_dir,
                raw_data_dir=self._sample_data_dir,
                silver_output_dir=silver_dir,
            )
            self._silver = (silver_dir, metrics)
        return self._silver

    def ensure_gold(self) -> tuple[Path, dict[str, Any]]:
        if self._gold is None:
            silver_dir, _ = self.ensure_silver()
            mod = self._loader("08_phase3_gold_pipeline")
            gold_dir = self._base_dir / "gold"
            metrics = mod.build_gold_layer(
                self._spark,
                silver_dir=silver_dir,
                gold_output_dir=gold_dir,
            )
            self._gold = (gold_dir, metrics)
        return self._gold


@pytest.fixture(scope="session")
def spark() -> Iterator[SparkSession]:
    """SparkSession locale JVM partagée pour toute la session pytest (UI désactivée)."""
    prev_ui = os.environ.get("SPARK_UI_ENABLED")
    os.environ["SPARK_UI_ENABLED"] = "false"
    session = spark_setup.get_spark(
        app_name="pytest-ecommerce",
        shuffle_partitions=2,
        master="local[2]",
    )
    try:
        yield session
    finally:
        session.stop()
        if prev_ui is None:
            os.environ.pop("SPARK_UI_ENABLED", None)
        else:
            os.environ["SPARK_UI_ENABLED"] = prev_ui


@pytest.fixture(scope="session")
def sample_data_dir() -> Path:
    """Chemin vers le jeu de données d'échantillon déterministe dans ``data/sample/``."""
    return spark_setup.SAMPLE_DATA_DIR


@pytest.fixture(scope="session")
def load_lab() -> Callable[[str], ModuleType]:
    """Chargeur pour les modules préfixés de ``lab/`` avec support cloudpickle par valeur."""
    return spark_setup.load_lab_module


@pytest.fixture(scope="session")
def sample_cache(
    spark: SparkSession,
    sample_data_dir: Path,
    tmp_path_factory: pytest.TempPathFactory,
    load_lab: Callable[[str], ModuleType],
) -> SamplePipelineCache:
    """Cache paresseux partagé pour les couches Bronze, Silver et Gold sur sample."""
    return SamplePipelineCache(
        spark=spark,
        sample_data_dir=sample_data_dir,
        base_dir=tmp_path_factory.mktemp("sample_medallion"),
        loader=load_lab,
    )
