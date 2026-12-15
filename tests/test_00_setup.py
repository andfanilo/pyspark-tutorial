"""Environment & Spark sanity checks — these tests MUST pass on the starter project."""

from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

from pyspark.sql import SparkSession

LAB_DIR = Path(__file__).resolve().parent.parent / "lab"
if str(LAB_DIR) not in sys.path:
    sys.path.insert(0, str(LAB_DIR))

spark_setup = importlib.import_module("00_spark_setup")

EXPECTED_NOTEBOOKS: tuple[str, ...] = (
    "01_phase1_bronze_rdd_playground.ipynb",
    "02_phase2_silver_sql_playground.ipynb",
    "03_phase3_gold_ml_playground.ipynb",
)


def test_spark_session_and_utc_timezone(spark: SparkSession) -> None:
    """Spark 4.x starts locally in JVM mode with UTC session timezone."""
    assert spark.version.startswith("4.")
    assert spark.conf.get("spark.sql.session.timeZone") == "UTC"


def test_rdd_partial_read_and_transformations(
    spark: SparkSession,
    sample_data_dir: Path,
) -> None:
    """Python RDD workers handle map/filter/first/take cleanly (including on large Windows files)."""
    rdd = spark.sparkContext.parallelize(range(1, 21), numSlices=2)
    evens = rdd.filter(lambda x: x % 2 == 0).map(lambda x: x * 10)
    assert evens.first() == 20
    assert evens.take(3) == [20, 40, 60]
    assert evens.count() == 10

    log_rdd = spark.sparkContext.textFile(str(sample_data_dir / "access.log"))
    assert len(log_rdd.take(5)) == 5
    assert isinstance(log_rdd.first(), str)


def test_load_lab_module_rdd_cloudpickle_serialization(
    spark: SparkSession,
    load_lab,
) -> None:
    """Top-level functions from load_lab_module() (and reload=True) serialize to RDD workers."""
    mod = load_lab("00_spark_setup")
    reloaded = load_lab("00_spark_setup", reload=True)
    assert reloaded is not mod
    rdd = spark.sparkContext.parallelize(["bronze", "silver", "gold"], numSlices=2)
    result = rdd.map(reloaded.worker_serialization_probe).collect()
    assert result == [("BRONZE", 4), ("SILVER", 4), ("GOLD", 4)]


def test_sparksql_and_plain_parquet_roundtrip(
    spark: SparkSession,
    tmp_path: Path,
) -> None:
    """SparkSQL, Plain Parquet, and partitioned Parquet work without winutils.exe."""
    df = spark.createDataFrame(
        [
            (1, "Fitness", 49.99),
            (2, "Team Sports", 129.50),
            (3, "Fitness", 19.95),
        ],
        ["id", "dept", "amount"],
    )
    df.createOrReplaceTempView("setup_probe_orders")
    agg = spark.sql(
        "SELECT dept, ROUND(SUM(amount), 2) AS total FROM setup_probe_orders GROUP BY dept ORDER BY dept"
    )

    parquet_dir = tmp_path / "plain_parquet"
    agg.write.mode("overwrite").parquet(str(parquet_dir))
    assert list(parquet_dir.glob("*.parquet")), (
        "Expected at least one .parquet part file"
    )

    reloaded = spark.read.parquet(str(parquet_dir)).orderBy("dept").collect()
    assert [(r["dept"], r["total"]) for r in reloaded] == [
        ("Fitness", 69.94),
        ("Team Sports", 129.50),
    ]

    part_dir = tmp_path / "partitioned_parquet"
    df.write.mode("overwrite").partitionBy("dept").parquet(str(part_dir))
    part_reloaded = spark.read.parquet(str(part_dir))
    assert part_reloaded.count() == 3


def test_sample_dataset_files_present(sample_data_dir: Path) -> None:
    """Sample dataset files and zipped big archive exist in data/."""
    for filename in spark_setup.EXPECTED_DATA_FILES:
        path = sample_data_dir / filename
        assert path.is_file() and path.stat().st_size > 0, f"Missing or empty {path}"
    assert spark_setup.BIG_DATA_ZIP.is_file()
    assert spark_setup.BIG_DATA_ZIP.stat().st_size < 100 * 1024 * 1024


def test_playground_notebooks_valid_and_clean() -> None:
    """Prepared scratchpad notebooks are valid nbformat v4 with no nbgrader or .toPandas()."""
    nb_dir = spark_setup.PROJECT_ROOT / "notebooks"
    assert nb_dir.is_dir(), f"Missing notebooks directory: {nb_dir}"

    for filename in EXPECTED_NOTEBOOKS:
        nb_path = nb_dir / filename
        assert nb_path.is_file(), f"Missing playground notebook: {nb_path}"
        raw_text = nb_path.read_text(encoding="utf-8")
        assert "nbgrader" not in raw_text.lower(), (
            f"Found nbgrader metadata in {filename}"
        )
        assert ".toPandas(" not in raw_text, (
            f"Found forbidden .toPandas() in {filename}"
        )

        data = json.loads(raw_text)
        assert data.get("nbformat") == 4
        cells = data.get("cells", [])
        assert len(cells) >= 3

        code_sources = "\n".join(
            "".join(cell.get("source", []))
            for cell in cells
            if cell.get("cell_type") == "code"
        )
        assert "00_spark_setup" in code_sources
        assert "get_spark(" in code_sources
        for cell in cells:
            if cell.get("cell_type") == "code":
                assert cell.get("outputs") == []
                assert cell.get("execution_count") is None
