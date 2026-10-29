# Relatório — Visão Operacional

Situação: consulta e medidas preparadas; sem arquivo PBIX e sem execução no Power BI.

A origem SharePoint já foi conectada ao Power Apps pelo usuário. Para levar essa mesma lista ao BI após a importação, siga a [normalização de SourceCreated e conferência da amostra](../docs/continuation.md). O CSV e as medidas existentes continuam sendo a referência. Use o Desktop local e não publique nesta etapa.

## Importar o CSV

1. Abra Power BI Desktop → **Obter dados → Texto/CSV** → `data/tickets.csv`.
2. Confira UTF-8 e delimitador vírgula; clique em **Transformar dados**.
3. No Power Query, renomeie a consulta para `Tickets`. Em **Página Inicial → Editor Avançado**, substitua a consulta pelo conteúdo de `tickets-csv.pq` e ajuste o caminho absoluto do CSV.
4. Confira os tipos: ID inteiro, Created e ResolvedAt data/hora, demais campos texto. `RegistroValido` deve ser verdadeiro para todas as linhas. Erros de conversão exigem correção da origem, sem excluir registros silenciosamente.
5. Use **Fechar e aplicar**.
6. Em **Modelagem → Nova medida**, adicione cada medida de `measures.dax` separadamente. Formate taxa como percentual e duração como decimal com duas casas. As fórmulas usam vírgulas; se o editor estiver configurado para separadores DAX localizados, adapte os separadores.

## Montar a página

Nome: **Visão Operacional**. Fundo `#F4F6F8`, título `#1E3A5F`, cartões brancos. Priorize legibilidade em uma página 16:9.

- Cartões superiores: Total de chamados, Chamados pendentes, Chamados resolvidos, Taxa de resolução, Tempo médio de resolução (h).
- Barras horizontais: Department / Total de chamados; Category / Total de chamados.
- Colunas: Priority / Total de chamados; Status / Total de chamados.
- Linha: Created por ano e mês / Total de chamados. Ordene cronologicamente; use a hierarquia de data até mês, incluindo ano.
- Segmentações: Created (intervalo), Department, Category, Priority e Status.

As medidas de status usam `KEEPFILTERS`: respeitam o filtro escolhido. Ao selecionar somente Aberto, resolvidos fica zero. Duração fica em branco quando não há resolução elegível.

Sem filtros, compare os cartões com `data/expected_metrics.json`. Verifique também os totais por departamento e mês. Só depois salve como `powerbi/dashboard.pbix`.

## Trocar para SharePoint

Use **Obter dados → Mais → Lista do SharePoint Online**, informe a URL do site (não a URL da lista), autentique com a conta organizacional e selecione `Tickets`. Confira a expansão dos campos de escolha quando necessário, nomes e tipos antes de reutilizar as medidas. Não una as duas bases sem uma regra explícita de identificação.

Compare os horários retornados pelo conector com a lista: a apresentação de fuso pode variar. Normalize Created e ResolvedAt para o mesmo referencial antes de calcular durações.

[Referência Microsoft: conexão com SharePoint](https://learn.microsoft.com/en-us/power-bi/connect-data/desktop-sharepoint-online-list).
