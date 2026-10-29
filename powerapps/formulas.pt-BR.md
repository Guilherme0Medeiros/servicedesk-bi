# Fórmulas Power Apps — pt-BR

Referências para o app gerado. Não é um aplicativo importável. Validação no Studio pendente.

Os nomes de botões, cartões e labels são alvos de referência; confira os nomes reais antes de aplicar. Os Dropdowns/ComboBoxes pressupõem controles clássicos.

Não adicione SourceID/SourceCreated ao formulário editável. Preserve DataField dos cartões. Mantenha ResolvedAt no formulário, oculto, para enviar sua regra de atualização.

A galeria é ordenada por inserção na lista (Created). Abertura histórica exibida usa SourceCreated quando disponível. Não há coleção local truncando os registros.

## EditForm1.Item

```powerfx
BrowseGallery1.Selected
```

## EditForm1.OnSuccess

```powerfx
Notify("Chamado salvo com sucesso."; NotificationType.Success);; Refresh(Tickets);; Navigate(BrowseScreen1; ScreenTransition.None)
```

## EditForm1.OnFailure

```powerfx
Notify("Não foi possível salvar. " & EditForm1.Error; NotificationType.Error)
```

## Salvar.OnSelect

```powerfx
If(EditForm1.Valid; SubmitForm(EditForm1); Notify("Preencha os campos obrigatórios."; NotificationType.Error))
```

## Novo.OnSelect

```powerfx
NewForm(EditForm1);; Navigate(EditScreen1; ScreenTransition.None)
```

## Editar.OnSelect

```powerfx
EditForm(EditForm1);; Navigate(EditScreen1; ScreenTransition.None)
```

## Cancelar.OnSelect

```powerfx
ResetForm(EditForm1);; Navigate(BrowseScreen1; ScreenTransition.None)
```

## Status_DataCard.Update

```powerfx
If(EditForm1.Mode = FormMode.New; {Value: "Aberto"}; cmbStatus.Selected)
```

## Status_DataCard.Visible

```powerfx
EditForm1.Mode <> FormMode.New
```

## cmbStatus.Items

```powerfx
Choices([@Tickets].Status)
```

## ResolvedAt_DataCard.Visible

```powerfx
false
```

## ResolvedAt_DataCard.Update

```powerfx
If(EditForm1.Mode = FormMode.New; Blank(); cmbStatus.Selected.Value = "Resolvido"; Coalesce(EditForm1.Item.ResolvedAt; Now()); Blank())
```

## ddStatus.Items

```powerfx
["Todos"; "Aberto"; "Em andamento"; "Resolvido"]
```

## ddStatus.Default

```powerfx
"Todos"
```

## ddPriority.Items

```powerfx
["Todas"; "Baixa"; "Média"; "Alta"; "Crítica"]
```

## ddPriority.Default

```powerfx
"Todas"
```

## BrowseGallery1.Items

```powerfx
SortByColumns(
    Filter(
        [@Tickets];
        StartsWith(Title; TextSearchBox1.Text);
        (ddStatus.Selected.Value = "Todos" || Status.Value = ddStatus.Selected.Value);
        (ddPriority.Selected.Value = "Todas" || Priority.Value = ddPriority.Selected.Value)
    );
    "Created";
    SortOrder.Descending
)
```

## LabelAberturaNaGaleria.Text

```powerfx
Text(Coalesce(ThisItem.SourceCreated; ThisItem.Created); "dd/mm/yyyy hh:mm")
```

## LabelStatusNaGaleria.Text

```powerfx
ThisItem.Status.Value
```

## LabelStatusNaGaleria.Color

```powerfx
Switch(ThisItem.Status.Value; "Resolvido"; ColorValue("#15803D"); "Em andamento"; ColorValue("#92400E"); ColorValue("#1E3A5F"))
```

## LabelPrioridadeNaGaleria.Text

```powerfx
ThisItem.Priority.Value
```

## LabelPrioridadeNaGaleria.Color

```powerfx
If(ThisItem.Priority.Value = "Crítica"; ColorValue("#DC2626"); ColorValue("#1E3A5F"))
```

## LabelDepartamentoNaGaleria.Text

```powerfx
ThisItem.Department.Value
```

## LabelNumeroNaGaleria.Text

```powerfx
"#" & Text(ThisItem.ID)
```

## Tela.Fill

```powerfx
ColorValue("#F4F6F8")
```

## Cabecalho.Fill

```powerfx
ColorValue("#1E3A5F")
```

## Cabecalho.Color

```powerfx
ColorValue("#FFFFFF")
```
