# Relatório — Visão Operacional

Dashboard operacional conectado à lista Tickets do SharePoint. O autor confirmou atualização, renderização, indicadores e filtros no Power BI Desktop.

![Dashboard com cinco indicadores e cinco gráficos](../assets/screenshots/dashboard.png)

## Abrir o projeto

Abra [dashboard/InternalServiceDesk.pbip](dashboard/InternalServiceDesk.pbip) no Power BI Desktop e configure os parâmetros pSiteUrl e pListId para a sua lista. Autentique a origem Web com **Conta organizacional** e atualize. O [guia do dashboard](dashboard/README.md) descreve o projeto PBIP/PBIR, a validação e sua reprodução.

O projeto público contém definições do relatório e do modelo, sem credenciais, URL pessoal do autor ou dados em cache. A exportação final `.pbix` ainda não está incluída.

## Tratamento dos dados

[tickets-sharepoint.pq](tickets-sharepoint.pq) utiliza uma única origem Web na API REST oficial do SharePoint, com paginação e seleção das colunas necessárias. Para utilizá-la separadamente, crie a consulta **Tickets** e configure SiteUrl e ListId no Editor Avançado.

- Limpa textos e padroniza escolhas conhecidas.
- Aplica tipos e verifica campos obrigatórios, opções, duplicidades e datas.
- Preserva a inserção da lista em SystemCreated e utiliza SourceCreated como abertura histórica quando disponível.
- Lê os instantes em UTC e converte todas as datas para UTC-3, evitando distorções de duração pelo fuso regional.
- Mantém erros de integridade visíveis, sem descartar registros silenciosamente.

Use privacidade **Organizacional** para a origem da conta. Não é necessário combinar conectores ou desativar a verificação de privacidade.

![Colunas selecionadas e tipadas no Power Query](../assets/screenshots/power-query.png)

## Indicadores e filtros

As cinco medidas usadas no dashboard estão em [measures.dax](measures.dax): total, pendentes, resolvidos, taxa de resolução e tempo médio de resolução em horas. Taxas usam percentual e durações usam duas casas decimais. As medidas respeitam as segmentações; a duração fica em branco quando não existem resoluções elegíveis.

O relatório possui gráficos por departamento, categoria, prioridade e status, além da evolução mensal. Os filtros são período, departamento, categoria, prioridade e status.

Com os 150 registros importados e um chamado de teste em andamento, foram conferidos **151 chamados, 79 pendentes, 72 resolvidos, 47,68% e 83,02 h**. Para comparar apenas a amostra original com [expected_metrics.json](../data/expected_metrics.json), filtre SourceID preenchido e confirme 150 registros.

## Fonte alternativa — CSV

Para explorar a amostra sem acesso à lista, utilize [tickets-csv.pq](tickets-csv.pq), ajustando o caminho de [tickets.csv](../data/tickets.csv). Essa consulta é uma alternativa de origem, não deve ser somada aos registros da lista. Mantenha o nome Tickets para reutilizar as medidas.
