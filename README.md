# PySpark E-Commerce Medallion Lab (`pyspark-tutorial`)

Local PySpark medallion pipeline project for **Lyon 2 Master 2 SISE — TD 2 (Spark)**, built as a plain Python `uv` project with `pytest` for VS Code.

Follow the full lab instructions in the [Spark tutorial](https://andfanilo.github.io/lyon2/spark/).

## Prerequisites

- **Java 21 (or 17)** — Eclipse Temurin JDK (`JAVA_HOME` configured)
- **`uv`** — manages Python 3.12 and project dependencies automatically
- **VS Code** with the Python extension (and optional Jupyter extension for `notebooks/`)

## Quick Start

```sh
uv sync
uv run pytest tests/test_00_setup.py
```

If `test_00_setup.py` passes, your local JVM PySpark setup (including Plain Parquet writes on Windows, macOS, and Linux) is ready.

Run the full test suite as you work through each phase:

```sh
uv run pytest
```

## Project Layout

- **`lab/` (graded):** All graded implementations live here and are verified via `uv run pytest`.
- **`notebooks/` (optional playground — ungraded):** Interactive VS Code scratchpad notebooks pre-wired with `00_spark_setup` (`ipykernel` is included in `.venv`) so you can inspect data and prototype Spark expressions before moving your code into `lab/`.

```text
pyspark-tutorial/
├── data/
│   ├── sample/                               # Small deterministic dataset for fast iteration & pytest
│   └── ecommerce_big.zip                     # Larger zipped archive (~26 MB zipped) for full pipeline runs
├── java/
│   ├── WindowsSafeLocalFileSystem.java       # Pure-Java Hadoop LocalFileSystem shim for Windows
│   └── win-safe-fs.jar                       # Pre-compiled JAR loaded automatically on Windows
├── lab/                                      # GRADED Python modules
│   ├── 00_spark_setup.py                     # Provided SparkSession & helper utilities
│   ├── 01_phase1_bronze_warmup.py            # Phase 1 (Bronze, RDD) — Step 1: Warm-up
│   ├── 02_phase1_bronze_pipeline.py          # Phase 1 (Bronze, RDD) — Step 2: Pipeline (_step1.._step4 + build)
│   ├── 03_phase1_bronze_challenge.py         # Phase 1 (Bronze, RDD) — Step 3: Mini graded challenge
│   ├── 04_phase2_silver_warmup.py            # Phase 2 (Silver, SparkSQL) — Step 1: Warm-up
│   ├── 05_phase2_silver_pipeline.py          # Phase 2 (Silver, SparkSQL) — Step 2: Pipeline (_step1.._step4 + build)
│   ├── 06_phase2_silver_challenge.py         # Phase 2 (Silver, SparkSQL) — Step 3: Mini graded challenge
│   ├── 07_phase3_gold_warmup.py              # Phase 3 (Gold, Datamart & ML) — Step 1: Warm-up
│   ├── 08_phase3_gold_pipeline.py            # Phase 3 (Gold, Datamart & ML) — Step 2: Pipeline (_step1.._step4 + build)
│   ├── 09_phase3_gold_challenge.py           # Phase 3 (Gold, Datamart & ML) — Step 3: Mini graded challenge
│   └── 10_bonus_full_pipeline.py             # Final graded bonus challenge (full Bronze -> Silver -> Gold)
├── notebooks/                                # OPTIONAL interactive VS Code scratchpads (ungraded)
│   ├── 01_phase1_bronze_rdd_playground.ipynb
│   ├── 02_phase2_silver_sql_playground.ipynb
│   └── 03_phase3_gold_ml_playground.ipynb
└── tests/                                    # 1-to-1 pytest suite matching lab/00_..10_
    ├── conftest.py
    ├── test_00_setup.py
    ├── test_01_phase1_bronze_warmup.py
    ├── test_02_phase1_bronze_pipeline.py
    ├── test_03_phase1_bronze_challenge.py
    ├── test_04_phase2_silver_warmup.py
    ├── test_05_phase2_silver_pipeline.py
    ├── test_06_phase2_silver_challenge.py
    ├── test_07_phase3_gold_warmup.py
    ├── test_08_phase3_gold_pipeline.py
    ├── test_09_phase3_gold_challenge.py
    └── test_10_bonus_full_pipeline.py
```

## Running Tests Incrementally

Each pipeline file (`02_`, `05_`, `08_`) is broken into four private helper steps (`_step1`..`_step4`) that you can test one by one before wiring the top-level pipeline function:

```sh
uv run pytest tests/test_02_phase1_bronze_pipeline.py -k step1
uv run pytest tests/test_02_phase1_bronze_pipeline.py -k step2
uv run pytest tests/test_02_phase1_bronze_pipeline.py
```

## Running the Pipelines

Run on the sample dataset (default):

```sh
uv run python lab/02_phase1_bronze_pipeline.py --dataset sample
uv run python lab/05_phase2_silver_pipeline.py --dataset sample
uv run python lab/08_phase3_gold_pipeline.py --dataset sample
uv run python lab/10_bonus_full_pipeline.py --dataset sample
```

Run on the larger archive (unpacked automatically into `data/big/` on first run):

```sh
uv run python lab/02_phase1_bronze_pipeline.py --dataset big
uv run python lab/05_phase2_silver_pipeline.py --dataset big
uv run python lab/08_phase3_gold_pipeline.py --dataset big
uv run python lab/10_bonus_full_pipeline.py --dataset big
```

## Hand-in

Before zipping your work:

1. Make sure your final code is in `lab/` (not only in `notebooks/`).
2. Run `uv run pytest` and verify your passing tests.
3. Compress only `lab/`, `tests/`, `pyproject.toml`, `uv.lock`, and `README.md` into `spark-<lastname>-<firstname>.zip`.
4. Do **not** include `.venv/`, `notebooks/`, `output/`, `data/big/`, or `data/ecommerce_big.zip`.
