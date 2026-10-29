# Internal Service Desk

Sistema de gestão de chamados internos e análise de indicadores operacionais utilizando Microsoft Power Platform.

![Status](https://img.shields.io/badge/Status-MVP%20funcional-16A34A)
![Power Apps](https://img.shields.io/badge/Power%20Apps-742774)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811)
![SharePoint](https://img.shields.io/badge/SharePoint-0078D4)
![Python](https://img.shields.io/badge/Python-3776AB)

## Visão geral

O Internal Service Desk é um projeto independente de portfólio voltado à digitalização de processos internos em um ambiente industrial simulado.

A solução propõe centralizar solicitações de diferentes departamentos, facilitar o acompanhamento de chamados e disponibilizar indicadores gerenciais para apoiar a tomada de decisão e a melhoria contínua dos processos operacionais.

## Demonstração

### Dashboard operacional — Power BI

Indicadores, evolução mensal e distribuição dos chamados, com filtros por período, departamento, categoria, prioridade e status.

![Dashboard operacional com indicadores e gráficos dos chamados](assets/screenshots/dashboard.png)

### Gestão de chamados — Power Apps

Pesquisa, listagem e consulta dos detalhes dos chamados integrados ao SharePoint.

![Aplicativo Power Apps com a lista e os detalhes de um chamado](assets/screenshots/powerapps-overview.png)

<details>
<summary>Ver filtragem do aplicativo e tratamento no Power Query</summary>

Chamados filtrados por status **Aberto** e prioridade **Alta**:

![Aplicativo com filtros de status e prioridade aplicados](assets/screenshots/powerapps-filters.png)

Seleção, limpeza e tipagem das colunas no Power Query:

![Prévia dos dados fictícios tratados no Power Query](assets/screenshots/power-query.png)

</details>

As capturas mostram a execução real do projeto com dados fictícios.

## Objetivos

- Digitalizar e centralizar solicitações internas.
- Facilitar o acompanhamento de prioridades e responsáveis.
- Reduzir a dependência de controles manuais.
- Identificar gargalos operacionais por meio de indicadores.
- Apoiar a tomada de decisão baseada em dados.
- Explorar a integração entre ferramentas Microsoft Power Platform.

## Funcionalidades

### Gestão de chamados — Power Apps

- Cadastro e edição de chamados.
- Classificação por departamento, categoria e prioridade.
- Atualização do status de atendimento.
- Pesquisa e filtragem de solicitações.
- Validação de campos e informações.
- Registro da data de resolução e tratamento de reaberturas.
- Exclusão com confirmação.

### Gestão de dados — SharePoint

- Armazenamento centralizado dos registros.
- Estruturação de listas e campos.
- Organização dos dados operacionais.
- Integração com Power Apps e Power BI.

### Business Intelligence — Power BI

- Dashboard de acompanhamento operacional.
- Total de chamados por período.
- Taxa de resolução.
- Tempo médio de resolução em horas.
- Distribuição por departamento, categoria, prioridade e status.
- Evolução mensal das solicitações.
- Apoio à identificação de gargalos operacionais.

## Arquitetura

```mermaid
flowchart LR
    A[Power Apps] --> B[SharePoint Lists]
    B --> C[Power Query]
    C --> D[Power BI]
    E[Python] --> F[Dados sintéticos em CSV]
    F -->|Carga automatizada| B
    F -->|Fonte alternativa| C
```

A lista foi configurada e carregada por automação. O aplicativo registra e atualiza chamados no SharePoint; o relatório importa esses registros e apresenta os indicadores operacionais. Cadastro, edição, resolução, reabertura, pesquisa, filtros e exclusão foram testados pelo autor, assim como os filtros e a atualização do dashboard.

## Tecnologias

| Tecnologia | Aplicação |
|---|---|
| Power Apps | Desenvolvimento da interface |
| Power Fx | Regras de negócio e validações |
| SharePoint Lists | Armazenamento de dados |
| Power BI | Visualização e análise de indicadores |
| Power Query | Transformação e tratamento de dados |
| DAX | Construção de medidas e indicadores |
| Python | Geração e validação de dados sintéticos |
| Git e GitHub | Versionamento e documentação |

## Estrutura do projeto

```text
servicedesk-bi/
├── assets/screenshots/     # Capturas reais do aplicativo e do dashboard
├── data/                  # Dados sintéticos e indicadores de referência
├── scripts/               # Geração, validação e preparação para importação
├── powerapps/             # Código da interface e documentação do aplicativo
├── powerbi/               # Consulta Power Query e medidas DAX
└── README.md
```

## Documentação

- [Aplicativo Power Apps](powerapps/README.md)
- [Integração e fórmulas do aplicativo](powerapps/INTEGRATION.md)
- [Relatório Power BI](powerbi/README.md)
- [Projeto nativo do dashboard](powerbi/dashboard/README.md)
- [Indicadores de referência da amostra](data/expected_metrics.json)

## Reprodução dos dados

A base contém 150 chamados fictícios distribuídos entre junho e novembro de 2026. Os scripts utilizam apenas a biblioteca padrão do Python e uma semente fixa para permitir a reprodução dos dados.

Na raiz do projeto, execute:

```bash
python scripts/generate_data.py
python scripts/validate_data.py
```

Para preparar cópias destinadas à importação manual na lista existente:

```bash
python scripts/prepare_sharepoint_import.py
```

A preparação preserva os identificadores e as datas históricas em `SourceID` e `SourceCreated`, sem tentar sobrescrever os campos automáticos do SharePoint. O CSV original também pode ser utilizado diretamente no Power BI.

Para gerar a automação de configuração e carga da lista na sessão SharePoint do usuário:

```bash
python scripts/build_sharepoint_setup.py
```

O arquivo gerado `data/setup-tickets-sharepoint.js` oferece prévia sem gravação e execução com retomada por SourceID. Ele não publica aplicativos. O [código da interface personalizada](powerapps/generated/README.md) contém os controles e as fórmulas Power Fx aplicados e testados no Studio.

## Dashboard

O [projeto Power BI](powerbi/dashboard/README.md) inclui uma página com cinco indicadores, cinco gráficos e filtros de período, departamento, categoria, prioridade e status. Abra o arquivo PBIP no Power BI Desktop e configure os parâmetros do seu SharePoint antes de atualizar os dados.

As datas são obtidas em UTC pela API REST do SharePoint e normalizadas para UTC-3. A abertura histórica dos dados importados é preservada, evitando distorções de duração causadas pelo fuso regional da lista.

Valores conferidos no cenário com a amostra de 150 registros e um chamado de teste em andamento:

| Indicador | Valor |
|---|---:|
| Total de chamados | 151 |
| Pendentes | 79 |
| Resolvidos | 72 |
| Taxa de resolução | 47,68% |
| Tempo médio de resolução | 83,02 h |

Os valores mudam conforme novos registros, alterações e filtros. A referência reproduzível dos 150 registros originais está em [expected_metrics.json](data/expected_metrics.json).

## Validação

| Área | Verificações realizadas |
|---|---|
| Power Apps / SharePoint | Cadastro, leitura, edição, obrigatórios, pesquisa, filtros e exclusão com confirmação |
| Ciclo do chamado | Registro da resolução, preservação da data em edição e limpeza ao reabrir |
| Power BI | Indicadores confrontados com a origem, segmentações, renderização e atualização |
| Automação | Validação dos dados, retomada da importação e checagens de estrutura e referências |

Os testes nas plataformas foram executados e confirmados pelo autor. As verificações locais automatizadas complementam esses testes. O projeto não inclui validação de carga ou homologação para uso em produção.

## Contexto do projeto

Projeto desenvolvido para demonstrar competências em digitalização de processos, desenvolvimento low-code, Business Intelligence, integração de sistemas e análise de dados operacionais.

Todos os dados de chamados utilizados são sintéticos. O projeto não possui vínculo com nenhuma empresa. O MVP utiliza a conta educacional disponível e recursos nativos Microsoft; o acesso às plataformas depende das permissões e licenças de cada conta. Notificações com Power Automate ficam como evolução opcional.

## Autor

**Guilherme Medeiros da Silva**

- [LinkedIn](https://www.linkedin.com/in/guilherme-medeiros-da-silva10/)
- [GitHub](https://github.com/Guilherme0Medeiros)
