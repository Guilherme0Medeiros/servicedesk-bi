"""Gera código para Colar código no Studio a partir da tela real exportada.

Não altera/reempacota o .msapp. Não publica. O Studio deverá validar o código.
"""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def bounds(text, name):
    lines = text.splitlines()
    matches = [(i, len(m.group(1))) for i, line in enumerate(lines)
               if (m := re.match(r"^(\s*)- " + re.escape(name) + r":$", line))]
    if len(matches) != 1:
        raise ValueError(f"Controle esperado uma vez: {name}; encontrados {len(matches)}")
    start, indent = matches[0]
    end = start + 1
    while end < len(lines) and (not lines[end].strip() or len(lines[end]) - len(lines[end].lstrip()) > indent):
        end += 1
    return lines, start, end, indent


def block(text, name):
    lines, start, end, indent = bounds(text, name)
    return "\n".join(line[indent:] for line in lines[start:end])


def replace_block(text, name, replacement):
    lines, start, end, indent = bounds(text, name)
    inserted = [(" " * indent + line) if line else "" for line in replacement.splitlines()]
    return "\n".join(lines[:start] + inserted + lines[end:])


def properties(text, name, changes):
    lines, start, end, indent = bounds(text, name)
    prop_indent = indent + 4
    prop_start = next(i for i in range(start, end) if lines[i] == " " * prop_indent + "Properties:")
    prop_end = prop_start + 1
    while prop_end < end and (not lines[prop_end].strip() or len(lines[prop_end]) - len(lines[prop_end].lstrip()) > prop_indent):
        prop_end += 1
    values = {}
    i = prop_start + 1
    while i < prop_end:
        match = re.match(r"^ {" + str(prop_indent + 2) + r"}([\w]+):\s*(.*)$", lines[i])
        if not match:
            raise ValueError(f"Propriedade não reconhecida em {name}: {lines[i]}")
        key, value = match.groups()
        entry = [lines[i]]
        i += 1
        while i < prop_end and len(lines[i]) - len(lines[i].lstrip()) > prop_indent + 2:
            entry.append(lines[i]); i += 1
        values[key] = entry
    for key, value in changes.items():
        if value is None:
            values.pop(key, None)
        else:
            values[key] = [" " * (prop_indent + 2) + key + ": |-",
                           " " * (prop_indent + 4) + "=" + value]
    rebuilt = [line for entry in values.values() for line in entry]
    return "\n".join(lines[:prop_start + 1] + rebuilt + lines[prop_end:])


def node(name, control, props, *, variant=None, children=None, extras=None):
    result = [f"- {name}:", f"    Control: {control}"]
    if variant:
        result.append(f"    Variant: {variant}")
    for key, value in (extras or {}).items():
        result.append(f"    {key}: {value}")
    result.append("    Properties:")
    for key, value in props.items():
        result.extend([f"      {key}: |-", f"        ={value}"])
    if children:
        result.append("    Children:")
        for child in children:
            result.extend("      " + line if line else "" for line in child.splitlines())
    return "\n".join(result)


def dropdown(name, items, default, *, form=False):
    return node(name, "Classic/DropDown@2.3.1", {
        "Items": items, "Default": default, "Value": '"Value"',
        "AccessibleLabel": "Parent.DisplayName" if form else ('"Filtrar status"' if name == "SdFilterStatus" else '"Filtrar prioridade"'),
        "AllowEmptySelection": "true" if form else "false", "DisplayMode": "Parent.DisplayMode" if form else "If(newMode || editMode || deleteMode, DisplayMode.Disabled, DisplayMode.Edit)",
        "BorderColor": 'ColorValue("#CBD5E1")', "Color": 'ColorValue("#1E3A5F")',
        "Fill": "Color.White", "Font": "Font.'Segoe UI'", "Size": "11", "Height": "40",
        "Width": "Parent.Width - 48" if form else "Parent.Width - 8",
        "X": "24" if form else "0", "Y": "40" if form else "0",
        **({"ChevronBackground": 'ColorValue("#1E3A5F")', "ChevronFill": "Color.White"}),
    })


