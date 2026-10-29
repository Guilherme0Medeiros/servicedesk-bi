"""Gera um projeto PBIP/PBIR a partir do relatório e metadados reais.

O PBIX original é somente lido. A cópia privada fica em .local; a pública
usa parâmetros de conexão fictícios. Não publica no Power BI Service.
"""
import argparse
import copy
import json
import re
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://developer.microsoft.com/json-schemas/fabric/item/report/"
MEASURES = ["Total de chamados", "Chamados pendentes", "Chamados resolvidos", "Taxa de resolução", "Tempo médio de resolução (h)"]
COLORS = ["#2563EB", "#14B8A6", "#F59E0B", "#8B5CF6", "#EC4899", "#64748B", "#06B6D4"]


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def literal(value):
    if isinstance(value, bool):
        encoded = str(value).lower()
    elif isinstance(value, (int, float)):
        encoded = str(value) + "D"
    else:
        encoded = "'" + value.replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": encoded}}}


def color(value):
    return {"solid": {"color": literal(value)}}


def formatting(title=None, background="#FFFFFF"):
    title_props = {"show": literal(bool(title))}
    if title:
        title_props.update(text=literal(title), fontSize=literal(12), fontColor=color("#1E3A5F"), fontFamily=literal("Segoe UI"), bold=literal(True))
    return {
        "title": [{"properties": title_props}],
        "background": [{"properties": {"show": literal(True), "color": color(background), "transparency": literal(0)}}],
        "border": [{"properties": {"show": literal(True), "color": color("#E2E8F0"), "radius": literal(8)}}],
    }


def field(name, measure=False):
    return {"Measure" if measure else "Column": {"Expression": {"SourceRef": {"Entity": "Tickets"}}, "Property": name}}


def projection(name, measure=False, label=None):
    return {"field": field(name, measure), "queryRef": "Tickets." + name, "nativeQueryRef": label or name,
            "displayName": label or name}


def visual(name, kind, x, y, width, height, order, *, title=None, roles=None, objects=None, sort=None):
    config = {"visualType": kind, "drillFilterOtherVisuals": True, "visualContainerObjects": formatting(title)}
    if roles:
        config["query"] = {"queryState": {role: {"projections": fields} for role, fields in roles.items()}}
        if sort:
            column, is_measure, direction = sort
            config["query"]["sortDefinition"] = {"sort": [{"field": field(column, is_measure), "direction": direction}], "isDefaultSort": False}
    if objects:
        config["objects"] = objects
    return {"$schema": BASE + "definition/visualContainer/2.0.0/schema.json", "name": name,
            "position": {"x": x, "y": y, "width": width, "height": height, "z": order, "tabOrder": order}, "visual": config}


