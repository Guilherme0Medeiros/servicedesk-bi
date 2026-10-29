"""Inspeção somente leitura de fontes oficiais em Src de um arquivo .msapp.

Extrai apenas .pa.yaml para .local (ignorado pelo Git), sem modificar o pacote.
Não lê nem exporta arquivos de conexões. Não publica nem reempacota o app.
"""
import argparse
import json
import re
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def inspect(package, destination=None):
    destination = Path(destination or ROOT / ".local/powerapps-inspection").resolve()
    destination.mkdir(parents=True, exist_ok=True)
    sources = []
    total = 0
    with ZipFile(package) as archive:
        for entry in archive.infolist():
            path = PurePosixPath(entry.filename.replace("\\", "/"))
            if not path.parts or path.parts[0].lower() != "src" or not path.name.endswith(".pa.yaml"):
                continue
            if path.is_absolute() or ".." in path.parts or any(":" in part for part in path.parts):
                raise ValueError("Caminho inseguro no pacote")
            total += entry.file_size
            if entry.file_size > 20_000_000 or total > 100_000_000:
                raise ValueError("Fontes excedem o limite de inspeção")
            target = (destination / Path(*path.parts)).resolve()
            if not target.is_relative_to(destination):
                raise ValueError("Destino fora do diretório de inspeção")
            content = archive.read(entry).decode("utf-8-sig")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
            controls = []
            for match in re.finditer(r"(?m)^([ \t]*)(?:- )?([A-Za-z_][\w]*)\s*:\s*\n\s+Control:\s*([^\n]+)", content):
                controls.append({"name": match.group(2), "type": match.group(3).strip()})
            sources.append({"file": str(path), "controls": controls})
    report = {"status": "sources_extracted" if sources else "no_pa_yaml_sources", "sources": sources,
              "note": "Somente inspeção. Fontes extraídas não foram alteradas nem carregadas no Studio."}
    (destination / "inspection.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    args = parser.parse_args()
    result = inspect(args.package)
    print(json.dumps(result, ensure_ascii=False, indent=2))
