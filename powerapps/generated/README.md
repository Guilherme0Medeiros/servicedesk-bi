# Tela personalizada do aplicativo real

**Validação funcional confirmada pelo autor:** código aplicado no Studio após as correções documentadas; cadastro, leitura, edição, pesquisa, filtros, campos obrigatórios, resolução, preservação da data, reabertura e exclusão com confirmação testados. Os trechos históricos de pendência abaixo registram a sequência de desenvolvimento. A exportação final `.msapp` e os arquivos de capturas ainda precisam ser adicionados após revisão.

`ServiceDesk.paste.yaml` contém o contêiner ScreenContainer1 para **Colar código** no Power Apps Studio. Foi gerado a partir do arquivo real fornecido pelo autor, preservando a tela MainScreen1 e os nomes Form1/RecordsGallery1. Não é um `.msapp` nem um aplicativo importável por Arquivo → Abrir.

## Aplicar em uma única substituição

1. Mantenha a cópia original `.msapp` como backup. Abra o aplicativo existente em **Editar** e confirme a tela **MainScreen1**.
2. Atualize **Dados → Tickets → … → Atualizar**.
3. Copie o conteúdo completo de `ServiceDesk.paste.yaml` (sem cercas Markdown).
4. Na árvore, selecione **ScreenContainer1** e exclua apenas esse contêiner. Isso remove os controles de interface, não os registros do SharePoint. Não exclua MainScreen1 nem a fonte Tickets.
5. Selecione **MainScreen1**, abra o menu de contexto e use **Colar código / Paste code**. Cole o conteúdo se houver uma caixa de edição; em versões que usam a área de transferência, use a ação de colar com o código já copiado. Permita o acesso à área de transferência quando o navegador solicitar.
6. Aguarde a validação do Studio. Se houver erro, preserve a mensagem e use **Ctrl+Z** para restaurar o contêiner original. Não salve uma tela vazia ou substitua o arquivo de backup. A forma e a versão dos controles adicionados ainda precisam ser aceitas pelo seu Studio.
7. Confira o **Verificador de aplicativo** antes de salvar o rascunho. Não publique. Execute os testes abaixo em prévia (F5).

## O que o código prepara

- Título, descrição, solicitante, departamento, categoria, prioridade, status, responsável e resolução.
- Escolhas obtidas de `Choices([@Tickets].Campo)`; os dois filtros são controles adicionais locais.
- Validação de campos obrigatórios e textos vazios/apenas espaços; status Aberto e data vazia no cadastro.
- Preservação de ResolvedAt em edições de resolvidos; limpeza ao reabrir; nova data ao resolver novamente.
- Pesquisa por início do título, filtros de status/prioridade e ordenação por inserção (Created).
- ID real, departamento, status, prioridade e data de abertura efetiva na galeria. SourceCreated é usado quando existe.
- Cabeçalho azul, fundo cinza claro, campos brancos e prioridade crítica destacada.
- Confirmação de exclusão preservada, com tratamento de falha.

O campo de anexos foi retirado da interface por estar fora do MVP; anexos existentes e a configuração da lista não são alterados. SourceID/SourceCreated continuam fora do formulário editável.

## Testes obrigatórios no Studio e Lists

1. Conferir os chamados importados e combinar pesquisa com os filtros.
2. Criar um chamado descartável, verificando status Aberto, ID/Created automáticos e persistência no Lists.
3. Tentar salvar sem título, descrição, solicitante ou escolhas obrigatórias.
4. Alterar prioridade e responsável; resolver; editar já resolvido sem mudar a data; reabrir; resolver outra vez.
5. Cancelar novo/edição e cancelar uma exclusão. Depois excluir somente o registro descartável e conferir na lista.
6. Testar a largura da tela e verificar se todos os campos do formulário ficam acessíveis por rolagem.

**Situação:** código gerado e checado estruturalmente. Compilação, aparência, delegação, cadastro e demais operações dessa personalização ainda não foram testados no Studio. Não há screenshot real nem exportação final do aplicativo personalizado.

Na primeira tentativa, o Studio reportou PA2108 para DisplayMode no contêiner AutoLayout e Value como propriedade dos seis dropdowns. Essas entradas foram removidas do gerador e do arquivo de colagem; referências Power Fx a Selected.Value foram preservadas. Oito verificações estruturais locais passaram após a correção. Uma nova validação no Studio ainda é necessária.

Após a colagem, o autor mostrou a interface real e erros de fórmula: leitura não reconhecida de Form1.Item, incompatibilidade de selectedRecord em edição/exclusão e Coalesce no padrão de prioridade. A nova versão usa RecordsGallery1.Selected no cabeçalho, formulário, edição/exclusão e preservação da resolução. Os padrões das escolhas leem o Value do campo no registro selecionado, sem Coalesce de Parent.Default.Value. Nove checagens estruturais locais passaram; nova validação das fórmulas no Studio e testes funcionais permanecem pendentes.

## Reprodução

```powershell
python scripts/customize_exported_powerapp.py "CAMINHO\Internal Service Desk.msapp"
python scripts/test_customized_powerapp.py
```

O pacote de entrada é lido, não modificado. Nenhum arquivo de conexão é copiado para o código gerado; o relatório contém apenas nomes de campos e controles.

[Referência Microsoft: Code View e colagem de controles](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/code-view).
