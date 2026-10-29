/* Execute como Snippet no DevTools da página SharePoint da lista Tickets.
 * Primeiro: await setupTickets()          (somente leitura)
 * Depois:   await setupTickets({apply:true})
 * Não transmite a terceiros. Não exclui itens. Não publica aplicativos.
 */
(() => {
  "use strict";
  const data = /*__PAYLOAD__*/;
  const specs = [
    {name: "Title", type: "Text", required: true},
    {name: "Description", type: "Note", required: true},
    {name: "Requester", type: "Text", required: true},
    {name: "Department", type: "Choice", required: true, choices: data.departments},
    {name: "Category", type: "Choice", required: true, choices: data.categories},
    {name: "Priority", type: "Choice", required: true, choices: data.priorities, defaultValue: "Média"},
    {name: "Status", type: "Choice", required: true, choices: data.statuses, defaultValue: "Aberto"},
    {name: "AssignedTo", type: "Text"},
    {name: "ResolvedAt", type: "DateTime"},
    {name: "SourceID", type: "Number"},
    {name: "SourceCreated", type: "DateTime"}
  ];
  const escapeXml = value => String(value).replace(/[<>&"']/g, c => ({"<":"&lt;", ">":"&gt;", "&":"&amp;", '"':"&quot;", "'":"&apos;"}[c]));
  // A amostra sem fuso é interpretada explicitamente como America/Sao_Paulo (-03:00).
  const toUtc = value => value ? new Date(value + "-03:00").toISOString() : null;
  let busy = false;

  window.setupTickets = async function ({apply = false} = {}) {
    if (busy) throw new Error("Uma execução já está em andamento. Aguarde.");
    busy = true;
    try {
      if (location.protocol !== "https:" || !/\.sharepoint\.com$/i.test(location.hostname)) {
        throw new Error("Abra a lista no domínio SharePoint da sua conta; não execute no GitHub, Power Apps ou lists.microsoft.com.");
      }
      const marker = location.pathname.toLowerCase().indexOf("/lists/");
      if (marker < 0) throw new Error("Abra a página direta da lista: .../Lists/Tickets/AllItems.aspx.");
      const site = location.origin + location.pathname.slice(0, marker);
      const listPath = "/web/lists/getbytitle('Tickets')";
      let digest;
      const checkedUrl = value => {
        const url = new URL(value, site + "/");
        if (url.origin !== location.origin || !url.pathname.startsWith(new URL(site).pathname + "/_api/")) {
          throw new Error("URL fora do site selecionado bloqueada.");
        }
        return url.href;
      };
      async function api(path, method = "GET", body, merge = false) {
        const url = checkedUrl(path.startsWith("https:") ? path : site + "/_api" + path);
        if (method !== "GET" && !digest) {
          const response = await fetch(checkedUrl(site + "/_api/contextinfo"), {
            method: "POST", credentials: "same-origin", headers: {Accept: "application/json;odata=verbose"}
          });
          if (!response.ok) throw new Error(`Autenticação/permissão: HTTP ${response.status}.`);
          digest = (await response.json()).d.GetContextWebInformation.FormDigestValue;
        }
        const headers = {Accept: "application/json;odata=verbose"};
        if (method !== "GET") {
          headers["Content-Type"] = "application/json;odata=verbose";
          headers["X-RequestDigest"] = digest;
          if (merge) Object.assign(headers, {"X-HTTP-Method": "MERGE", "IF-MATCH": "*"});
        }
        const response = await fetch(url, {method, credentials: "same-origin", headers,
          ...(body === undefined ? {} : {body: JSON.stringify(body)})});
        if (!response.ok) {
          const detail = (await response.text()).slice(0, 600);
          throw new Error(`HTTP ${response.status}: ${detail}. Execução interrompida; não repita envios em paralelo.`);
        }
        return response.status === 204 ? null : response.json();
      }
      async function all(path) {
        let page = await api(path);
        const rows = [...page.d.results];
        while (page.d.__next) {
          page = await api(page.d.__next);
          rows.push(...page.d.results);
        }
        return rows;
      }
      const list = (await api(listPath + "?$select=Id,Title,ListItemEntityTypeFullName,RootFolder/ServerRelativeUrl&$expand=RootFolder")).d;
      const currentFolder = decodeURIComponent(location.pathname.slice(marker)).toLowerCase();
      const targetFolder = decodeURIComponent(list.RootFolder.ServerRelativeUrl).toLowerCase();
      if (!decodeURIComponent(location.pathname).toLowerCase().startsWith(targetFolder + "/") || !currentFolder.startsWith("/lists/")) {
        throw new Error("A página aberta não corresponde à lista Tickets encontrada. Nenhuma alteração realizada.");
      }
      const fields = await all(listPath + "/fields?$select=InternalName,Title,TypeAsString,Required,ReadOnlyField,Hidden");
      const byName = new Map(fields.map(field => [field.InternalName, field]));
      // Pré-validação de todos os tipos antes de qualquer gravação.
      for (const spec of specs) {
        const field = byName.get(spec.name);
        if (field && (field.TypeAsString !== spec.type || field.ReadOnlyField || field.Hidden)) {
          throw new Error(`Coluna ${spec.name}: esperado ${spec.type} editável, encontrado ${field.TypeAsString}. Não alterei o tipo nem os dados.`);
        }
        if (!field && fields.some(other => other.Title.toLowerCase() === spec.name.toLowerCase())) {
          throw new Error(`Já existe uma coluna exibida como ${spec.name}, mas com outro nome interno. Precisa de mapeamento antes de continuar.`);
        }
        if (field && spec.choices) {
          const actual = (await api(listPath + `/fields/getbyinternalnameortitle('${spec.name}')?$select=Choices`)).d.Choices.results;
          if (actual.some(value => !spec.choices.includes(value))) {
            throw new Error(`A coluna ${spec.name} contém opções adicionais. Revise antes de automatizar para não remover opções existentes.`);
          }
        }
      }
      const initial = await all(listPath + "/items?$top=5000");
      function indexed(items) {
        const result = new Map();
        for (const item of items) {
          if (item.SourceID == null) continue;
          const key = Number(item.SourceID);
          if (result.has(key)) throw new Error(`SourceID duplicado: ${key}. Resolva a duplicação antes de continuar.`);
          result.set(key, item);
        }
        return result;
      }
      const existing = indexed(initial);
      const missing = data.rows.filter(row => !existing.has(Number(row.ID)));
      console.table({lista: list.Title, itensAtuais: initial.length,
        colunasNovas: specs.filter(spec => !byName.has(spec.name)).length,
        importar: missing.length, jaImportados: data.rows.length - missing.length,
        modo: apply ? "APLICAR" : "PRÉVIA — nenhuma gravação"});
      if (!apply) {
        console.log("Prévia concluída. Para criar campos e importar: await setupTickets({apply:true})");
        return {preview: true, newItems: missing.length};
      }
      for (const spec of specs) {
        const endpoint = listPath + `/fields/getbyinternalnameortitle('${spec.name}')`;
        if (!byName.has(spec.name)) {
          let extra = spec.type === "Note" ? ' RichText="FALSE" NumLines="6"' : "";
          if (spec.type === "DateTime") extra = ' Format="DateTime"';
          if (spec.type === "Number") extra = ' Decimals="0"';
          if (spec.type === "Choice") extra = ' Format="Dropdown" FillInChoice="FALSE"';
          const choices = spec.choices ? "<CHOICES>" + spec.choices.map(value => `<CHOICE>${escapeXml(value)}</CHOICE>`).join("") + "</CHOICES>" : "";
          const schema = `<Field Type="${spec.type}" Name="${spec.name}" StaticName="${spec.name}" DisplayName="${spec.name}" Required="FALSE"${extra}>${choices}</Field>`;
          await api(listPath + "/fields/createfieldasxml", "POST", {parameters: {
            __metadata: {type: "SP.XmlSchemaFieldCreationInformation"}, SchemaXml: schema, Options: 0}});
          console.log("Coluna criada:", spec.name);
        }
        const config = {__metadata: {type: spec.type === "Choice" ? "SP.FieldChoice" : spec.type === "DateTime" ? "SP.FieldDateTime" : "SP.Field"}};
        if (spec.choices) {
          config.Choices = {results: spec.choices};
          config.FillInChoice = false;
          config.DefaultValue = spec.defaultValue || null;
        }
        if (spec.type === "DateTime") { config.DisplayFormat = 1; config.DefaultValue = null; }
        if (Object.keys(config).length > 1) await api(endpoint, "POST", config, true);
      }
      let created = 0;
      for (const row of missing) {
        const item = {__metadata: {type: list.ListItemEntityTypeFullName}};
        for (const name of ["Title", "Description", "Requester", "Department", "Category", "Priority", "Status", "AssignedTo"]) item[name] = row[name];
        item.SourceID = Number(row.ID);
        item.SourceCreated = toUtc(row.Created);
        item.ResolvedAt = toUtc(row.ResolvedAt);
        await api(listPath + "/items", "POST", item);
        created++;
        if (created % 10 === 0 || created === missing.length) console.log(`Importados nesta execução: ${created}/${missing.length}`);
      }
      const finalItems = await all(listPath + "/items?$top=5000");
      const finalIndex = indexed(finalItems);
      for (const row of data.rows) {
        const stored = finalIndex.get(Number(row.ID));
        if (!stored) throw new Error(`Faltou SourceID ${row.ID}.`);
        for (const name of ["Title", "Description", "Requester", "Department", "Category", "Priority", "Status", "AssignedTo"]) {
          if ((stored[name] || "") !== row[name]) throw new Error(`SourceID ${row.ID}: ${name} difere do CSV. Item preservado, sem sobrescrever.`);
        }
        if (Date.parse(stored.SourceCreated) !== Date.parse(toUtc(row.Created)) ||
            (stored.ResolvedAt ? Date.parse(stored.ResolvedAt) : null) !== (row.ResolvedAt ? Date.parse(toUtc(row.ResolvedAt)) : null)) {
          throw new Error(`SourceID ${row.ID}: datas diferem do CSV. Verifique antes do BI.`);
        }
      }
      const incomplete = finalItems.filter(item => specs.some(spec => spec.required && !String(item[spec.name] || "").trim()));
      if (incomplete.length) {
        console.warn("Importação verificada. Obrigatoriedade ainda pendente: preencha os campos vazios dos itens abaixo e execute novamente.");
        console.table(incomplete.map(item => ({ID: item.Id, Title: item.Title,
          camposVazios: specs.filter(spec => spec.required && !String(item[spec.name] || "").trim()).map(spec => spec.name).join(", ")})));
      } else {
        for (const spec of specs.filter(spec => spec.required)) {
          await api(listPath + `/fields/getbyinternalnameortitle('${spec.name}')`, "POST", {
            __metadata: {type: "SP.Field"}, Required: true}, true);
        }
        console.log("Campos obrigatórios configurados.");
      }
      console.log("IMPORTAÇÃO VERIFICADA: 150 chamados históricos, sem SourceIDs duplicados. Atualize o Lists e a fonte Tickets no Studio.");
      return {created, historicalVerified: 150, requiredFieldsPending: incomplete.length};
    } finally {
      busy = false;
    }
  };
  console.log("Automação carregada. Execute await setupTickets() para ver a prévia sem gravação.");
})();