def card(field, label, index, *, kind="text", required=True):
    control = "Sd" + field
    if kind == "choice":
        default = 'If(Form1.Mode = FormMode.New, "Aberto", Coalesce(Parent.Default.Value, "Aberto"))' if field == "Status" else 'Coalesce(Parent.Default.Value, "Média")' if field == "Priority" else 'Parent.Default.Value'
        input_control = dropdown(control, f"Choices([@Tickets].{field})", default, form=True)
        update = f"{control}.Selected"
        if field == "Status":
            update = 'If(Form1.Mode = FormMode.New, {Value: "Aberto"}, SdStatus.Selected)'
        variant = "ClassicComboBoxEdit"
    elif kind == "date":
        input_control = node(control, "Label@2.5.1", {
            "Text": 'If(IsBlank(Parent.Default), "Ainda não resolvido", Text(Parent.Default, "dd/mm/yyyy hh:mm"))',
            "Width": "Parent.Width - 48", "X": "24", "Y": "40", "Height": "40", "Size": "11"})
        update = 'If(Form1.Mode = FormMode.New, Blank(), SdStatus.Selected.Value = "Resolvido", Coalesce(Form1.Item.ResolvedAt, Now()), Blank())'
        variant = "ClassicDateTimeEdit"
    else:
        input_control = node(control, "Classic/TextInput@2.3.2", {
            "Default": 'Coalesce(Parent.Default, "")', "DisplayMode": "Parent.DisplayMode",
            "AccessibleLabel": "Parent.DisplayName", "MaxLength": "63999" if field == "Description" else "255",
            "Mode": "TextMode.MultiLine" if field == "Description" else "TextMode.SingleLine",
            "Height": "88" if field == "Description" else "40", "Width": "Parent.Width - 48",
            "X": "24", "Y": "40", "Size": "11", "Font": "Font.'Segoe UI'",
            "BorderColor": 'If(IsBlank(Parent.Error), ColorValue("#CBD5E1"), Color.Red)',
            "Fill": "Color.White", "PaddingLeft": "10", "DelayOutput": "true"})
        update = f"Trim({control}.Text)"
        variant = "ClassicTextualEdit"
    children = [node(control + "Key", "Label@2.5.1", {
        "Text": 'Parent.DisplayName & If(Parent.Required, " *", "")', "X": "24", "Y": "8",
        "Width": "Parent.Width - 48", "Height": "28", "Size": "11", "FontWeight": "FontWeight.Semibold",
        "Color": 'ColorValue("#1E3A5F")'}), input_control,
        node(control + "Error", "Label@2.5.1", {
            "Text": "Parent.Error", "Color": "Color.Red", "Size": "10", "X": "24",
            "Y": "130" if field == "Description" else "82", "Width": "Parent.Width - 48",
            "Height": "24", "Visible": "!IsBlank(Parent.Error)", "Live": "Live.Assertive"})]
    props = {"DataField": json.dumps(field), "Default": f"ThisItem.{field}",
             "DisplayName": json.dumps(label, ensure_ascii=False), "Required": str(required).lower(),
             "Update": update, "Width": "Parent.Width", "Height": "160" if field == "Description" else "112",
             "X": "0", "Y": str(index)}
    if field == "Status":
        props["Visible"] = "Form1.Mode <> FormMode.New"
    return node(field + "_SdCard", "TypedDataCard@1.0.8", props, variant=variant,
                extras={"IsLocked": "false"}, children=children)


