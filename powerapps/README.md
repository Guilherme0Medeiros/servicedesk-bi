# Aplicativo — Internal Service Desk

Canvas App conectado à lista **Tickets** do SharePoint para gerenciar chamados internos. A interface foi personalizada a partir do aplicativo gerado pela Microsoft, preservando a conexão e os controles do projeto existente.

![Lista e detalhes dos chamados no Power Apps](../assets/screenshots/powerapps-overview.png)

## Funcionalidades

- Cadastro, consulta e edição de chamados.
- Pesquisa pelo início do título e filtros combinados de status e prioridade.
- Classificação por departamento, categoria e prioridade.
- Campos obrigatórios e mensagens de sucesso ou falha.
- Registro automático da data ao resolver, preservação em edições e limpeza ao reabrir.
- Exclusão com confirmação.

O formulário contém título, descrição, solicitante, departamento, categoria, prioridade, status, responsável e resolução. ID e data de criação são gerados pelo SharePoint. SourceID e SourceCreated preservam a origem dos dados importados e não são editáveis no formulário.

## Código e integração

O [código da interface](generated/ServiceDesk.paste.yaml) contém os controles e suas expressões Power Fx. Ele utiliza MainScreen1, RecordsGallery1 e Form1, com os campos de exibição em português da conexão utilizada no projeto. Consulte as [instruções de aplicação e reprodução](generated/README.md) e o [contrato da lista](INTEGRATION.md).

A interface usa cabeçalho `#1E3A5F`, fundo `#F4F6F8` e painéis brancos. A galeria mostra ID, departamento, status, prioridade e abertura efetiva. A ordenação usa a data de inserção no SharePoint; a data exibida usa SourceCreated quando disponível.

## Validação

O autor confirmou cadastro e persistência no Microsoft Lists, leitura, edição, pesquisa, filtros, obrigatórios, resolução, preservação da data, reabertura e cancelamento/confirmação de exclusão. As verificações estruturais locais complementam os testes no Studio; a amostra não comprova desempenho ou delegação em listas grandes.

![Filtros de status Aberto e prioridade Alta](../assets/screenshots/powerapps-filters.png)

O repositório contém o código da interface e capturas reais. A exportação final `.msapp` ainda não está incluída.
