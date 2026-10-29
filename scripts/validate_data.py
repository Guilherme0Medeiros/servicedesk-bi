"""Valida o CSV e publica totais de referência para conferência no Power BI."""
import csv
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from generate_data import CATEGORIES, DEPARTMENTS, FIELDS, PRIORITIES, STATUSES

ROOT = Path(__file__).resolve().parents[1]


def validate(rows):
    if len(rows) != 150:
        raise ValueError("A base deve conter 150 registros")
    ids, hours = set(), []
    for row in rows:
        identifier = int(row["ID"])
        if identifier <= 0 or identifier in ids:
            raise ValueError("ID inválido ou duplicado")
        ids.add(identifier)
        for field in FIELDS:
            if field not in ("AssignedTo", "ResolvedAt") and not row[field].strip():
                raise ValueError(f"Campo obrigatório vazio: {identifier}/{field}")
        for field, allowed in [("Department", DEPARTMENTS), ("Category", CATEGORIES), ("Priority", PRIORITIES), ("Status", STATUSES)]:
            if row[field] not in allowed:
                raise ValueError(f"Escolha inválida: {identifier}/{field}")
        created = datetime.fromisoformat(row["Created"])
        if not datetime(2026, 6, 1) <= created < datetime(2026, 12, 1):
            raise ValueError("Criação fora do período da amostra")
        if row["Status"] == "Resolvido":
            resolved = datetime.fromisoformat(row["ResolvedAt"])
            if resolved < created or resolved > datetime(2026, 12, 1):
                raise ValueError("Data de resolução inconsistente")
            hours.append((resolved - created).total_seconds() / 3600)
        elif row["ResolvedAt"]:
            raise ValueError("Chamado pendente com data de resolução")
    counts = Counter(row["Status"] for row in rows)
    return {
        "total": len(rows), "abertos": counts["Aberto"],
        "em_andamento": counts["Em andamento"], "resolvidos": counts["Resolvido"],
        "pendentes": counts["Aberto"] + counts["Em andamento"],
        "taxa_resolucao": counts["Resolvido"] / len(rows),
        "tempo_medio_resolucao_horas": sum(hours) / len(hours) if hours else None,
        "criticos": sum(row["Priority"] == "Crítica" for row in rows),
        "por_departamento": dict(sorted(Counter(row["Department"] for row in rows).items())),
        "por_mes": dict(sorted(Counter(row["Created"][:7] for row in rows).items())),
    }


if __name__ == "__main__":
    with (ROOT / "data" / "tickets.csv").open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != FIELDS:
            raise ValueError("Cabeçalho inesperado")
        result = validate(list(reader))
    (ROOT / "data" / "expected_metrics.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