def build(pbix, model_path):
    exported = json.loads(model_path.read_text(encoding="utf-8-sig"))
    tickets = next(table for table in exported["model"]["tables"] if table["name"] == "Tickets")
    originals = {measure["name"]: measure for measure in tickets.get("measures", [])}
    if any(name not in originals for name in MEASURES):
        raise ValueError("O modelo precisa conter as cinco medidas validadas")
    query = (ROOT / ".local/powerbi/Tickets.pq").read_text(encoding="utf-8")
    site = re.search(r'SiteUrl = "([^"]+)"', query).group(1)
    list_id = re.search(r'ListId = "([^"]+)"', query).group(1)
    m_template = (ROOT / "powerbi/tickets-sharepoint.pq").read_text(encoding="utf-8")
    m_template = m_template.replace('SiteUrl = "https://SEU_TENANT.sharepoint.com/SEU_SITE"', "SiteUrl = pSiteUrl")
    m_template = m_template.replace('ListId = "ID_DA_LISTA_TICKETS"', "ListId = pListId")

    columns = []
    allowed = {"name", "dataType", "sourceColumn", "formatString", "isHidden", "summarizeBy", "dataCategory", "lineageTag"}
    for column in tickets["columns"]:
        if column["name"].startswith("RowNumber-"):
            continue
        clean = {key: value for key, value in column.items() if key in allowed}
        if clean["name"] in {"ID", "SourceID"}:
            clean["summarizeBy"] = "none"
        columns.append(clean)
    columns.extend([
        {"type": "calculated", "name": "DataCriacao", "dataType": "dateTime", "expression": "DATE(YEAR(Tickets[Created]), MONTH(Tickets[Created]), DAY(Tickets[Created]))", "formatString": "dd/MM/yyyy", "summarizeBy": "none"},
        {"type": "calculated", "name": "MesCriacao", "dataType": "dateTime", "expression": "DATE(YEAR(Tickets[Created]), MONTH(Tickets[Created]), 1)", "formatString": "mmm yyyy", "summarizeBy": "none"},
    ])
    measures = []
    for name in MEASURES:
        original = originals[name]
        measures.append({"name": name, "expression": original["expression"],
                         "formatString": "0.00%" if name == "Taxa de resolução" else "0.00" if name.startswith("Tempo médio") else "0"})
    table = {"name": "Tickets", "columns": columns, "measures": measures,
             "partitions": [{"name": "Tickets", "mode": "import", "source": {"type": "m", "expression": m_template}}]}
    database = {"name": "InternalServiceDesk", "compatibilityLevel": exported["compatibilityLevel"], "model": {
        "culture": "pt-BR", "sourceQueryCulture": "pt-BR", "defaultPowerBIDataSourceVersion": "powerBI_V3",
        "tables": [table], "annotations": [{"name": "__PBI_TimeIntelligenceEnabled", "value": "0"}]
    }}
    with ZipFile(pbix) as archive:
        source_report = json.loads(archive.read("Report/definition/report.json"))
        base_theme = source_report["themeCollection"]["baseTheme"]["name"]
        base_bytes = archive.read(f"Report/StaticResources/SharedResources/BaseThemes/{base_theme}.json")

    visuals = []
    header = visual("sd_header", "textbox", 32, 20, 1536, 82, 0, objects={"general": [{"properties": {"paragraphs": [
        {"textRuns": [{"value": "INTERNAL SERVICE DESK", "textStyle": {"fontFamily": "Segoe UI", "fontSize": "26px", "fontWeight": "bold", "color": "#FFFFFF"}}]},
        {"textRuns": [{"value": "Visão Operacional  ·  Gestão de chamados internos", "textStyle": {"fontFamily": "Segoe UI", "fontSize": "13px", "color": "#DBEAFE"}}]}
    ]}}]})
    header["visual"]["visualContainerObjects"] = formatting(background="#1E3A5F")
    visuals.append(header)
    filter_columns = [("DataCriacao", "Período"), ("Department", "Departamento"), ("Category", "Categoria"), ("Priority", "Prioridade"), ("Status", "Status")]
    for index, (column, label) in enumerate(filter_columns):
        visuals.append(visual(f"sd_filter_{column.lower()}", "slicer", 32 + index * 310, 118, 296, 88, 10 + index,
            title=label, roles={"Values": [projection(column, label=label)]},
            objects={"data": [{"properties": {"mode": literal("Between" if column == "DataCriacao" else "Dropdown")}}],
                     "header": [{"properties": {"show": literal(False)}}],
                     "selection": [{"properties": {"singleSelect": literal(False)}}]}))
    for index, name in enumerate(MEASURES):
        visuals.append(visual(f"sd_kpi_{index}", "cardVisual", 32 + index * 310, 224, 296, 126, 20 + index,
            roles={"Data": [projection(name, True)]}))
    charts = [
        ("department", "clusteredBarChart", "Department", "Chamados por departamento", 32, 374, 620, 274),
        ("category", "clusteredBarChart", "Category", "Chamados por categoria", 672, 374, 580, 274),
        ("priority", "clusteredColumnChart", "Priority", "Distribuição por prioridade", 1272, 374, 296, 274),
        ("monthly", "lineChart", "MesCriacao", "Evolução mensal dos chamados", 32, 672, 928, 282),
        ("status", "clusteredBarChart", "Status", "Distribuição por status", 980, 672, 588, 282),
    ]
    for index, (name, kind, column, title, x, y, width, height) in enumerate(charts):
        visuals.append(visual("sd_chart_" + name, kind, x, y, width, height, 40 + index,
            title=title, roles={"Category": [projection(column)], "Y": [projection(MEASURES[0], True)]},
            sort=(column, False, "Ascending") if column == "MesCriacao" else (MEASURES[0], True, "Descending"),
            objects={"categoryAxis": [{"properties": {"showAxisTitle": literal(False)}}],
                     "valueAxis": [{"properties": {"showAxisTitle": literal(False)}}]}))
    footer = visual("sd_footer", "textbox", 32, 966, 1536, 26, 60,
        objects={"general": [{"properties": {"paragraphs": [{"textRuns": [{"value": "DADOS SINTÉTICOS  ·  Demonstração independente de portfólio  ·  Fonte: SharePoint Lists", "textStyle": {"fontFamily": "Segoe UI", "fontSize": "10px", "color": "#64748B"}}]}]}}]})
    footer["visual"]["visualContainerObjects"] = {"title": [{"properties": {"show": literal(False)}}], "background": [{"properties": {"show": literal(False)}}]}
    visuals.append(footer)
    report = {"$schema": BASE + "definition/report/2.0.0/schema.json", "themeCollection": {
        "baseTheme": {"name": base_theme, "reportVersionAtImport": "2.0", "type": "SharedResources"},
        "customTheme": {"name": "ServiceDeskTheme", "reportVersionAtImport": "2.0", "type": "RegisteredResources"}},
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources", "items": [{"name": base_theme, "path": f"BaseThemes/{base_theme}.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": "ServiceDeskTheme", "path": "ServiceDeskTheme.json", "type": "CustomTheme"}]}
        ]}
    theme = {"name": "Internal Service Desk", "dataColors": COLORS, "background": "#FFFFFF", "foreground": "#1E3A5F", "tableAccent": "#2563EB",
             "textClasses": {"label": {"fontFace": "Segoe UI", "fontSize": 11, "color": "#475569"},
                             "title": {"fontFace": "Segoe UI Semibold", "fontSize": 12, "color": "#1E3A5F"},
                             "callout": {"fontFace": "Segoe UI Semibold", "fontSize": 30, "color": "#1E3A5F"}}}
    page = {"$schema": BASE + "definition/page/2.0.0/schema.json", "name": "OperationalOverview", "displayName": "Visão Operacional",
            "displayOption": "FitToPage", "height": 1000, "width": 1600,
            "objects": {"background": [{"properties": {"color": color("#F4F6F8"), "transparency": literal(0)}}]}}
    destinations = [(ROOT / "powerbi/dashboard", False), (ROOT / ".local/dashboard", True)]
    for destination, private in destinations:
        model = copy.deepcopy(database)
        parameter_values = [("pSiteUrl", site if private else "https://SEU_TENANT.sharepoint.com/SEU_SITE"),
                            ("pListId", list_id if private else "ID_DA_LISTA_TICKETS")]
        model["model"]["expressions"] = [{"name": name, "kind": "m", "expression": json.dumps(value) + ' meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'} for name, value in parameter_values]
        write_json(destination / "InternalServiceDesk.SemanticModel/model.bim", model)
        write_json(destination / "InternalServiceDesk.SemanticModel/definition.pbism", {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json", "version": "1.0", "settings": {"qnaEnabled": False}})
        report_dir = destination / "InternalServiceDesk.Report"
        write_json(report_dir / "definition.pbir", {"$schema": BASE + "definitionProperties/2.0.0/schema.json", "version": "4.0", "datasetReference": {"byPath": {"path": "../InternalServiceDesk.SemanticModel"}}})
        write_json(report_dir / "definition/version.json", {"$schema": BASE + "definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
        write_json(report_dir / "definition/report.json", report)
        write_json(report_dir / "definition/pages/pages.json", {"$schema": BASE + "definition/pagesMetadata/1.0.0/schema.json", "pageOrder": ["OperationalOverview"], "activePageName": "OperationalOverview"})
        page_dir = report_dir / "definition/pages/OperationalOverview"
        write_json(page_dir / "page.json", page)
        for item in visuals:
            write_json(page_dir / "visuals" / item["name"] / "visual.json", item)
        theme_path = report_dir / f"StaticResources/SharedResources/BaseThemes/{base_theme}.json"
        theme_path.parent.mkdir(parents=True, exist_ok=True)
        theme_path.write_bytes(base_bytes)
        write_json(report_dir / "StaticResources/RegisteredResources/ServiceDeskTheme.json", theme)
        write_json(destination / "InternalServiceDesk.pbip", {"version": "1.0", "artifacts": [{"report": {"path": "InternalServiceDesk.Report"}}], "settings": {"enableAutoRecovery": True}})
        print(f"Projeto gerado ({'privado' if private else 'parametrizado'}): {destination}")
    print(f"{len(visuals)} visuais: 5 cartões, 5 filtros, 5 gráficos e 2 textos. Renderização no Desktop pendente.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pbix", type=Path, required=True)
    parser.add_argument("--model", type=Path, required=True)
    args = parser.parse_args()
    build(args.pbix, args.model)
