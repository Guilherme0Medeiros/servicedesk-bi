"""Prepara cópias para importação MANUAL; não acessa serviços Microsoft."""
import csv
from datetime import datetime
from pathlib import Path

from generate_data import FIELDS
from validate_data import validate

ROOT = Path(__file__).resolve().parents[1]
IMPORT_FIELDS = ["Title", "Description", "Requester", "Department", "Category", "Priority", "Status", "AssignedTo", "ResolvedAt", "SourceID", "SourceCreated"]


def prepare():
    with (ROOT / "data" / "tickets.csv").open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != FIELDS:
            raise ValueError("Cabeçalho inesperado")
        rows = list(reader)
    validate(rows)
    imported = []
    for row in rows:
        item = {field: row[field] for field in IMPORT_FIELDS if field not in ("SourceID", "SourceCreated")}
        item.update(SourceID=row["ID"], SourceCreated=row["Created"])
        imported.append(item)
    for name, delimiter, local_dates in [
        ("tickets-sharepoint.csv", ",", False),
        ("tickets-sharepoint-grid.tsv", "\t", True),
    ]:
        with (ROOT / "data" / name).open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=IMPORT_FIELDS, delimiter=delimiter)
            writer.writeheader()
            for item in imported:
                output = dict(item)
                if local_dates:
                    for field in ("ResolvedAt", "SourceCreated"):
                        if output[field]:
                            output[field] = datetime.fromisoformat(output[field]).strftime("%d/%m/%Y %H:%M:%S")
                writer.writerow(output)
        print(f"Preparado: {name} ({len(imported)} registros)")


if __name__ == "__main__":
    prepare()
