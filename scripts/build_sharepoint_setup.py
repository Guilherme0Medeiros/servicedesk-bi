"""Gera automação para executar na sessão SharePoint do próprio usuário."""
import csv
import json
from pathlib import Path

from generate_data import CATEGORIES, DEPARTMENTS, FIELDS, PRIORITIES, STATUSES
from validate_data import validate

ROOT = Path(__file__).resolve().parents[1]


def build():
    with (ROOT / "data/tickets.csv").open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != FIELDS:
            raise ValueError("Cabeçalho inesperado")
        rows = list(reader)
    validate(rows)
    payload = {"rows": rows, "departments": DEPARTMENTS, "categories": CATEGORIES,
               "priorities": PRIORITIES, "statuses": STATUSES}
    template = (ROOT / "scripts/sharepoint_setup.template.js").read_text(encoding="utf-8")
    result = template.replace("/*__PAYLOAD__*/", json.dumps(payload, ensure_ascii=False))
    output = ROOT / "data/setup-tickets-sharepoint.js"
    output.write_text(result, encoding="utf-8")
    print(f"Pronto: {output}")


if __name__ == "__main__":
    build()
