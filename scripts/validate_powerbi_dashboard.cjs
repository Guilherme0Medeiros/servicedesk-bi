// Valida PBIR nos schemas públicos Microsoft. Não abre nem altera o PBIX.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '..');
const Ajv = require(path.join(root, '.local/m-parser/node_modules/ajv'));
const addFormats = require(path.join(root, '.local/m-parser/node_modules/ajv-formats'));
const target = path.resolve(process.argv[2] || path.join(root, 'powerbi/dashboard'));
const cacheDir = path.join(root, '.local/pbir-validation-cache');
fs.mkdirSync(cacheDir, {recursive:true});
const indexPath = path.join(cacheDir, 'index.json');
const cache = fs.existsSync(indexPath) ? JSON.parse(fs.readFileSync(indexPath, 'utf8')) : {};
const ajv = new Ajv({strict:false, allErrors:true, loadSchema: async uri => {
  if (new URL(uri).hostname !== 'developer.microsoft.com') throw new Error('Origem de schema inesperada: ' + uri);
  if (cache[uri]) return JSON.parse(fs.readFileSync(path.join(cacheDir, cache[uri]), 'utf8'));
  const response = await fetch(uri);
  if (!response.ok) throw new Error('Schema HTTP ' + response.status + ': ' + uri);
  const data = await response.json();
  const filename = 'schema-' + Object.keys(cache).length + '.json';
  fs.writeFileSync(path.join(cacheDir, filename), JSON.stringify(data));
  cache[uri] = filename;
  fs.writeFileSync(indexPath, JSON.stringify(cache, null, 2));
  return data;
}});
addFormats(ajv);

function files(dir) {
  return fs.readdirSync(dir, {withFileTypes:true}).flatMap(item => {
    const filename = path.join(dir, item.name);
    return item.isDirectory() ? files(filename) : [filename];
  });
}

(async () => {
  let checked = 0;
  const model = JSON.parse(fs.readFileSync(path.join(target, 'InternalServiceDesk.SemanticModel/model.bim'), 'utf8'));
  const table = model.model.tables.find(table => table.name === 'Tickets');
  const columns = new Set(table.columns.map(column => column.name));
  const measures = new Set(table.measures.map(measure => measure.name));
  const visuals = [];
  for (const filename of files(target)) {
    if (!/\.(json|pbir|pbism|pbip)$/.test(filename)) continue;
    const item = JSON.parse(fs.readFileSync(filename, 'utf8'));
    if (item.$schema) {
      let validate = ajv.getSchema(item.$schema);
      if (!validate) validate = await ajv.compileAsync({$ref:item.$schema});
      if (!validate(item)) throw new Error(path.relative(target, filename) + '\n' + JSON.stringify(validate.errors, null, 2));
      checked++;
    }
    if (filename.endsWith('visual.json')) {
      visuals.push(item);
      const pos = item.position;
      assert.ok(pos.x >= 0 && pos.y >= 0 && pos.x+pos.width <=1600 && pos.y+pos.height <=1000, item.name + ' fora da página');
      for (const role of Object.values(item.visual.query?.queryState || {})) {
        for (const projection of role.projections) {
          const measure = projection.field.Measure;
          const column = projection.field.Column;
          if (measure) assert.ok(measures.has(measure.Property), 'Medida ausente: ' + measure.Property);
          if (column) assert.ok(columns.has(column.Property), 'Coluna ausente: ' + column.Property);
        }
      }
    }
  }
  assert.equal(visuals.length, 17);
  for (let i=0;i<visuals.length;i++) for(let j=i+1;j<visuals.length;j++) {
    const a=visuals[i].position,b=visuals[j].position;
    assert.ok(!(a.x<b.x+b.width && b.x<a.x+a.width && a.y<b.y+b.height && b.y<a.y+a.height), 'Sobreposição: '+visuals[i].name+' / '+visuals[j].name);
  }
  const result = {schemaValidatedFiles:checked, visuals:visuals.length, geometry:'passed', fieldBindings:'passed', desktopRendering:'pending'};
  fs.writeFileSync(path.join(root,'.local/pbir-validation-result.json'),JSON.stringify(result,null,2));
  console.log(JSON.stringify(result));
})().catch(error=>{console.error(error.message);process.exitCode=1;});