def build(package, output=None):
    with ZipFile(package) as archive:
        source = archive.read("Src/MainScreen1.pa.yaml").decode("utf-8-sig")
        datasource = json.loads(archive.read("References/DataSources.json"))
    tickets = next(ds for ds in datasource["DataSources"] if ds["Name"] == "Tickets")
    names = tickets["ConnectedDataSourceInfoNameMapping"]
    if isinstance(names, str):
        names = json.loads(names)
    expected = ["Description", "Requester", "Department", "Category", "Priority", "Status", "AssignedTo", "ResolvedAt", "SourceID", "SourceCreated"]
    if any(names.get(field) != field for field in expected):
        raise ValueError("O esquema exportado não contém todos os campos esperados com os nomes confirmados")
    title = names["Title"]
    created = names["Created"]
    def ref(name):
        return "'" + name.replace("'", "''") + "'"
    original = block(source, "ScreenContainer1")
    text = original.replace("RGBA(0, 120, 212, 1)", 'ColorValue("#1E3A5F")')
    text = properties(text, "ScreenContainer1", {"Fill": 'ColorValue("#F4F6F8")', "LayoutGap": "12"})
    text = properties(text, "TableNameLabel1", {"Text": '"Internal Service Desk"', "Size": "20"})
    text = properties(text, "SearchInput1", {"HintText": '"Pesquisar pelo início do título"', "AccessibleLabel": '"Pesquisar chamados"'})
    text = properties(text, "NewRecordLabel1", {"Text": '"Novo chamado"', "OnSelect": "Select(NewRecordAddIcon1)"})
    text = properties(text, "NewRecordAddIcon1", {"OnSelect": "ResetForm(Form1); NewForm(Form1); UpdateContext({newMode: true, editMode: false, deleteMode: false})"})
    text = properties(text, "RecordsGallery1", {
        "Items": f'SortByColumns(Filter([@Tickets], StartsWith({ref(title)}, SearchInput1.Text), (SdFilterStatus.Selected.Value = "Todos" || Status.Value = SdFilterStatus.Selected.Value), (SdFilterPriority.Selected.Value = "Todas" || Priority.Value = SdFilterPriority.Selected.Value)), "Created", SortOrder.Descending)',
        "TemplateSize": "140", "TemplateFill": 'If(ThisItem.IsSelected, ColorValue("#E8EEF5"), Color.White)',
        "Fill": "Color.White", "DisplayMode": "If(newMode || editMode || deleteMode, DisplayMode.Disabled, DisplayMode.Edit)"})
    text = properties(text, "Subtitle1", {"Text": '"#" & Text(ThisItem.ID) & " · " & ThisItem.Department.Value', "Size": "10"})
    text = properties(text, "Body1", {"Text": f'ThisItem.Status.Value & " · " & ThisItem.Priority.Value & Char(10) & Text(Coalesce(ThisItem.SourceCreated, ThisItem.{ref(created)}), "dd/mm/yyyy hh:mm")',
                                         "Height": "44", "Size": "10", "Color": 'If(ThisItem.Priority.Value = "Crítica", ColorValue("#DC2626"), ColorValue("#475569"))'})
    text = properties(text, "SelectedRecordTitle1", {"Text": f'If(newMode, "Novo chamado", "#" & Text(Form1.Item.ID) & " · " & Form1.Item.{ref(title)})'})
    text = properties(text, "SubmitFormButton1", {"OnSelect": 'If(Form1.Valid && !IsBlank(Trim(DataCardValue1.Text)) && !IsBlank(Trim(SdDescription.Text)) && !IsBlank(Trim(SdRequester.Text)), SubmitForm(Form1), Notify("Preencha os campos obrigatórios.", NotificationType.Error))', "Tooltip": '"Salvar chamado"'})
    text = properties(text, "EditIconButton1", {"OnSelect": "UpdateContext({editMode: true, newMode: false, selectedRecord: Form1.Item}); EditForm(Form1)"})
    text = properties(text, "DeleteIconButton1", {"OnSelect": "UpdateContext({deleteMode: true, deleteCancelled: false, selectedRecord: Form1.Item})"})
    text = properties(text, "Form1", {"NumberOfColumns": "1", "Item": "If(newMode, Defaults([@Tickets]), Coalesce(CurrentItem, RecordsGallery1.Selected))",
        "OnSuccess": 'Refresh(Tickets); UpdateContext({CurrentItem: Self.LastSubmit, editMode: false, newMode: false, itemSelected: true}); Notify("Chamado salvo com sucesso.", NotificationType.Success)',
        "OnFailure": 'Notify("Não foi possível salvar. " & Self.Error, NotificationType.Error)'})
    title_card = next(name for name in re.findall(r"- ([^:]+):", block(text, "Form1")) if name.endswith("_DataCard1") and name.startswith(title))
    text = properties(text, title_card, {"Required": "true", "Width": "Parent.Width", "Height": "112", "Update": "Trim(DataCardValue1.Text)", "X": "0", "Y": "0", "DisplayName": '"Título"'})
    text = properties(text, "DataCardValue1", {"Height": "40", "Size": "11", "PaddingLeft": "10"})
    cards = [block(text, title_card)]
    configs = [("Description", "Descrição", "text", True), ("Requester", "Solicitante", "text", True),
               ("Department", "Departamento", "choice", True), ("Category", "Categoria", "choice", True),
               ("Priority", "Prioridade", "choice", True), ("Status", "Status", "choice", True),
               ("AssignedTo", "Responsável", "text", False), ("ResolvedAt", "Resolução", "date", False)]
    for i, (field, label, kind, required) in enumerate(configs, 1):
        cards.append(card(field, label, i, kind=kind, required=required))
    form = block(text, "Form1")
    lines = form.splitlines()
    children_at = lines.index("    Children:")
    form = "\n".join(lines[:children_at + 1]) + "\n" + "\n".join("\n".join("      " + line for line in child.splitlines()) for child in cards)
    text = replace_block(text, "Form1", form)
    text = properties(text, "ConfirmDeleteButton1", {"Fill": 'ColorValue("#DC2626")', "OnSelect": 'IfError(Remove([@Tickets], selectedRecord); true, Notify("Não foi possível excluir o chamado.", NotificationType.Error); false, Refresh(Tickets); UpdateContext({CurrentItem: First([@Tickets]), itemSelected: false, editMode: false, newMode: false, deleteMode: false}); Notify("Chamado excluído.", NotificationType.Success); true)'})
    filters = node("SdFilters", "GroupContainer@1.5.0", {
        "LayoutDirection": "LayoutDirection.Vertical", "FillPortions": "0", "Height": "96",
        "LayoutGap": "8", "LayoutMinWidth": "0", "DropShadow": "DropShadow.None",
        "DisplayMode": "If(newMode || editMode || deleteMode, DisplayMode.Disabled, DisplayMode.Edit)"}, variant="AutoLayout", children=[
            dropdown("SdFilterStatus", '["Todos", "Aberto", "Em andamento", "Resolvido"]', '"Todos"'),
            dropdown("SdFilterPriority", '["Todas", "Baixa", "Média", "Alta", "Crítica"]', '"Todas"')])
    lines, start, _, indent = bounds(text, "NewRecordButtonBarContainer1")
    lines[start:start] = [" " * indent + line for line in filters.splitlines()]
    text = "\n".join(lines) + "\n"
    output = Path(output or ROOT / "powerapps/generated/ServiceDesk.paste.yaml")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding="utf-8")
    report = {"screen": "MainScreen1", "replace_control": "ScreenContainer1", "form": "Form1", "gallery": "RecordsGallery1",
              "form_cards": 9, "source_mapping": {key: names[key] for key in ["Title", "Created", *expected]},
              "studio_validation": "pending", "original_msapp_modified": False}
    output.with_suffix(".report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    args = parser.parse_args()
    print(build(args.package))
