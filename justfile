# BıRAG — komut kısayolları. Bkz. plan.md §10, §11.
# just kurulumu: uv tool install rust-just (brew değil — bkz. PROJECT_MEMORY oturum notu)
# duckdb kurulumu: bin/duckdb (docker wrapper — brew değil)

default:
    @just --list

# Bağımlılıkları senkronize et
install:
    uv sync

# configs/taxonomy.yaml kapsama raporu (Faz 1)
normalize FILE:
    uv run python src/normalize.py {{FILE}}

# Deterministik kapılar — tek dosya üzerinde (Faz 2+)
check FILE:
    uv run python src/checks.py {{FILE}}

# DuckDB CLI (docker wrapper)
duckdb *ARGS:
    ./bin/duckdb {{ARGS}}

# Nüks rubriği: testler · tutarlılık özeti · kilit doğrulama (docs/nuks/plan.md T5)
nuks-test:
    uv run python tests/test_nuks_rubrik.py

nuks-kontrol:
    uv run python src/nuks_rubrik.py kontrol
