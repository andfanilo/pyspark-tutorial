"""Tests Phase 2 (Silver — SparkSQL) Étape 2 pour lab/05_phase2_silver_pipeline.py."""

from __future__ import annotations

from datetime import date

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import (
    DateType,
    DoubleType,
    IntegerType,
    StringType,
    StructField,
    StructType,
)


def test_step1_clean_customers(spark: SparkSession, load_lab) -> None:
    """Test unitaire Étape 1 : normalisation pays, casse fidélité, ville vide -> Unknown."""
    mod = load_lab("05_phase2_silver_pipeline")
    raw = spark.createDataFrame(
        [
            ("C00001", " A@Example.COM ", " France ", "", "2025-01-10", " Gold "),
            ("C00002", "b@example.com", " de ", None, "2025-02-15", "SILVER"),
        ],
        ["customer_id", "email", "country", "city", "signup_date", "loyalty_tier"],
    )
    res = mod._step1_clean_customers(raw)
    assert res.columns == [
        "customer_id",
        "email",
        "country",
        "city",
        "signup_date",
        "loyalty_tier",
    ]
    assert dict(res.dtypes)["signup_date"] == "date"

    by_id = {r["customer_id"]: r for r in res.collect()}
    assert by_id["C00001"]["country"] == "FR"
    assert by_id["C00001"]["city"] == "Unknown"
    assert by_id["C00001"]["loyalty_tier"] == "gold"
    assert by_id["C00001"]["signup_date"] == date(2025, 1, 10)
    assert by_id["C00002"]["country"] == "DE"
    assert by_id["C00002"]["city"] == "Unknown"
    assert by_id["C00002"]["loyalty_tier"] == "silver"


def test_step2_clean_products(spark: SparkSession, load_lab) -> None:
    """Test unitaire Étape 2 : nettoyage chaînes, types et filtrage des prix <= 0."""
    mod = load_lab("05_phase2_silver_pipeline")
    raw = spark.createDataFrame(
        [
            ("10", " Pro Ball ", " Football ", " Team Sports ", "199.99", "true"),
            ("-1", "Bad Negative", "None", "None", "-10.0", "false"),
            ("99999", "Bad Zero", "None", "None", "0.0", "false"),
        ],
        [
            "product_id",
            "product_name",
            "category_name",
            "department_name",
            "unit_price",
            "is_active",
        ],
    )
    res = mod._step2_clean_products(raw)
    assert res.count() == 1
    assert dict(res.dtypes)["product_id"] == "int"
    assert dict(res.dtypes)["unit_price"] == "double"
    row = res.collect()[0]
    assert row["product_id"] == 10
    assert row["product_name"] == "Pro Ball"
    assert row["category_name"] == "Football"
    assert row["department_name"] == "Team Sports"
    assert row["unit_price"] == 199.99


def test_step3_clean_and_enrich_clickstream(spark: SparkSession, load_lab) -> None:
    """Test unitaire Étape 3 : filtrage des bots, timestamps et préservation LEFT JOIN."""
    bronze_mod = load_lab("02_phase1_bronze_pipeline")
    silver_mod = load_lab("05_phase2_silver_pipeline")

    bronze_df = spark.createDataFrame(
        [
            (
                "10.0.0.1",
                "C00001",
                "15/Jan/2026:23:30:00 +0000",
                "GET",
                "/product/10",
                200,
                1000,
                "-",
                "Mozilla/5.0 Chrome/120.0",
                "product_view",
                10,
            ),
            (
                "10.0.0.2",
                None,
                "15/Jan/2026:12:05:00 +0000",
                "GET",
                "/departments",
                200,
                500,
                "-",
                "Mozilla/5.0 Firefox/121.0",
                "department_list",
                None,
            ),
            (
                "45.33.12.10",
                None,
                "15/Jan/2026:12:06:00 +0000",
                "GET",
                "/product/10",
                404,
                120,
                "-",
                "Googlebot/2.1",
                "product_view",
                10,
            ),
            (
                "10.0.0.3",
                "C00001",
                "not-a-date",
                "GET",
                "/checkout",
                200,
                300,
                "-",
                "Mozilla/5.0 Chrome/120.0",
                "checkout",
                None,
            ),
        ],
        schema=bronze_mod.BRONZE_SCHEMA,
    )
    clean_products = spark.createDataFrame(
        [(10, "Pro Ball", "Football", "Team Sports", 199.99)],
        schema=StructType(
            [
                StructField("product_id", IntegerType(), False),
                StructField("product_name", StringType(), False),
                StructField("category_name", StringType(), False),
                StructField("department_name", StringType(), False),
                StructField("unit_price", DoubleType(), False),
            ]
        ),
    )
    silver_customers = spark.createDataFrame(
        [("C00001", "a@example.com", "FR", "Lyon", date(2025, 1, 10), "gold")],
        schema=StructType(
            [
                StructField("customer_id", StringType(), False),
                StructField("email", StringType(), False),
                StructField("country", StringType(), False),
                StructField("city", StringType(), False),
                StructField("signup_date", DateType(), False),
                StructField("loyalty_tier", StringType(), False),
            ]
        ),
    )

    res = silver_mod._step3_clean_and_enrich_clickstream(
        bronze_df, clean_products, silver_customers
    )
    assert res.columns == [
        "ip",
        "customer_id",
        "event_ts",
        "event_date",
        "method",
        "path",
        "status",
        "bytes_sent",
        "event_type",
        "product_id",
        "category_name",
        "department_name",
        "customer_country",
        "loyalty_tier",
    ]
    rows = {r["ip"]: r for r in res.collect()}
    assert set(rows.keys()) == {"10.0.0.1", "10.0.0.2"}  # bot et date invalide exclus
    assert str(rows["10.0.0.1"]["event_date"]) == "2026-01-15"  # date UTC conservée
    assert rows["10.0.0.1"]["department_name"] == "Team Sports"
    assert rows["10.0.0.1"]["customer_country"] == "FR"
    assert (
        rows["10.0.0.2"]["customer_id"] is None
    )  # visite anonyme conservée par LEFT JOIN


