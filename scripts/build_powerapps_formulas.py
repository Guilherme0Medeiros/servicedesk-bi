"""Gera fórmulas para aplicar a controles existentes no Power Apps Studio.

Não cria/publica aplicativos. Os nomes abaixo devem ser conferidos no app real.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

FORMULAS = [
    ("EditForm1", "Item", "BrowseGallery1.Selected"),
    ("EditForm1", "OnSuccess", 'Notify("Chamado salvo com sucesso.", NotificationType.Success); Refresh(Tickets); Navigate(BrowseScreen1, ScreenTransition.None)'),
    ("EditForm1", "OnFailure", 'Notify("Não foi possível salvar. " & EditForm1.Error, NotificationType.Error)'),
    ("Salvar", "OnSelect", 'If(EditForm1.Valid, SubmitForm(EditForm1), Notify("Preencha os campos obrigatórios.", NotificationType.Error))'),
    ("Novo", "OnSelect", 'NewForm(EditForm1); Navigate(EditScreen1, ScreenTransition.None)'),
    ("Editar", "OnSelect", 'EditForm(EditForm1); Navigate(EditScreen1, ScreenTransition.None)'),
    ("Cancelar", "OnSelect", 'ResetForm(EditForm1); Navigate(BrowseScreen1, ScreenTransition.None)'),
    ("Status_DataCard", "Update", 'If(EditForm1.Mode = FormMode.New, {Value: "Aberto"}, cmbStatus.Selected)'),
    ("Status_DataCard", "Visible", 'EditForm1.Mode <> FormMode.New'),
    ("cmbStatus", "Items", 'Choices([@Tickets].Status)'),
    ("ResolvedAt_DataCard", "Visible", 'false'),
    ("ResolvedAt_DataCard", "Update", 'If(EditForm1.Mode = FormMode.New, Blank(), cmbStatus.Selected.Value = "Resolvido", Coalesce(EditForm1.Item.ResolvedAt, Now()), Blank())'),
    ("ddStatus", "Items", '["Todos", "Aberto", "Em andamento", "Resolvido"]'),
    ("ddStatus", "Default", '"Todos"'),
    ("ddPriority", "Items", '["Todas", "Baixa", "Média", "Alta", "Crítica"]'),
    ("ddPriority", "Default", '"Todas"'),
    ("BrowseGallery1", "Items", '''SortByColumns(
    Filter(
        [@Tickets],
        StartsWith(Title, TextSearchBox1.Text),
        (ddStatus.Selected.Value = "Todos" || Status.Value = ddStatus.Selected.Value),
        (ddPriority.Selected.Value = "Todas" || Priority.Value = ddPriority.Selected.Value)
    ),
    "Created",
    SortOrder.Descending
)'''),
    ("LabelAberturaNaGaleria", "Text", 'Text(Coalesce(ThisItem.SourceCreated, ThisItem.Created), "dd/mm/yyyy hh:mm")'),
    ("LabelStatusNaGaleria", "Text", 'ThisItem.Status.Value'),
    ("LabelStatusNaGaleria", "Color", 'Switch(ThisItem.Status.Value, "Resolvido", ColorValue("#15803D"), "Em andamento", ColorValue("#92400E"), ColorValue("#1E3A5F"))'),
    ("LabelPrioridadeNaGaleria", "Text", 'ThisItem.Priority.Value'),
    ("LabelPrioridadeNaGaleria", "Color", 'If(ThisItem.Priority.Value = "Crítica", ColorValue("#DC2626"), ColorValue("#1E3A5F"))'),
    ("LabelDepartamentoNaGaleria", "Text", 'ThisItem.Department.Value'),
    ("LabelNumeroNaGaleria", "Text", '"#" & Text(ThisItem.ID)'),
    ("Tela", "Fill", 'ColorValue("#F4F6F8")'),
    ("Cabecalho", "Fill", 'ColorValue("#1E3A5F")'),
    ("Cabecalho", "Color", 'ColorValue("#FFFFFF")'),
]


def localize(expression):
    """Converte separadores en-US para pt-BR sem modificar strings Power Fx."""
    result = []
    quoted = False
    index = 0
    while index < len(expression):
        char = expression[index]
        if char == '"':
            if quoted and index + 1 < len(expression) and expression[index + 1] == '"':
                result.append('""')
                index += 2
                continue
            quoted = not quoted
        result.append(char if quoted else {",": ";", ";": ";;"}.get(char, char))
        index += 1
    if quoted:
        raise ValueError("String Power Fx não terminada")
    return "".join(result)


def build():
    for locale in ("en-US", "pt-BR"):
        sections = [f"# Fórmulas Power Apps — {locale}",
                    "Referências para o app gerado. Não é um aplicativo importável. Validação no Studio pendente.",
                    "Os nomes de botões, cartões e labels são alvos de referência; confira os nomes reais antes de aplicar. Os Dropdowns/ComboBoxes pressupõem controles clássicos.",
                    "Não adicione SourceID/SourceCreated ao formulário editável. Preserve DataField dos cartões. Mantenha ResolvedAt no formulário, oculto, para enviar sua regra de atualização.",
                    "A galeria é ordenada por inserção na lista (Created). Abertura histórica exibida usa SourceCreated quando disponível. Não há coleção local truncando os registros."]
        for control, prop, formula in FORMULAS:
            sections.append(f"## {control}.{prop}\n\n```powerfx\n{localize(formula) if locale == 'pt-BR' else formula}\n```")
        output = ROOT / "powerapps" / f"formulas.{locale}.md"
        output.write_text("\n\n".join(sections) + "\n", encoding="utf-8")
    manifest = [{"control": control, "property": prop, "en-US": formula, "pt-BR": localize(formula)}
                for control, prop, formula in FORMULAS]
    (ROOT / "powerapps/formulas.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Geradas {len(FORMULAS)} propriedades em pt-BR e en-US. Execução no Studio pendente.")


if __name__ == "__main__":
    build()
