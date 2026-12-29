const assert = require("assert");
const u = require("./ext/export_utils.js");

const rows = [
  ["Empresa", "Cidade", "Receita"],
  ['Açaí "Bom", Ltda', "São Paulo", "R$ 12.000,00"],
  ["Padaria Central", "Vitória", "R$ 8.500,00"],
];

const csv = u.rowsToCsv(rows, true);
assert.ok(csv.startsWith("\uFEFF"), "Must include UTF-8 BOM when enabled");
assert.ok(csv.includes('"Açaí ""Bom"", Ltda"'), "Must escape quotes and commas");

const tsv = u.rowsToTsv(rows);
assert.strictEqual(tsv.split("\n").length, 3);
assert.ok(tsv.includes("Empresa\tCidade\tReceita"));

const parsed = JSON.parse(u.rowsToJson(rows));
assert.strictEqual(parsed.length, 2);
assert.strictEqual(parsed[0].Cidade, "São Paulo");
assert.strictEqual(parsed[1].Empresa, "Padaria Central");

console.log("ALL 4 TABLESNAP EXPORT TESTS PASSED!");
