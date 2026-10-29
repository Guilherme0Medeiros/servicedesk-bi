# Integração Power Apps — SharePoint

O aplicativo utiliza a fonte **Tickets** e operações nativas de formulário para gravar na lista existente. O [código versionado](generated/ServiceDesk.paste.yaml) foi aplicado no Studio e testado pelo autor.

## Contrato de dados

| Campo | Tipo na lista | Uso |
|---|---|---|
| Title | Texto, obrigatório | Título do chamado; exibido como Título na conexão |
| Description | Texto multilinha, obrigatório | Descrição da solicitação |
| Requester | Texto, obrigatório | Solicitante fictício |
| Department | Escolha, obrigatório | Departamento |
| Category | Escolha, obrigatório | Categoria |
| Priority | Escolha, obrigatório | Baixa, Média, Alta ou Crítica |
| Status | Escolha, obrigatório | Aberto, Em andamento ou Resolvido |
| AssignedTo | Texto, opcional | Responsável |
| ResolvedAt | Data e hora, opcional | Instante de resolução |
| SourceID | Número, auxiliar | Identificador do CSV importado |
| SourceCreated | Data e hora, auxiliar | Abertura histórica do CSV |
| ID / Created | Campos de sistema | Identificador e inserção na lista |

As opções de departamento e categoria são obtidas com `Choices`, diretamente do esquema SharePoint. O [script de configuração](../data/setup-tickets-sharepoint.js) mantém as opções e a importação compatíveis com [tickets.csv](../data/tickets.csv).

## Regras do chamado

Um novo chamado inicia como **Aberto**, sem data de resolução. Ao passar para **Resolvido**, o aplicativo registra a data atual. Editar um chamado já resolvido preserva essa data; reabrir limpa o campo. Uma nova resolução registra um novo instante.

O formulário valida os obrigatórios antes de enviar. A exclusão exige confirmação. SourceID e SourceCreated não são preenchidos em novos registros criados pelo aplicativo.

## Reutilização

Atualize a fonte Tickets no Studio e confira o esquema antes de aplicar a interface. Os nomes de controles e de exibição devem corresponder à conexão de destino. O [guia da interface](generated/README.md) explica a aplicação em um aplicativo compatível.

Para inspecionar as fontes de um pacote exportado sem modificá-lo:

```powershell
python scripts/inspect_msapp.py "CAMINHO\Internal Service Desk.msapp"
```

O resultado é gravado em `.local/powerapps-inspection/`, fora do Git. O script extrai apenas fontes `Src/*.pa.yaml`, sem copiar conexões. Exportações devem ser revisadas antes de entrar no repositório.
