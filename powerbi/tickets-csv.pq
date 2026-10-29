// Consulta chamada Tickets. Substitua somente o caminho absoluto abaixo.
let
    Source = Csv.Document(File.Contents("C:\CAMINHO\data\tickets.csv"), [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Clean = Table.TransformColumns(Headers, List.Transform({"Title", "Description", "Requester", "Department", "Category", "Priority", "Status", "AssignedTo"}, (name) => {name, each if _ = null then null else Text.Trim(Text.Clean(_)), type nullable text})),
    EmptyDates = Table.ReplaceValue(Clean, "", null, Replacer.ReplaceValue, {"ResolvedAt"}),
    Typed = Table.TransformColumnTypes(EmptyDates, {{"ID", Int64.Type}, {"Created", type datetime}, {"ResolvedAt", type nullable datetime}}, "en-US"),
    Checked = Table.AddColumn(Typed, "RegistroValido", each
        [ID] <> null and [Created] <> null and
        List.AllTrue(List.Transform({[Title], [Description], [Requester]}, each _ <> null and _ <> "")) and
        List.Contains({"Produção", "Logística", "Recursos Humanos", "Financeiro", "Tecnologia da Informação", "Qualidade", "Administrativo"}, [Department]) and
        List.Contains({"Suporte técnico", "Manutenção", "Infraestrutura", "Solicitação administrativa", "Problema operacional"}, [Category]) and
        List.Contains({"Baixa", "Média", "Alta", "Crítica"}, [Priority]) and
        List.Contains({"Aberto", "Em andamento", "Resolvido"}, [Status]) and
        (if [Status] = "Resolvido" then [ResolvedAt] <> null and [ResolvedAt] >= [Created] else [ResolvedAt] = null), type logical),
    Result = if List.Contains(Checked[RegistroValido], false) or Table.RowCount(Table.Distinct(Checked, {"ID"})) <> Table.RowCount(Checked)
        then error "Há registros inconsistentes ou IDs duplicados. Revise a origem."
        else Checked
in
    Result
