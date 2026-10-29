// Nome da consulta no modelo: Tickets.
// Preencha os dois parâmetros abaixo. Não publique a URL pessoal no GitHub.
let
    SiteUrl = "https://SEU_TENANT.sharepoint.com/SEU_SITE",
    ListId = "ID_DA_LISTA_TICKETS",
    Fonte = SharePoint.Tables(SiteUrl, [Implementation="2.0", ViewMode="All"]),
    Lista = Fonte{[Id=ListId]}[Items],

    // O conector 2.0 pode aplicar o fuso regional e perder a informação de zona.
    // Lê apenas as datas pela API REST oficial, que fornece os instantes UTC.
    // Mantém os demais campos e a navegação da conexão SharePoint original.
    LerDatasUTC = (parametros as record) as list =>
        let
            pagina = Json.Document(Web.Contents(SiteUrl, [
                RelativePath="_api/web/lists(guid'" & ListId & "')/items",
                Query=parametros,
                Headers=[Accept="application/json;odata=nometadata"]
            ])),
            registros = pagina[value],
            proxima = Record.FieldOrDefault(pagina, "odata.nextLink", Record.FieldOrDefault(pagina, "@odata.nextLink", null))
        in List.Combine({registros, if proxima = null then {} else @LerDatasUTC(Uri.Parts(proxima)[Query])}),
    RegistrosUTC = LerDatasUTC([#"$select"="Id,Created,ResolvedAt,SourceCreated", #"$top"="5000"]),
    DatasUTC = Table.FromRecords(List.Transform(RegistrosUTC, each [
        ID=Int64.From(Record.Field(_, "Id")),
        Created=Record.Field(_, "Created"),
        ResolvedAt=Record.FieldOrDefault(_, "ResolvedAt", null),
        SourceCreated=Record.FieldOrDefault(_, "SourceCreated", null)
    ]), type table [ID=number, Created=nullable text, ResolvedAt=nullable text, SourceCreated=nullable text]),

    // O conector 2.0 pode retornar os nomes de exibição em português.
    NomesNormalizados = List.Accumulate(
        {{"Título", "Title"}, {"Titulo", "Title"}, {"Criado", "Created"}, {"Criado em", "Created"}, {"Id", "ID"}},
        Lista,
        (estado, par) => if Table.HasColumns(estado, par{1}) then estado
            else Table.RenameColumns(estado, {par}, MissingField.Ignore)
    ),
    Colunas = {"ID", "Title", "Description", "Requester", "Department", "Category", "Priority", "Status", "AssignedTo", "Created", "ResolvedAt", "SourceID", "SourceCreated"},
    Ausentes = List.Difference(Colunas, Table.ColumnNames(NomesNormalizados)),
    Selecionadas = if List.IsEmpty(Ausentes) then Table.SelectColumns(NomesNormalizados, Colunas)
        else error Error.Record("Esquema Tickets", "Colunas não encontradas. Atualize a origem ou confira seus nomes.", [Colunas=Ausentes]),

    // Trata escolha simples devolvida como texto, registro ou coleção unitária.
    // Não expande linhas nem transforma escolha múltipla em chamados duplicados.
    ParaTexto = (valor as any) as nullable text =>
        if valor = null then null
        else if Value.Is(valor, type record) then
            let
                chaves = List.Select({"Value", "value", "Label", "lookupValue", "LookupValue"}, each Record.HasFields(valor, _))
            in
                if List.IsEmpty(chaves) then error "Registro sem campo de texto reconhecido. Confira a coluna na origem."
                else @ParaTexto(Record.Field(valor, chaves{0}))
        else if Value.Is(valor, type list) then
            if List.IsEmpty(valor) then null
            else if List.Count(valor) = 1 then @ParaTexto(valor{0})
            else error "Esperada uma escolha única; foram encontrados vários valores."
        else if Value.Is(valor, type table) then @ParaTexto(Table.ToRecords(valor))
        else
            let texto = Text.Trim(Text.Clean(Text.Replace(Text.From(valor, "pt-BR"), Character.FromNumber(160), " ")))
            in if texto = "" then null else texto,

    Canonico = (valor as nullable text, opcoes as list) as nullable text =>
        if valor = null then null
        else let encontrados = List.Select(opcoes, each Text.Upper(_, "pt-BR") = Text.Upper(valor, "pt-BR"))
        in if List.IsEmpty(encontrados) then valor else encontrados{0},

    ParaInteiro = (valor as any) as nullable number =>
        if valor = null or (Value.Is(valor, type text) and Text.Trim(valor) = "") then null
        else let numero = Number.From(valor, "pt-BR")
        in if numero = Number.RoundDown(numero) then Int64.From(numero)
            else error "ID deve ser um número inteiro.",

    ParaDataHora = (valor as any) as nullable datetime =>
        if valor = null or (Value.Is(valor, type text) and Text.Trim(valor) = "") then null
        else if Value.Is(valor, type datetimezone) then DateTimeZone.RemoveZone(DateTimeZone.SwitchZone(valor, -3))
        else if Value.Is(valor, type datetime) or Value.Is(valor, type date) then
            DateTime.From(valor)
        else if Value.Is(valor, type text) then
            let
                texto = Text.Trim(valor),
                tamanho = Text.Length(texto),
                zonaExplicita = Text.EndsWith(Text.Upper(texto), "Z") or
                    (tamanho >= 6 and List.Contains({"+", "-"}, Text.Middle(texto, tamanho - 6, 1)) and Text.Middle(texto, tamanho - 3, 1) = ":")
            in
                if zonaExplicita then @ParaDataHora(DateTimeZone.FromText(texto, [Culture="pt-BR"]))
                else @ParaDataHora(DateTime.FromText(texto, [Culture="pt-BR"]))
        else error "Valor de data não reconhecido. Confira a origem.",

    CamposTexto = {"Title", "Description", "Requester", "Department", "Category", "Priority", "Status", "AssignedTo"},
    ChavesTipadas = Table.TransformColumns(Selecionadas, {{"ID", ParaInteiro, Int64.Type}}),
    SemDatasRegionais = Table.RemoveColumns(ChavesTipadas, {"Created", "ResolvedAt", "SourceCreated"}),
    JuncaoDatas = Table.NestedJoin(SemDatasRegionais, {"ID"}, DatasUTC, {"ID"}, "DatasOriginaisUTC", JoinKind.LeftOuter),
    DatasConferidas = if List.AllTrue(List.Transform(JuncaoDatas[DatasOriginaisUTC], each Table.RowCount(_) = 1)) then JuncaoDatas
        else error "Não foi possível localizar uma única linha de datas UTC para cada chamado. Atualize novamente e confira a lista.",
    ComDatasUTC = Table.ExpandTableColumn(DatasConferidas, "DatasOriginaisUTC", {"Created", "ResolvedAt", "SourceCreated"}),
    TextosLimpos = Table.TransformColumns(ComDatasUTC, List.Transform(CamposTexto, each {_, ParaTexto, type nullable text})),
    Padronizadas = Table.TransformColumns(TextosLimpos, {
        {"Department", each Canonico(_, {"Produção", "Logística", "Recursos Humanos", "Financeiro", "Tecnologia da Informação", "Qualidade", "Administrativo"}), type nullable text},
        {"Category", each Canonico(_, {"Suporte técnico", "Manutenção", "Infraestrutura", "Solicitação administrativa", "Problema operacional"}), type nullable text},
        {"Priority", each Canonico(_, {"Baixa", "Média", "Alta", "Crítica"}), type nullable text},
        {"Status", each Canonico(_, {"Aberto", "Em andamento", "Resolvido"}), type nullable text}
    }),
    Tipadas = Table.TransformColumns(Padronizadas, {
        {"ID", ParaInteiro, Int64.Type}, {"SourceID", ParaInteiro, Int64.Type},
        {"Created", ParaDataHora, type nullable datetime},
        {"ResolvedAt", ParaDataHora, type nullable datetime},
        {"SourceCreated", ParaDataHora, type nullable datetime}
    }),

    // Preserva a criação real da lista e expõe a abertura efetiva para o DAX existente.
    CriacaoSistema = Table.RenameColumns(Tipadas, {{"Created", "SystemCreated"}}),
    AberturaEfetiva = Table.AddColumn(CriacaoSistema, "Created", each
        if [SourceCreated] = null then [SystemCreated] else [SourceCreated], type nullable datetime),

    Validacao = Table.AddColumn(AberturaEfetiva, "RegistroValido", each
        [ID] <> null and [ID] > 0 and [Created] <> null and [SystemCreated] <> null and
        List.AllTrue(List.Transform({[Title], [Description], [Requester]}, each _ <> null and _ <> "")) and
        List.Contains({"Produção", "Logística", "Recursos Humanos", "Financeiro", "Tecnologia da Informação", "Qualidade", "Administrativo"}, [Department]) and
        List.Contains({"Suporte técnico", "Manutenção", "Infraestrutura", "Solicitação administrativa", "Problema operacional"}, [Category]) and
        List.Contains({"Baixa", "Média", "Alta", "Crítica"}, [Priority]) and
        List.Contains({"Aberto", "Em andamento", "Resolvido"}, [Status]) and
        (if [SourceID] = null then true else [SourceID] > 0 and [SourceCreated] <> null) and
        (if [Status] = "Resolvido" then [ResolvedAt] <> null and [ResolvedAt] >= [Created] else [ResolvedAt] = null), type logical),
    Invalidos = Table.SelectRows(Validacao, each not [RegistroValido]),
    Historicos = Table.SelectRows(Validacao, each [SourceID] <> null),
    Resultado = if Table.RowCount(Invalidos) > 0 then
            error Error.Record("Dados inconsistentes", "Selecione a etapa Validacao e filtre RegistroValido = false. Corrija a origem antes de carregar.", [IDs=List.FirstN(Invalidos[ID], 10)])
        else if Table.RowCount(Table.Distinct(Validacao, {"ID"})) <> Table.RowCount(Validacao) then
            error "Há IDs duplicados. Nenhum registro foi excluído automaticamente."
        else if Table.RowCount(Table.Distinct(Historicos, {"SourceID"})) <> Table.RowCount(Historicos) then
            error "Há SourceIDs duplicados na amostra importada. Confira a origem."
        else Table.ReorderColumns(Validacao, {"ID", "Title", "Description", "Requester", "Department", "Category", "Priority", "Status", "AssignedTo", "Created", "ResolvedAt", "SourceID", "SourceCreated", "SystemCreated", "RegistroValido"})
in
    Resultado
