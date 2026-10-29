"""Gera uma base fictícia reproduzível, sem dependências externas."""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEPARTMENTS = ["Produção", "Logística", "Recursos Humanos", "Financeiro", "Tecnologia da Informação", "Qualidade", "Administrativo"]
CATEGORIES = ["Suporte técnico", "Manutenção", "Infraestrutura", "Solicitação administrativa", "Problema operacional"]
PRIORITIES = ["Baixa", "Média", "Alta", "Crítica"]
STATUSES = ["Aberto", "Em andamento", "Resolvido"]
FIELDS = ["ID", "Title", "Description", "Requester", "Department", "Category", "Priority", "Status", "AssignedTo", "Created", "ResolvedAt"]


def generate():
    rng = random.Random(42)
    start = datetime(2026, 6, 1, 8)
    cutoff = datetime(2026, 12, 1)
    rows = []
    for number in range(1, 151):
        created = start + timedelta(minutes=rng.randrange(int((cutoff - start).total_seconds() / 60)))
        status = rng.choices(STATUSES, weights=[25, 25, 50])[0]
        category = rng.choice(CATEGORIES)
        resolved = min(created + timedelta(hours=rng.randint(1, 168)), cutoff) if status == "Resolvido" else None
        rows.append(dict(zip(FIELDS, [
            number, f"{category} — solicitação {number:03d}",
            f"Registro fictício {number:03d} para demonstração do atendimento interno.",
            f"Solicitante fictício {rng.randint(1, 30):02d}", rng.choice(DEPARTMENTS),
            category, rng.choice(PRIORITIES), status,
            "" if status == "Aberto" else f"Equipe de atendimento {rng.randint(1, 4):02d}",
            created.isoformat(timespec="seconds"),
            resolved.isoformat(timespec="seconds") if resolved else "",
        ])))
    return rows


if __name__ == "__main__":
    output = ROOT / "data" / "tickets.csv"
    output.parent.mkdir(exist_ok=True)
    with output.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(generate())
    print(f"150 registros gravados em {output}")
