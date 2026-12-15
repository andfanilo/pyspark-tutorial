"""Shared SparkSession setup and helpers for the E-Commerce Medallion lab.

This file is provided complete — you do not need to modify it.
"""

from __future__ import annotations

import importlib.util
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from types import ModuleType

import pyspark.cloudpickle
from pyspark.core.rdd import RDD
from pyspark.sql import SparkSession

PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
LAB_DIR: Path = Path(__file__).resolve().parent
SAMPLE_DATA_DIR: Path = PROJECT_ROOT / "data" / "sample"
BIG_DATA_ZIP: Path = PROJECT_ROOT / "data" / "ecommerce_big.zip"
BIG_DATA_DIR: Path = PROJECT_ROOT / "data" / "big"
DEFAULT_OUTPUT_DIR: Path = PROJECT_ROOT / "output"
WIN_SAFE_FS_JAR: Path = PROJECT_ROOT / "java" / "win-safe-fs.jar"

SUPPORTED_JAVA_MAJORS: tuple[int, ...] = (17, 21)
EXPECTED_DATA_FILES: tuple[str, ...] = (
    "access.log",
    "customers.csv",
    "orders.jsonl",
    "products.csv",
)

_JAVA_VERSION_RE = re.compile(r'version\s+"(?P<ver>\d+(?:\.\d+)*)')


def _java_executable(java_home: Path) -> Path:
    return java_home / "bin" / ("java.exe" if sys.platform == "win32" else "java")


