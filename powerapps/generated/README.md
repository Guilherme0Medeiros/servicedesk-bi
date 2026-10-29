# Interface personalizada — Power Apps

[ServiceDesk.paste.yaml](ServiceDesk.paste.yaml) contém o contêiner **ScreenContainer1**, com controles e fórmulas Power Fx da interface. O código foi gerado a partir da tela real exportada, mantendo MainScreen1, Form1 e RecordsGallery1. É código para **Colar código** no Studio; não é um pacote `.msapp` importável.

## Estado validado

O autor aplicou o código no Studio e confirmou cadastro, leitura, edição, pesquisa, filtros, campos obrigatórios, resolução, preservação da data, reabertura e exclusão com confirmação. As [capturas reais](../../assets/screenshots/powerapps-overview.png) mostram a interface em execução. A exportação final `.msapp` ainda não está incluída.

## Aplicar em um aplicativo compatível

1. Preserve uma cópia de segurança do aplicativo existente e confirme a tela MainScreen1.
2. Atualize a conexão Tickets e confira os campos do [contrato da lista](../INTEGRATION.md).
3. Copie o conteúdo completo de ServiceDesk.paste.yaml, sem cercas Markdown.
4. Substitua apenas o contêiner ScreenContainer1 pelo código, usando **Colar código / Paste code** na tela MainScreen1. Preserve a tela e a fonte de dados.
5. Aguarde a validação do Studio e consulte o Verificador de aplicativo. Se o esquema de controles ou nomes diferir, ajuste antes de salvar.
6. Teste em prévia o cadastro, os obrigatórios, a edição, a resolução, a reabertura e a exclusão usando registros descartáveis.

A fonte usa nomes de exibição em português, incluindo Título e Criado. As escolhas são carregadas por `Choices([@Tickets].Campo)`. Os campos de sistema e os auxiliares de importação ficam fora do formulário editável. Anexos estão fora do escopo do MVP.

## Reprodução

```powershell
python scripts/customize_exported_powerapp.py "CAMINHO\Internal Service Desk.msapp"
python scripts/test_customized_powerapp.py
```

O gerador lê o pacote sem modificá-lo e não copia arquivos de conexão. O relatório JSON gerado descreve campos e controles. Os testes verificam estrutura, referências e regras esperadas; não substituem a compilação e os testes funcionais no Studio.

[Referência Microsoft: Code View](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/code-view).
