# TP PySpark — Pipeline Médaillon E-Commerce (`pyspark-tutorial`)

Projet local PySpark en architecture médaillon pour le **Master 2 SISE de l'Université Lyon 2 — TD 2 (Spark)**, structuré en projet Python `uv` avec `pytest` pour VS Code.

Suivez les consignes complètes dans le [tutoriel Spark](https://andfanilo.github.io/lyon2/spark/).

## Prérequis

- **Java 21 (ou 17)** — Eclipse Temurin JDK (`JAVA_HOME` configuré)
- **`uv`** — gère automatiquement Python 3.12 et les dépendances du projet
- **VS Code** avec l'extension Python (et l'extension Jupyter en option pour `notebooks/`)

## Démarrage rapide

```sh
uv sync
uv run pytest tests/test_00_setup.py
```

Si `test_00_setup.py` passe, votre installation locale de PySpark sur JVM (y compris l'écriture de fichiers Plain Parquet sous Windows, macOS et Linux) est prête.

Lancez toute la suite de tests au fil de votre avancement :

```sh
uv run pytest
```

## Organisation du projet

- **`lab/` (noté) :** toutes les implémentations évaluées se trouvent ici et sont vérifiées avec `uv run pytest`.
- **`notebooks/` (bac à sable optionnel — non noté) :** notebooks interactifs VS Code préconfigurés avec `00_spark_setup` (`ipykernel` est déjà installé dans `.venv`) pour explorer les données et prototyper vos transformations avant de les reporter dans `lab/`.

```text
pyspark-tutorial/
├── data/
│   ├── sample/                               # Petit jeu de données déterministe pour itérer vite & pytest
│   └── ecommerce_big.zip                     # Archive plus volumineuse (~26 Mo zippée) pour les runs complets
├── java/
│   ├── WindowsSafeLocalFileSystem.java       # Shim pur Java de Hadoop LocalFileSystem pour Windows
│   └── win-safe-fs.jar                       # JAR précompilé chargé automatiquement sous Windows
├── lab/                                      # Modules Python NOTÉS
│   ├── 00_spark_setup.py                     # Utilitaires fournis (SparkSession et chargement de modules)
│   ├── 01_phase1_bronze_warmup.py            # Phase 1 (Bronze, RDD) — Étape 1 : Échauffement
│   ├── 02_phase1_bronze_pipeline.py          # Phase 1 (Bronze, RDD) — Étape 2 : Pipeline (_step1.._step4 + build)
│   ├── 03_phase1_bronze_challenge.py         # Phase 1 (Bronze, RDD) — Étape 3 : Mini-défi noté
│   ├── 04_phase2_silver_warmup.py            # Phase 2 (Silver, SparkSQL) — Étape 1 : Échauffement
│   ├── 05_phase2_silver_pipeline.py          # Phase 2 (Silver, SparkSQL) — Étape 2 : Pipeline (_step1.._step4 + build)
│   ├── 06_phase2_silver_challenge.py         # Phase 2 (Silver, SparkSQL) — Étape 3 : Mini-défi noté
│   ├── 07_phase3_gold_warmup.py              # Phase 3 (Gold, Datamart & ML) — Étape 1 : Échauffement
│   ├── 08_phase3_gold_pipeline.py            # Phase 3 (Gold, Datamart & ML) — Étape 2 : Pipeline (_step1.._step4 + build)
│   ├── 09_phase3_gold_challenge.py           # Phase 3 (Gold, Datamart & ML) — Étape 3 : Mini-défi noté
│   └── 10_bonus_full_pipeline.py             # Défi bonus final noté (pipeline complet Bronze -> Silver -> Gold)
├── notebooks/                                # Bacs à sable interactifs VS Code OPTIONNELS (non notés)
│   ├── 01_phase1_bronze_rdd_playground.ipynb
│   ├── 02_phase2_silver_sql_playground.ipynb
│   └── 03_phase3_gold_ml_playground.ipynb
└── tests/                                    # Suite pytest 1-pour-1 correspondant à lab/00_..10_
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

## Lancer les tests étape par étape

Chaque fichier pipeline (`02_`, `05_`, `08_`) est découpé en quatre fonctions auxiliaires privées (`_step1`..`_step4`) que vous pouvez tester une par une avant de les assembler dans la fonction principale :

```sh
uv run pytest tests/test_02_phase1_bronze_pipeline.py -k step1
uv run pytest tests/test_02_phase1_bronze_pipeline.py -k step2
uv run pytest tests/test_02_phase1_bronze_pipeline.py
```

## Exécuter les pipelines

Sur le jeu d'échantillon (par défaut) :

```sh
uv run python lab/02_phase1_bronze_pipeline.py --dataset sample
uv run python lab/05_phase2_silver_pipeline.py --dataset sample
uv run python lab/08_phase3_gold_pipeline.py --dataset sample
uv run python lab/10_bonus_full_pipeline.py --dataset sample
```

Sur la grande archive (décompressée automatiquement dans `data/big/` au premier lancement) :

```sh
uv run python lab/02_phase1_bronze_pipeline.py --dataset big
uv run python lab/05_phase2_silver_pipeline.py --dataset big
uv run python lab/08_phase3_gold_pipeline.py --dataset big
uv run python lab/10_bonus_full_pipeline.py --dataset big
```

## Rendu du TP

Avant de créer votre archive zip :

1. Vérifiez que tout votre code final est bien dans `lab/` (et pas uniquement dans `notebooks/`).
2. Lancez `uv run pytest` pour contrôler vos tests réussis.
3. Compressez uniquement `lab/`, `tests/`, `pyproject.toml`, `uv.lock` et `README.md` dans `spark-<nom>-<prenom>.zip`.
4. N'incluez **pas** `.venv/`, `notebooks/`, `output/`, `data/big/` ni `data/ecommerce_big.zip`.