def _detect_java_major(java_home: Path) -> int | None:
    """Return the Java major version for ``java_home``, or ``None`` if invalid."""
    java_bin = _java_executable(java_home)
    if not java_bin.is_file():
        return None
    try:
        proc = subprocess.run(
            [str(java_bin), "-version"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except OSError:
        return None

    output = f"{proc.stderr}\n{proc.stdout}"
    match = _JAVA_VERSION_RE.search(output)
    if not match:
        return None

    parts = match.group("ver").split(".")
    major = int(parts[0])
    if major == 1 and len(parts) > 1:
        major = int(parts[1])
    return major


def _candidate_java_homes() -> list[Path]:
    """Build an ordered list of candidate JDK installation directories."""
    candidates: list[Path] = []
    seen: set[str] = set()

    def _add(path: Path | None) -> None:
        if path is None:
            return
        try:
            key = str(path.resolve())
        except OSError:
            key = str(path)
        if key not in seen:
            seen.add(key)
            candidates.append(path)

    env_home = os.environ.get("JAVA_HOME")
    if env_home:
        _add(Path(env_home))

    which_java = shutil.which("java")
    if which_java:
        resolved_bin = Path(which_java).resolve()
        if resolved_bin.parent.name.lower() == "bin":
            _add(resolved_bin.parent.parent)

    home = Path.home()
    if sys.platform == "win32":
        for scoop_jdk in (
            home / "scoop" / "apps" / "temurin21-jdk" / "current",
            home / "scoop" / "apps" / "temurin17-jdk" / "current",
            home / "scoop" / "apps" / "openjdk21" / "current",
            home / "scoop" / "apps" / "openjdk17" / "current",
        ):
            _add(scoop_jdk)
        for base in (
            Path("C:/Program Files/Eclipse Adoptium"),
            Path("C:/Program Files/AdoptOpenJDK"),
            Path("C:/Program Files/Microsoft"),
            Path("C:/Program Files/Java"),
        ):
            if base.is_dir():
                for pattern in ("jdk-21*", "jdk-17*", "*"):
                    for entry in sorted(base.glob(pattern), reverse=True):
                        if entry.is_dir():
                            _add(entry)
    elif sys.platform == "darwin":
        for mac_path in (
            Path("/Library/Java/JavaVirtualMachines/temurin-21.jdk/Contents/Home"),
            Path("/Library/Java/JavaVirtualMachines/temurin-17.jdk/Contents/Home"),
            Path("/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home"),
            Path("/opt/homebrew/opt/openjdk@17/libexec/openjdk.jdk/Contents/Home"),
            Path("/usr/local/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home"),
            Path("/usr/local/opt/openjdk@17/libexec/openjdk.jdk/Contents/Home"),
        ):
            _add(mac_path)
        jvm_root = Path("/Library/Java/JavaVirtualMachines")
        if jvm_root.is_dir():
            for entry in sorted(jvm_root.glob("*/Contents/Home"), reverse=True):
                _add(entry)
    else:
        for linux_path in (
            Path("/usr/lib/jvm/java-21-openjdk-amd64"),
            Path("/usr/lib/jvm/java-21-openjdk-arm64"),
            Path("/usr/lib/jvm/java-21-openjdk"),
            Path("/usr/lib/jvm/temurin-21-jdk-amd64"),
            Path("/usr/lib/jvm/java-17-openjdk-amd64"),
            Path("/usr/lib/jvm/java-17-openjdk-arm64"),
            Path("/usr/lib/jvm/java-17-openjdk"),
            Path("/usr/lib/jvm/temurin-17-jdk-amd64"),
        ):
            _add(linux_path)
        jvm_root = Path("/usr/lib/jvm")
        if jvm_root.is_dir():
            for entry in sorted(jvm_root.iterdir(), reverse=True):
                if entry.is_dir():
                    _add(entry)

    return candidates


def resolve_java_home() -> str:
    """Locate a compatible JDK (17 or 21), export ``JAVA_HOME``, and return it."""
    rejected: list[str] = []
    for candidate in _candidate_java_homes():
        if not candidate.is_dir():
            continue
        major = _detect_java_major(candidate)
        if major in SUPPORTED_JAVA_MAJORS:
            resolved = str(candidate.resolve())
            os.environ["JAVA_HOME"] = resolved
            return resolved
        if major is not None:
            rejected.append(f"{candidate} (Java {major})")

    details = f" Found unsupported JDK(s): {', '.join(rejected)}." if rejected else ""
    raise RuntimeError(
        "No compatible Java 17 or 21 JDK found."
        f"{details}\n"
        "Install Eclipse Temurin JDK 21 and set JAVA_HOME:\n"
        "  - Windows (PowerShell): winget install EclipseAdoptium.Temurin.21.JDK\n"
        "  - macOS (Homebrew):     brew install --cask temurin@21\n"
        "  - Ubuntu / WSL:         sudo apt install openjdk-21-jdk"
    )


def _install_windows_safe_rdd_take() -> None:
    """Drain remaining partition items on Windows ``RDD.take()`` / ``first()``.

    PySpark's default ``RDD.take()`` stops iterating after ``num`` items, causing
    ``pyspark.worker`` to exit early with unread bytes in the TCP receive buffer.
    On Windows, that triggers a TCP RST (``Connection reset by peer``) on
    partitions larger than the socket buffer (e.g. ``sc.textFile("access.log").take(5)``).
    """
    if getattr(RDD.take, "_lyon2_win_safe", False):
        return

    def _win_safe_take(self: RDD, num: int) -> list:
        if num <= 0:
            return []
        items: list = []
        total_parts = self.getNumPartitions()
        parts_scanned = 0

        while len(items) < num and parts_scanned < total_parts:
            num_parts_to_try = 1
            if parts_scanned > 0:
                if len(items) == 0:
                    num_parts_to_try = parts_scanned * 4
                else:
                    num_parts_to_try = (
                        int(1.5 * num * parts_scanned / len(items)) - parts_scanned
                    )
                    num_parts_to_try = min(max(num_parts_to_try, 1), parts_scanned * 4)

            left = num - len(items)

            def _take_and_drain(iterator, limit: int = left):
                taken = 0
                for elem in iterator:
                    if taken < limit:
                        yield elem
                        taken += 1

            p = range(parts_scanned, min(parts_scanned + num_parts_to_try, total_parts))
            items += self.context.runJob(self, _take_and_drain, p)
            parts_scanned += num_parts_to_try

        return items[:num]

    _win_safe_take._lyon2_win_safe = True  # type: ignore[attr-defined]
    RDD.take = _win_safe_take  # type: ignore[method-assign]


def get_spark(
    app_name: str = "ecommerce-medallion",
    shuffle_partitions: int = 4,
    master: str | None = None,
) -> SparkSession:
    """Create or reuse a local JVM SparkSession configured for this lab.

    - Validates Java 17 or 21 via :func:`resolve_java_home`.
    - Pins ``PYSPARK_PYTHON`` and ``PYSPARK_DRIVER_PYTHON`` to ``sys.executable``.
    - Pins ``spark.sql.session.timeZone`` to ``UTC`` for deterministic dates.
    - Respects ``SPARK_UI_ENABLED=false`` (used by pytest and automated grading).
    - Automatically activates ``WindowsSafeLocalFileSystem`` and Windows-safe
      ``RDD.take()`` on Windows so Plain Parquet and partial RDD reads work
      without ``winutils.exe`` or ``HADOOP_HOME``.
    """
    resolve_java_home()
    os.environ["PYSPARK_PYTHON"] = sys.executable
    os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

    if sys.platform == "win32":
        _install_windows_safe_rdd_take()

    ui_env = os.environ.get("SPARK_UI_ENABLED", "true").strip().lower()
    ui_enabled = ui_env not in ("false", "0", "no")
    resolved_master = master or os.environ.get("SPARK_MASTER", "local[*]")

    builder = (
        SparkSession.builder.appName(app_name)
        .master(resolved_master)
        .config("spark.sql.shuffle.partitions", str(shuffle_partitions))
        .config("spark.default.parallelism", str(shuffle_partitions))
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.ui.enabled", "true" if ui_enabled else "false")
        .config("spark.driver.memory", os.environ.get("SPARK_DRIVER_MEMORY", "2g"))
    )

    if (
        sys.platform == "win32"
        and os.environ.get("SPARK_DISABLE_WIN_SAFE_FS", "0") != "1"
    ):
        if not WIN_SAFE_FS_JAR.is_file():
            raise FileNotFoundError(
                f"Expected Windows Hadoop shim JAR at {WIN_SAFE_FS_JAR}. "
                "Re-clone the repository or recompile java/WindowsSafeLocalFileSystem.java."
            )
        builder = builder.config(
            "spark.driver.extraClassPath", str(WIN_SAFE_FS_JAR)
        ).config(
            "spark.hadoop.fs.file.impl",
            "lyon2.spark.WindowsSafeLocalFileSystem",
        )

    spark = builder.getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    return spark


def load_lab_module(module_stem: str, reload: bool = False) -> ModuleType:
    """Import a number-prefixed lab module from ``lab/`` safely for Spark workers.

    Registers the loaded module with ``pyspark.cloudpickle.register_pickle_by_value``
    so top-level functions and module globals (e.g., regex patterns, keyword tuples)
    serialize cleanly into spawned Spark Python RDD workers.

    Pass ``reload=True`` (e.g., from a playground notebook) to re-execute the
    file from disk after editing it instead of returning the cached module.
    """
    mod_name = f"lab_{module_stem}"
    if not reload and mod_name in sys.modules:
        mod = sys.modules[mod_name]
        pyspark.cloudpickle.register_pickle_by_value(mod)
        return mod

    module_path = LAB_DIR / f"{module_stem}.py"
    if not module_path.is_file():
        raise FileNotFoundError(f"Lab module not found: {module_path}")

    spec = importlib.util.spec_from_file_location(mod_name, module_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not create module spec for {module_path}")

    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    pyspark.cloudpickle.register_pickle_by_value(mod)
    return mod


def extract_big_dataset(
    zip_path: Path = BIG_DATA_ZIP,
    dest_dir: Path = BIG_DATA_DIR,
) -> Path:
    """Extract ``data/ecommerce_big.zip`` into ``data/big/`` if not already extracted."""
    dest_dir = Path(dest_dir)
    if all((dest_dir / name).is_file() for name in EXPECTED_DATA_FILES):
        return dest_dir

    zip_path = Path(zip_path)
    if not zip_path.is_file():
        raise FileNotFoundError(f"Big dataset archive not found: {zip_path}")

    dest_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(dest_dir)
    return dest_dir


def resolve_dataset_dir(dataset: str) -> Path:
    """Return the data directory for ``'sample'`` or ``'big'`` (extracting if needed)."""
    if dataset == "sample":
        return SAMPLE_DATA_DIR
    if dataset == "big":
        return extract_big_dataset()
    raise ValueError(f"Unsupported dataset '{dataset}'. Expected 'sample' or 'big'.")


def worker_serialization_probe(item: str) -> tuple[str, int]:
    """Top-level helper referencing a module global to verify RDD worker pickling."""
    return (item.upper(), len(EXPECTED_DATA_FILES))