def test_step4_clean_and_enrich_orders(spark: SparkSession, load_lab) -> None:
    """Test unitaire Étape 4 : déduplication, validations et conservation du unit_price de commande."""
    silver_mod = load_lab("05_phase2_silver_pipeline")

    raw_orders = spark.createDataFrame(
        [
            (
                "ORD-1",
                "C00001",
                10,
                2,
                50.0,
                None,
                "2026-01-15T23:30:00Z",
                " COMPLETED ",
                "card",
            ),
            (
                "ORD-1",
                "C00001",
                10,
                2,
                50.0,
                None,
                "2026-01-15T23:30:00Z",
                " COMPLETED ",
                "card",
            ),
            (
                "ORD-BAD-DISC",
                "C00001",
                10,
                1,
                50.0,
                1.5,
                "2026-01-15T10:00:00Z",
                "completed",
                "card",
            ),
            (
                "ORD-ORPHAN",
                "C999999",
                10,
                1,
                50.0,
                0.0,
                "2026-01-15T10:00:00Z",
                "completed",
                "card",
            ),
            (
                "ORD-BAD-TS",
                "C00001",
                10,
                1,
                50.0,
                0.0,
                "not-a-timestamp",
                "completed",
                "card",
            ),
        ],
        [
            "order_id",
            "customer_id",
            "product_id",
            "quantity",
            "unit_price",
            "discount_pct",
            "order_timestamp",
            "status",
            "payment_method",
        ],
    )
    clean_products = spark.createDataFrame(
        [(10, "Pro Ball", "Football", "Team Sports", 999.99)],
        schema=StructType(
            [
                StructField("product_id", IntegerType(), False),
                StructField("product_name", StringType(), False),
                StructField("category_name", StringType(), False),
                StructField("department_name", StringType(), False),
                StructField("unit_price", DoubleType(), False),
            ]
        ),
    )
    silver_customers = spark.createDataFrame(
        [("C00001", "a@example.com", "FR", "Lyon", date(2025, 1, 10), "gold")],
        schema=StructType(
            [
                StructField("customer_id", StringType(), False),
                StructField("email", StringType(), False),
                StructField("country", StringType(), False),
                StructField("city", StringType(), False),
                StructField("signup_date", DateType(), False),
                StructField("loyalty_tier", StringType(), False),
            ]
        ),
    )

    res = silver_mod._step4_clean_and_enrich_orders(
        raw_orders, clean_products, silver_customers
    )
    assert res.columns == [
        "order_id",
        "customer_id",
        "product_id",
        "product_name",
        "category_name",
        "department_name",
        "quantity",
        "unit_price",
        "discount_pct",
        "net_amount",
        "order_ts",
        "order_date",
        "status",
        "payment_method",
        "customer_country",
        "loyalty_tier",
    ]
    rows = res.collect()
    assert len(rows) == 1
    order = rows[0]
    assert order["order_id"] == "ORD-1"
    assert (
        order["unit_price"] == 50.0
    )  # issu de orders.jsonl, et NON 999.99 de products.csv
    assert order["discount_pct"] == 0.0
    assert order["net_amount"] == 100.0
    assert str(order["order_date"]) == "2026-01-15"


def test_pipeline_build_silver_layer_sample(
    spark: SparkSession,
    load_lab,
    sample_cache,
) -> None:
    """Test d'intégration Bronze -> Silver sur data/sample/."""
    silver_mod = load_lab("05_phase2_silver_pipeline")
    silver_dir, metrics = sample_cache.ensure_silver()

    assert metrics["silver_customers_rows"] == 300
    assert metrics["silver_orders_rows"] > 900
    assert metrics["silver_clickstream_rows"] > 6000

    for table in ("silver_customers", "silver_orders", "silver_clickstream"):
        table_dir = silver_dir / table
        assert list(table_dir.glob("*.parquet")), (
            f"Fichiers Parquet manquants pour {table}"
        )

    orders_df = spark.read.parquet(str(silver_dir / "silver_orders"))
    assert orders_df.count() == orders_df.select("order_id").distinct().count()
    statuses = {r["status"] for r in orders_df.select("status").distinct().collect()}
    assert statuses.issubset(set(silver_mod.VALID_ORDER_STATUSES))
    assert (
        orders_df.filter(
            (F.col("discount_pct") < 0.0) | (F.col("discount_pct") > 0.9)
        ).count()
        == 0
    )

    customers_df = spark.read.parquet(str(silver_dir / "silver_customers"))
    assert customers_df.filter(F.col("country") == "FRANCE").count() == 0
    assert (
        customers_df.filter(
            F.col("city").isNull() | (F.trim(F.col("city")) == "")
        ).count()
        == 0
    )
