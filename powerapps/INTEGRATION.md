# Integração rápida com a lista Tickets

**Arquivo real recebido e inspecionado em 21/12/2026:** o app usa MainScreen1, RecordsGallery1 e Form1. A fonte já contém o esquema dos chamados, mas o formulário exportado possui apenas Título e Anexos. O [código de substituição do contêiner](generated/README.md) foi preparado com esses nomes e campos; use esse fluxo em vez de aplicar uma a uma as fórmulas genéricas. Aceitação e testes no Studio continuam pendentes.

## Estado confirmado

Em 21/12/2026, o usuário informou execução bem-sucedida da automação SharePoint, importação dos 150 chamados e conferência dos campos preenchidos. Cadastro inicial com persistência já havia sido confirmado. Personalização do app, CRUD completo e Power BI ainda não foram validados.

## Menor intervenção no Studio

1. Abra o Canvas App existente em Editar. Em **Dados → Tickets → … → Atualizar**, atualize o esquema e confira se os chamados aparecem na prévia.
2. Selecione o formulário → **Editar campos**. Confirme Title, Description, Requester, Department, Category, Priority, Status, AssignedTo e ResolvedAt. SourceID, SourceCreated, ID e Created não entram como campos editáveis.
3. Se o app antigo tiver apenas Título e a geração de todos os cartões for mais rápida, use a geração nativa **Lista Tickets → Integrar → Power Apps → Criar um aplicativo**, preservando o app anterior. Crie apenas uma nova versão para o mesmo projeto, conectada à lista já populada. Não há necessidade de recriar lista ou dados.
4. No Studio, **Salvar → seta/menu → Baixar uma cópia (Download a copy)**. O resultado é um `.msapp`. Salvar/download não são o comando Publicar. Não clique em Publicar ou Compartilhar.
5. Forneça esse arquivo ao agente ou salve em `.local/` e informe o caminho. A cópia permite identificar controles, versões e cartões reais antes de preparar as alterações. A pasta `.local/` está ignorada pelo Git; não envie o pacote bruto ao GitHub sem revisão.

## Arquivos já preparados

- [Fórmulas pt-BR](formulas.pt-BR.md).
- [Fórmulas en-US](formulas.en-US.md).
- [Manifesto por controle e propriedade](formulas.json).
- [Referência de configuração e exclusão](README.md).

Os pacotes de fórmulas pressupõem nomes comuns do gerador e controles clássicos. Não cole em massa sem conferir os nomes reais. Aplicação e aceitação no Studio são pendentes; gerar texto não valida Power Fx.

Para reconstruir os pacotes: `python scripts/build_powerapps_formulas.py`.

Para inspecionar o aplicativo real: `python scripts/inspect_msapp.py .local/InternalServiceDesk.msapp`. O script lê apenas as fontes `Src/*.pa.yaml` e grava em `.local/powerapps-inspection/`; não extrai conexões nem modifica o app. Pacotes antigos sem essas fontes exigem abrir, salvar e baixar novamente no Studio. O relatório pode não reconhecer todos os controles se o esquema mudar; as fontes ficam preservadas para inspeção.

## Aplicação e validação

Com os nomes reais identificados, aplicar primeiro regras dos cartões Status/ResolvedAt, SubmitForm e mensagens; em seguida filtros e aparência. Preservar cartões gerados para Choices e validação do esquema SharePoint.

Usar cabeçalho azul #1E3A5F, fundo #F4F6F8, cartões brancos, resolução em verde e prioridade crítica em vermelho com texto. Exibir ID, título, departamento, prioridade, status e abertura efetiva. O app usa ID real da lista; SourceID serve apenas para rastrear o CSV.

Para a galeria, a fórmula preparada ordena por Created (inserção), não pela abertura histórica. A data exibida usa `Coalesce(SourceCreated, Created)` no contexto do registro. A busca usa início do título e mantém consulta à fonte, sem carregar os chamados numa coleção local.

Teste um registro descartável: criar, bloquear obrigatórios vazios, editar, pesquisar/filtrar, resolver, preservar a data em edição posterior, reabrir/limpar data e excluir com confirmação. Confira diretamente no Lists. Não exclua os 150 registros da amostra. Registre cada resultado real antes de marcar concluído.

## Limite da automação atual

Não há sessão conectada do Studio nem pacote do aplicativo no repositório. Não é possível editar controles reais remotamente sem acesso ou artefato. Não se utilizam endpoints internos do editor. Os `.pa.yaml` extraídos são fontes de leitura; modificá-los sozinhos não atualiza o app. Os comandos legados pack/unpack são depreciados e não constituem o fluxo padrão deste projeto.

O recurso oficial Code View permite copiar/colar controles no formato gerado pelo Studio. Uma alteração por esse caminho deve partir do código do controle real e ser validada pelo Studio. Não serão apresentados arquivos inventados como aplicativo exportável ou tela testada.

## Referências Microsoft

- [Gerar Canvas App a partir da lista](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/app-from-sharepoint).
- [Baixar uma cópia .msapp](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/export-import-single-app).
- [Code View e colagem de controles](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/code-view).
- [Limites dos arquivos pa.yaml](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/power-apps-yaml).
