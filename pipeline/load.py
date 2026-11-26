"""Load the three CSVs in data/ into out/warehouse.duckdb with dlt, then build
the two models with SQL on the same file.

dlt is a loading tool: it lands the raw tables (and its own _dlt_* bookkeeping
tables). The models come from pipeline/models.sql, run right after.
"""

import csv
from datetime import date
from decimal import Decimal
from pathlib import Path

import dlt
import duckdb

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
WAREHOUSE = ROOT / "out" / "warehouse.duckdb"


def _rows(name, convert):
    with open(DATA / f"{name}.csv", newline="") as f:
        for row in csv.DictReader(f):
            yield {k: convert.get(k, str)(v) for k, v in row.items()}


@dlt.resource(write_disposition="replace")
def customers():
    yield from _rows("customers", {"customer_id": int, "signup_date": date.fromisoformat})


@dlt.resource(write_disposition="replace")
def orders():
    yield from _rows("orders", {"order_id": int, "customer_id": int, "order_date": date.fromisoformat})


@dlt.resource(write_disposition="replace", columns={"unit_price": {"data_type": "decimal", "precision": 10, "scale": 2}})
def order_items():
    yield from _rows("order_items", {"order_id": int, "quantity": int, "unit_price": Decimal})


def main() -> None:
    pipeline = dlt.pipeline(
        pipeline_name="qod_recipe",
        destination=dlt.destinations.duckdb(WAREHOUSE.as_posix()),
        dataset_name="main",
        # dlt's local state stays under out/, never in your home directory.
        pipelines_dir=(ROOT / "out" / ".dlt").as_posix(),
    )
    info = pipeline.run([customers(), orders(), order_items()])
    info.raise_on_failed_jobs()

    con = duckdb.connect(WAREHOUSE.as_posix())
    con.execute((ROOT / "pipeline" / "models.sql").read_text())
    con.close()


if __name__ == "__main__":
    main()
