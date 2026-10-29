# Internal Service Desk

Sistema de gestão de chamados internos e análise de indicadores operacionais utilizando Microsoft Power Platform.

![Status](https://img.shields.io/badge/Status-Em%20desenvolvimento-yellow)
![Power Apps](https://img.shields.io/badge/Power%20Apps-742774)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811)
![SharePoint](https://img.shields.io/badge/SharePoint-0078D4)
![Python](https://img.shields.io/badge/Python-3776AB)

## Visão geral

O Internal Service Desk é um projeto independente de portfólio voltado à digitalização de processos internos em um ambiente industrial simulado.

A solução propõe centralizar solicitações de diferentes departamentos, facilitar o acompanhamento de chamados e disponibilizar indicadores gerenciais para apoiar a tomada de decisão e a melhoria contínua dos processos operacionais.

## Objetivos

- Digitalizar e centralizar solicitações internas.
- Facilitar o acompanhamento de prioridades e responsáveis.
- Reduzir a dependência de controles manuais.
- Identificar gargalos operacionais por meio de indicadores.
- Apoiar a tomada de decisão baseada em dados.
- Explorar a integração entre ferramentas Microsoft Power Platform.

## Funcionalidades previstas

### Gestão de chamados — Power Apps

- Cadastro e edição de chamados.
- Classificação por departamento, categoria e prioridade.
- Atualização do status de atendimento.
- Pesquisa e filtragem de solicitações.
- Validação de campos e informações.
- Registro da data de resolução e tratamento de reaberturas.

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

## Arquitetura proposta

```mermaid
flowchart LR
    A[Power Apps] --> B[SharePoint Lists]
    B --> C[Power Query]
    C --> D[Power BI]
    E[Python] --> F[Dados sintéticos em CSV]
    F -->|Carga automatizada| B
    F -->|Fonte alternativa| C
```

O cadastro de um chamado pelo Power Apps e sua persistência na lista SharePoint já foram testados. A configuração automatizada da lista e a importação dos 150 chamados sintéticos foram executadas e conferidas pelo autor. A personalização completa do aplicativo e o dashboard permanecem em desenvolvimento.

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
├── data/                  # Dados sintéticos e indicadores de referência
├── scripts/               # Geração, validação e preparação para importação
├── powerapps/             # Documentação e fórmulas Power Fx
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

O arquivo gerado `data/setup-tickets-sharepoint.js` oferece prévia sem gravação e execução com retomada por SourceID. Ele não publica aplicativos. A preparação das regras do Power Apps é reproduzida com `python scripts/build_powerapps_formulas.py`; essas fórmulas ainda exigem aplicação e validação no Studio.

## Roadmap

- [x] Definição da arquitetura e do modelo de dados.
- [x] Geração e validação local dos dados sintéticos.
- [x] Preparação dos arquivos para importação manual.
- [x] Conexão inicial entre Power Apps e SharePoint.
- [x] Geração do Canvas App e teste de cadastro com persistência.
- [x] Criação automatizada das colunas e importação dos 150 chamados.
- [x] Interface Power Apps personalizada; cadastro, edição, resolução e reabertura validados.
- [ ] Conclusão dos testes de pesquisa, filtros, obrigatórios e exclusão.
- [x] Conexão Power BI, tratamento de datas UTC e conferência dos cinco indicadores.
- [x] Geração do projeto PBIP/PBIR com gráficos e segmentações.
- [ ] Validação visual e interativa do dashboard no Power BI Desktop.
- [ ] Testes integrados e registro de evidências.
- [ ] Automação com Power Automate, opcional após o MVP.

## Contexto do projeto

Projeto desenvolvido para demonstrar competências em digitalização de processos, desenvolvimento low-code, Business Intelligence, integração de sistemas e análise de dados operacionais.

Todos os dados de chamados utilizados são sintéticos. O projeto não possui vínculo com nenhuma empresa e encontra-se em desenvolvimento. As fórmulas Power Fx, a consulta Power Query e as medidas DAX disponíveis ainda precisam ser validadas nas respectivas plataformas.

## Autor

**Guilherme Medeiros da Silva**

- [LinkedIn](https://www.linkedin.com/in/guilherme-medeiros-da-silva10/)
- [GitHub](https://github.com/Guilherme0Medeiros)
