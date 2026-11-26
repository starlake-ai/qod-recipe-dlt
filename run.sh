#!/usr/bin/env bash
# dlt loads the data, Quack on Demand serves it.
#   ./run.sh        load, build, serve, query
#   ./run.sh stop   stop the recipe's gateway
set -euo pipefail
cd "$(dirname "$0")"

RECIPE_TOOL=dlt
RECIPE_LABEL="dlt (load) and SQL (models)"
SERVE_TARGET=out/warehouse.duckdb

build_pipeline() {
  export RUNTIME__DLTHUB_TELEMETRY=false
  uv run --quiet python pipeline/load.py >out/dlt.log 2>&1 \
    || { tail -n 30 out/dlt.log >&2; die 1 "the dlt pipeline failed (full log: out/dlt.log)"; }
}

# shellcheck source=lib/recipe.sh
source lib/recipe.sh
recipe_main "$@"
