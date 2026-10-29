// Testes do contrato local com REST simulado; não acessam Microsoft 365.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(require('node:path').join(__dirname, '../data/setup-tickets-sharepoint.js'), 'utf8');

function fixture({items = [], fields, failAfter = Infinity} = {}) {
  const state = {
    fields: fields || [{InternalName:'Title', Title:'Título', TypeAsString:'Text'}],
    items: structuredClone(items), writes:0, inserts:0, failAfter
  };
  const response = data => ({ok:true, status:200, json:async () => ({d:data})});
  const quiet = {log(){}, table(){}, warn(){}};
  const context = {
    console:quiet, URL, location:new URL('https://example.sharepoint.com/personal/demo/Lists/Tickets/AllItems.aspx'),
    fetch: async (url, options = {}) => {
      const path = decodeURIComponent(new URL(url).pathname);
      const body = options.body && JSON.parse(options.body);
      const isPost = options.method === 'POST';
      if (path.endsWith('/contextinfo')) return response({GetContextWebInformation:{FormDigestValue:'test-digest'}});
      if (isPost) state.writes++;
      if (path.endsWith("getbytitle('Tickets')") && !isPost) {
        return response({Id:'mock-list', Title:'Tickets', ListItemEntityTypeFullName:'SP.Data.TicketsListItem',
          RootFolder:{ServerRelativeUrl:'/personal/demo/Lists/Tickets'}});
      }
      if (path.endsWith('/fields') && !isPost) return response({results:state.fields});
      if (path.endsWith('/fields/createfieldasxml')) {
        const xml = body.parameters.SchemaXml;
        const name = xml.match(/ Name="([^"]+)"/)[1];
        const type = xml.match(/ Type="([^"]+)"/)[1];
        state.fields.push({InternalName:name, Title:name, TypeAsString:type, Choices:{results:[]}});
        return response({});
      }
      const fieldMatch = path.match(/fields\/getbyinternalnameortitle\('([^']+)'\)/);
      if (fieldMatch) {
        const field = state.fields.find(field => field.InternalName === fieldMatch[1]);
        assert.ok(field);
        if (isPost) Object.assign(field, body);
        return response(field);
      }
      if (path.endsWith('/items')) {
        if (!isPost) return response({results:state.items});
        if (state.inserts >= state.failAfter) throw new Error('simulated network failure');
        const item = {...body, Id:state.items.length + 1};
        state.items.push(item);
        state.inserts++;
        return response(item);
      }
      throw new Error('Unexpected URL: ' + path);
    }
  };
  context.window = context;
  vm.createContext(context);
  vm.runInContext(source, context);
  return {state, run: options => context.setupTickets(options)};
}

(async () => {
  const test = fixture();
  const preview = await test.run();
  assert.equal(preview.newItems, 150);
  assert.equal(test.state.writes, 0, 'Prévia não grava');
  const imported = await test.run({apply:true});
  assert.equal(imported.historicalVerified, 150);
  assert.equal(imported.created, 150);
  assert.equal(imported.requiredFieldsPending, 0);
  assert.equal(test.state.fields.find(f => f.InternalName === 'Status').DefaultValue, 'Aberto');
  assert.equal(test.state.fields.find(f => f.InternalName === 'Priority').DefaultValue, 'Média');
  assert.equal(test.state.fields.find(f => f.InternalName === 'Description').Required, true);
  const pilot = test.state.items.find(item => item.SourceID === 2);
  assert.equal((Date.parse(pilot.ResolvedAt) - Date.parse(pilot.SourceCreated)) / 3600000, 23);
  assert.equal(test.state.items[0].SourceCreated, '2026-07-11T23:49:00.000Z');
  assert.equal((await test.run({apply:true})).created, 0, 'Reexecução não duplica');
  assert.equal(test.state.items.length, 150);

  const mismatch = fixture({fields:[{InternalName:'Title', Title:'Título', TypeAsString:'Number'}]});
  await assert.rejects(mismatch.run({apply:true}), /esperado Text/);
  assert.equal(mismatch.state.writes, 0);
  const duplicate = fixture({items:[{SourceID:1}, {SourceID:1}]});
  await assert.rejects(duplicate.run({apply:true}), /duplicado/);
  assert.equal(duplicate.state.writes, 0);

  const partial = fixture({failAfter:20});
  await assert.rejects(partial.run({apply:true}), /network failure/);
  assert.equal(partial.state.items.length, 20);
  partial.state.failAfter = Infinity;
  assert.equal((await partial.run({apply:true})).created, 130);
  assert.equal(partial.state.items.length, 150);

  const pending = fixture({items:[{Id:1, Title:'Computador não liga'}]});
  assert.equal((await pending.run({apply:true})).requiredFieldsPending, 1);
  assert.equal(pending.state.items[0].Description, undefined, 'Não sobrescreve item existente');
  console.log('OK: prévia sem gravação, criação/carga, padrões, datas UTC, reexecução, conflito de tipo, duplicatas, retomada parcial e pendência de obrigatórios.');
})().catch(error => {console.error(error); process.exitCode = 1;});
