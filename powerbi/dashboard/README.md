# Dashboard — Visão Operacional

Projeto nativo Power BI em PBIP/PBIR, gerado a partir das medidas e do esquema do relatório real. O PBIX original não foi modificado.

## Conteúdo

- Cinco indicadores: total, pendentes, resolvidos, taxa de resolução e tempo médio de resolução.
- Cinco segmentações: período, departamento, categoria, prioridade e status.
- Cinco gráficos: departamento, categoria, prioridade, status e evolução mensal.
- Layout de uma página, 1600 × 1000, com cabeçalho azul, fundo cinza claro e painéis brancos.
- Modelo de importação com a consulta REST SharePoint já validada pelo autor e cinco medidas existentes.
- DataCriacao para a segmentação de período e MesCriacao para agrupar e ordenar a evolução mensal.

## Abrir e atualizar

1. Abra `InternalServiceDesk.pbip` no Power BI Desktop. Também é possível abrir `InternalServiceDesk.Report/definition.pbir`.
2. Nesta versão pública, configure **Transformar dados → Gerenciar parâmetros**: pSiteUrl é a URL do seu site SharePoint e pListId é o ID da lista Tickets. A lista deve ter o esquema documentado no projeto e os dados fictícios.
3. Use **Atualizar**. Se solicitado, entre com Conta organizacional na origem Web do SharePoint. O projeto contém definições, sem dados em cache nem credenciais.
4. Confira a página Visão Operacional, os números e as segmentações. Ao limpar todos os filtros, os cartões devem voltar aos valores globais.
5. Após validar, salve uma cópia `.pbix`. Não publique no serviço nesta etapa.

A cópia privada do autor, em `.local/dashboard`, já tem os dois parâmetros preenchidos e permanece fora do GitHub. O relatório original continua independente dessa cópia.

## Situação da validação

Concluído localmente:

- 23 arquivos estruturais validados contra schemas oficiais Microsoft.
- 17 visuais dentro dos limites da página e sem sobreposições.
- Referências de campos e medidas conferidas com o modelo.
- Modelo com uma tabela, 17 colunas e cinco medidas desserializado com sucesso pela biblioteca Microsoft TOM.
- Expressões M dos parâmetros e da consulta aceitas pelo parser Microsoft Power Query.
- Versão pública verificada sem a URL pessoal, ID da lista do autor ou credenciais de sessão.

Confirmado pelo autor após essas verificações: abertura e atualização no Desktop, renderização dos visuais, valores dos cinco indicadores e testes das segmentações. Uma captura real da página foi apresentada na conversa. O arquivo de imagem ainda precisa ser incorporado ao repositório; nenhuma captura fictícia foi gerada.

## Valores de referência

Com os 150 chamados da amostra e o chamado #151 em andamento: 151 total, 79 pendentes, 72 resolvidos, 47,68% de resolução e 83,02 horas de resolução média. Alterações feitas posteriormente na lista afetam os resultados.

## Reprodução da geração

O gerador lê o PBIX somente para obter o tema base e recebe um export TOM do modelo. Não modifica o pacote original. A conexão do autor deve existir em `.local/powerbi/Tickets.pq` para gerar a cópia privada.

```powershell
python scripts/build_powerbi_dashboard.py --pbix "CAMINHO\Internal-Service-Desk.pbix" --model .local/powerbi/source-model.bim
```

Para repetir a validação estrutural:

```powershell
npm.cmd --prefix .local/m-parser install --no-audit --no-fund ajv ajv-formats
node scripts/validate_powerbi_dashboard.cjs
```

O projeto já gerado pode ser aberto sem Node.js ou Python. Os scripts são ferramentas de desenvolvimento.

## Referências Microsoft

- [Projetos Power BI Desktop](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview).
- [Formato de relatório PBIR](https://learn.microsoft.com/en-us/power-bi/developer/embedded/projects-enhanced-report-format).
- [Modelo semântico e model.bim](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset).
