// Writes t/data/reference.jsonl: random inputs and the results of cold-plunge-calc 1.0.0 (test/index.js).
'use strict';
const c = require('./index.js');
let seed = 20261210; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
const out = [];
for (let i = 0; i < 20000; i++) {
  const us = rnd() < 0.5, o = { units: us ? 'us' : 'metric' };
  if (rnd() < 0.5) o.loss = Math.round(rnd() * 50) / 100;
  if (rnd() < 0.5) o.bag = us ? [7, 10, 20][i % 3] : [3, 5, 10][i % 3];
  if (rnd() < 0.3) o.iceTemp = us ? Math.round(rnd() * 40) - 5 : Math.round(rnd() * 20) - 20;
  const v = us ? Math.round(rnd() * 300 + 10) : Math.round(rnd() * 1100 + 40);
  const s = us ? Math.round(rnd() * 50 + 45) : Math.round(rnd() * 28 + 7);
  const t = s - (us ? Math.round(rnd() * 55) + 1 : Math.round(rnd() * 30) + 1);
  try { out.push({ f: 'ice', a: [v, s, t, o], r: c.iceNeeded(v, s, t, o) }); } catch (e) { out.push({ f: 'ice', a: [v, s, t, o], e: e.message }); }
}
for (let i = 0; i < 20000; i++) {
  const us = rnd() < 0.5, shape = ['round', 'rect', 'oval'][i % 3], o = { units: us ? 'us' : 'metric' };
  const k = us ? 1 : 2.54;
  o.diameter = Math.round((rnd() * 50 + 20) * k); o.length = Math.round((rnd() * 60 + 30) * k); o.width = Math.round((rnd() * 30 + 20) * k);
  if (rnd() < 0.7) o.bodyWeight = us ? Math.round(rnd() * 200 + 90) : Math.round(rnd() * 90 + 40);
  const h = Math.round((rnd() * 25 + 20) * k), d = Math.round((rnd() * 30 + 8) * k);
  try { out.push({ f: 'tub', a: [shape, h, d, o], r: c.tubVolume(shape, h, d, o) }); } catch (e) { out.push({ f: 'tub', a: [shape, h, d, o], e: e.message }); }
}
require('fs').mkdirSync(__dirname + '/../tests/data', { recursive: true });
require('fs').writeFileSync(__dirname + '/../t/data/reference.jsonl', out.map(x => JSON.stringify(x)).join('\n') + '\n');
console.log(out.length, 'cases,', out.filter(x => x.e).length, 'errors');
