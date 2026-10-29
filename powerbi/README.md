# Relatório — Visão Operacional

Situação: conexão Power BI/SharePoint confirmada pelo usuário. Consulta de limpeza adaptada; sua execução e as medidas ainda precisam ser validadas no Power BI. Nenhum PBIX final foi fornecido.

A origem SharePoint já foi conectada ao Power Apps pelo usuário. Para levar essa mesma lista ao BI após a importação, siga a [normalização de SourceCreated e conferência da amostra](../docs/continuation.md). O CSV e as medidas existentes continuam sendo a referência. Use o Desktop local e não publique nesta etapa.

## Origem principal — SharePoint

Use `tickets-sharepoint.pq` na consulta chamada **Tickets**. O modelo mantém Implementation 2.0, ViewMode All e navegação pelo Id da lista. Preencha SiteUrl e ListId com os valores da conexão que já funcionou. A cópia local `.local/powerbi/Tickets.pq` já foi preenchida para o autor; a URL pessoal permanece fora do GitHub.

A consulta seleciona somente as colunas do projeto, converte Título/Criado para Title/Created, trata escolhas simples sem expandir registros em novas linhas, limpa textos, padroniza maiúsculas/minúsculas de opções e aplica os tipos. Valores de escolha desconhecidos não são substituídos silenciosamente.

`SystemCreated` preserva a inserção real no SharePoint. `Created` usa SourceCreated nos chamados importados e a data de sistema nos demais; as medidas DAX existentes continuam compatíveis. ID é o ID real da lista e SourceID identifica a amostra original.

Datas com zona explícita são normalizadas para UTC-3. Datas sem zona são preservadas por padrão, para evitar aplicar deslocamento duas vezes. Se o conector retornar datas UTC sem zona, ative DatasSemFusoSaoUTC. Confira SourceID 1 (11/07/2026 20:49 no horário fictício da amostra) e SourceID 2 (23 horas entre abertura e resolução) antes de montar os visuais.

No Editor Avançado, substitua a consulta inteira; clique em Concluído e confira o resultado antes de Fechar e aplicar. Se surgir erro de integridade, selecione a etapa **Validacao** e filtre RegistroValido = false para localizar os itens. Não remova registros para esconder inconsistências. Erros de conversão permanecem visíveis na etapa Tipadas. Falta de colunas gera mensagem com os nomes ausentes.

Para conferir os indicadores históricos contra o JSON, filtre SourceID não vazio e confirme exatamente 150 registros antes de comparar. Sem esse filtro, o chamado de teste do aplicativo deve entrar na contagem. Sua situação atual também afeta os totais.

A consulta foi revisada localmente, mas não executada no motor M nem no tenant pelo agente. A confirmação de carregamento será registrada após o teste no Power BI do autor.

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
