# Canvas App — configuração manual

**Atualização em 21/12/2026:** a automação da lista e a importação dos 150 chamados foram confirmadas pelo usuário. A próxima etapa segue o [fluxo de integração rápida](INTEGRATION.md), com fórmulas geradas nos dois idiomas e inspeção da cópia real `.msapp`. As regras deste guia continuam pendentes de execução no Studio.

Situação em 19/12/2026: aplicativo gerado e cadastro simples com persistência confirmados pelo usuário. Personalizações e fórmulas abaixo ainda precisam ser aplicadas e testadas. Continue no aplicativo existente; não execute novamente a geração descrita abaixo.

Primeiro atualize o esquema em **Dados → Tickets → … → Atualizar** e adicione os campos ao formulário. SourceID e SourceCreated são auxiliares da importação e devem permanecer fora do formulário de edição. Veja [a sequência completa](../docs/continuation.md).

Na lista `Tickets`, abra **Integrar → Power Apps → Criar um aplicativo**. Dê o nome `Internal Service Desk` e aguarde o Studio. O aplicativo gerado usa navegação, detalhes e edição; o mesmo formulário serve para novo e edição.

Confirme a fonte `Tickets`. As fórmulas abaixo assumem controles clássicos e os nomes `BrowseGallery1`, `BrowseScreen1`, `DetailScreen1`, `EditScreen1`, `EditForm1`. Ajuste caso o gerador use outros nomes. O campo Title pode aparecer como Título conforme o idioma.

## Formulário

Em EditForm1 → **Editar campos**, inclua Title, Description, Requester, Department, Category, Priority, Status, AssignedTo e ResolvedAt. ID e Created são somente leitura nos detalhes.

1. Mantenha os cartões obrigatórios conforme a lista.
2. Desbloqueie o cartão Status; renomeie seu ComboBox clássico para `cmbStatus`. Preserve Items = `Choices([@Tickets].Status)` e seleção única.
3. No cartão Status, defina Update com a fórmula abaixo. Oculte o cartão no modo novo; a lista também deve ter padrão Aberto.
4. No cartão ResolvedAt, preserve DataField, oculte o cartão e substitua Update pela fórmula abaixo. Não remova o cartão: o formulário precisa enviá-lo.
5. Oculte AssignedTo no modo novo se desejar; o campo permanece opcional.

As expressões usam sintaxe pt-BR: `;` separa argumentos e `;;` encadeia ações. Em editor en-US, use `,` e `;`, respectivamente. Cole uma propriedade por vez.

### Status: Update

```powerfx
If(EditForm1.Mode = FormMode.New; {Value: "Aberto"}; cmbStatus.Selected)
```

### Status: Visible

```powerfx
EditForm1.Mode <> FormMode.New
```

### ResolvedAt: Update

```powerfx
If(
    EditForm1.Mode = FormMode.New;
    Blank();
    cmbStatus.Selected.Value = "Resolvido";
    If(IsBlank(EditForm1.Item.ResolvedAt); Now(); EditForm1.Item.ResolvedAt);
    Blank()
)
```

### Botão Salvar: OnSelect

```powerfx
If(EditForm1.Valid; SubmitForm(EditForm1); Notify("Preencha os campos obrigatórios."; NotificationType.Error))
```

### EditForm1: OnSuccess

```powerfx
Notify("Chamado salvo com sucesso."; NotificationType.Success);;
Refresh(Tickets);;
Navigate(BrowseScreen1; ScreenTransition.None)
```

### EditForm1: OnFailure

```powerfx
Notify("Não foi possível salvar. " & EditForm1.Error; NotificationType.Error)
```

### Novo: OnSelect

```powerfx
NewForm(EditForm1);; Navigate(EditScreen1; ScreenTransition.None)
```

### Cancelar: OnSelect

```powerfx
ResetForm(EditForm1);; Navigate(BrowseScreen1; ScreenTransition.None)
```

Preserve Item = `BrowseGallery1.Selected` no formulário e nos detalhes. Para editar: `EditForm(EditForm1);; Navigate(EditScreen1; ScreenTransition.None)`.

## Pesquisa e filtros

Adicione Dropdowns clássicos `ddStatus` e `ddPriority` na tela da galeria. Items:

```powerfx
["Todos"; "Aberto"; "Em andamento"; "Resolvido"]
```

```powerfx
["Todas"; "Baixa"; "Média"; "Alta"; "Crítica"]
```

Defina Default como `"Todos"` e `"Todas"`. O campo de busca deve se chamar `TextSearchBox1`. Em BrowseGallery1.Items:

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

A busca usa início do título. Confira avisos de delegação no Studio; a base de 150 registros não comprova comportamento com listas grandes. Teste combinações de filtros antes de publicar.

Mostre na galeria título, `"#" & ThisItem.ID`, Department.Value, Priority.Value, Status.Value e `Coalesce(ThisItem.SourceCreated; ThisItem.Created)` como data de abertura. Preserve a navegação gerada para a tela de detalhes. Depois da importação histórica, a ordenação atual por Created ordena por inserção na lista, não por abertura histórica. Mantenha isso identificado até escolher a ordenação definitiva; a pesquisa e os filtros permanecem válidos.

Use cabeçalho `ColorValue("#1E3A5F")`, fundo `ColorValue("#F4F6F8")` e contraste legível. Resolvido: verde; Em andamento: laranja; Aberto: azul. Prioridade Crítica: vermelho com texto de identificação.

Salve o rascunho e teste no Studio. Exporte uma cópia se permitido, revisando dados de conexão antes de incluí-la no repositório. Não publique ou compartilhe sem autorização explícita do usuário.

## Confirmação de exclusão

Se o app já possui confirmação, preserve-a. Caso contrário, crie um contêiner de confirmação na tela de detalhes com Visible = `varConfirmDelete`, texto de confirmação e botões Cancelar/Excluir. Esta fórmula assume DetailForm1.Item como registro exibido; ajuste o nome ao formulário real.

Botão da lixeira, OnSelect: `UpdateContext({varConfirmDelete: true})`.

Cancelar, OnSelect: `UpdateContext({varConfirmDelete: false})`.

Confirmar, OnSelect:

```powerfx
IfError(
    Remove(Tickets; DetailForm1.Item);
    Notify("Não foi possível excluir o chamado."; NotificationType.Error);
    UpdateContext({varConfirmDelete: false});;
    Refresh(Tickets);;
    Notify("Chamado excluído."; NotificationType.Success);;
    Navigate(BrowseScreen1; ScreenTransition.None)
)
```

Na tela de detalhes, OnVisible: `UpdateContext({varConfirmDelete: false})`. Teste cancelar e confirmar apenas com registro fictício descartável; excluir não limpa o histórico importado de teste.

[Referência Microsoft](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/app-from-sharepoint).
