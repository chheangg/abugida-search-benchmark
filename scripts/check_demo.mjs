// Runs the demo's own code over every test search, to compare with results/names-*.txt (same titles for km, lo, mnw, blk, bo, dz).
import '../docs/engine.js'; import {readFileSync, existsSync} from 'node:fs';
const {Index, METHODS} = globalThis.Abugida;
for (const l of ['km','th','lo','my','shn','mnw','blk','bo','dz']) { await import(`../docs/data/${l}.js`); const {docs, tests, all} = globalThis.DATA[l], out = [];
  for (const m in METHODS) { const x = new Index(docs, l, m); let f = 0, o = 0; for (const [q, a] of tests) { const r = x.search(q); f += r.includes(a); o += r[0] === a; } out.push(`${METHODS[m].name} ${(100*f/tests.length).toFixed(1)}/${(100*o/tests.length).toFixed(1)}`); }
  console.log(l, docs.length === all ? 'all titles' : `${docs.length} of ${all} titles`, '|', out.join(' | '));
  const p = `results/upgraded-names-${l}.txt`; if (existsSync(p)) console.log('   Lucene:', readFileSync(p, 'utf8').split('\n').filter(x => /\| (RSE|N) /.test(x)).map(x => x.split('|')[1].trim().replace(/ .*/, '').replace('RSE', 'this project').replace(/^N$/, '2-letter pieces') + ' ' + x.match(/\) ([\d.]+\/[\d.]+)/)[1]).join(' | ')); }
