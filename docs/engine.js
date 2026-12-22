// The rules of src/Bench.java in JavaScript, with the same BM25 (k1 = 1.2, b = 0.75). scripts/check_demo.mjs compares the two.
(() => {
const C = {
  km: /[\u1780-\u17b3](?:\u17d2[\u1780-\u17b3]|[\u17b4-\u17d1\u17d3\u17dd]){0,30}|[\u1780-\u17ff]/g,
  th: /[\u0e40-\u0e44]?[\u0e01-\u0e2e][\u0e31\u0e34-\u0e3a\u0e47-\u0e4e]*[\u0e30\u0e32\u0e33\u0e45]*|[\u0e00-\u0e7f]/g,
  lo: /[\u0ec0-\u0ec4]?[\u0e81-\u0eae\u0edc-\u0edf][\u0eb1\u0eb4-\u0ebc\u0ec8-\u0ece]*[\u0eb0\u0eb2\u0eb3\u0ebd]*|[\u0e80-\u0eff]/g,
  my: /[\u1000-\u102a\u103f\u1050-\u1055](?:\u1039[\u1000-\u1021]|\u103a\u1039[\u1000-\u1021]|[\u102b-\u1038\u103a-\u103e\u1056-\u1059]|[\u1000-\u1021](?=\u103a|\u1037\u103a)){0,30}|[\u1000-\u109f]/g,
  bo: /[\u0f40-\u0f6c][\u0f71-\u0fbc]*|[\u0f40-\u0fbc]/g, mm: /[\u1000-\u109f\uaa60-\uaa7f]/g };
const SPLIT = /(?=[\u1000-\u109f\uaa60-\uaa7f])\p{L}(?:(?=[\u1000-\u109f\uaa60-\uaa7f])\p{M})*|[\u1000-\u109f\uaa60-\uaa7f]/gu;
const RUN = /[\u0f40-\u0fbc]+|[\u1780-\u17d3\u17dd]+|[\u0e00-\u0e4e]+|[\u0e80-\u0ece\u0edc-\u0edf]+|[\u1000-\u103f\u1050-\u109f\uaa60-\uaa7f]+|[\p{L}\p{M}\p{N}]+/gu;
const cluster = l => l === 'dz' ? C.bo : C[l] || C.mm;
const norm = s => s.normalize('NFC').replace(/[\u200b-\u200d\u2060]/g, '').replaceAll('\u0e4d\u0e32', '\u0e33').replaceAll('\u0ecd\u0eb2', '\u0eb3').replaceAll('\u0edc', '\u0eab\u0e99').replaceAll('\u0edd', '\u0eab\u0ea1').toLowerCase();
const tr = (s, ...g) => { for (const x of g) for (const c of x.slice(1)) s = s.replaceAll(c, x[0]); return s; };
function fold(s, l) { s = norm(s);
  if (l === 'km') return tr(s.replace(/[\u17c9-\u17d1]/g, '').replaceAll('\u17d2\u1784', '\u17d2\u1789'), 'កគ', 'ខឃ', 'ចជ', 'ឆឈ', 'ដឌតទ', 'ថឋឍធ', 'ណន', 'បព', 'ផភ', 'លឡ', '\u17b7\u17b8\u17b9\u17ba', '\u17bb\u17bc');
  if (l === 'th') return tr(s.replace(/[\u0e01-\u0e2e][\u0e34\u0e38]?\u0e4c/g, '').replace(/[\u0e47-\u0e4e]/g, ''), 'กขฃคฅฆ', 'ชฉฌ', 'ซศษส', 'ยญ', 'ดฎ', 'ตฏ', 'นณ', 'ทฐฑฒถธ', 'พผภ', 'ฟฝ', 'รลฬ', 'หฮ', '\u0e34\u0e35', '\u0e36\u0e37', '\u0e38\u0e39', 'ไใ');
  if (l === 'lo') return tr(s.replace(/[\u0e81-\u0eae]\u0ecc/g, '').replace(/[\u0ec8-\u0ecc]/g, ''), 'ລຣ\u0ebc', 'ຄຂ', 'ຊສ', 'ທຖ', 'ພຜ', 'ຟຝ', 'ຫຮ', 'ຍຢ', '\u0eb4\u0eb5\u0eb6\u0eb7', '\u0eb8\u0eb9', 'ໄໃ');
  if (l === 'bo' || l === 'dz') return tr(s.replace(/[\u0f71\u0fb7]/g, ''), '\u0f4a\u0f4f', '\u0f4b\u0f50', '\u0f4c\u0f51', '\u0f4e\u0f53', '\u0f65\u0f64');
  return tr(s.replaceAll('\u1075\u103b', '\u1078').replace(/[\u1014\u1019]\u103a/g, '\u1036').replace(/[\u1037\u1038\u1087-\u108d\u108f\uaa7b]/g, ''), 'ဂဃ', 'ဇဈ', 'ဒဓဍဎ', 'ဗဘ', 'တဋ', 'ထဌ', 'နဏ', 'လဠ', '\u102d\u102e', '\u102f\u1030', '\u102c\u102b', '\u103b\u103c', '\u1005\u1006', '\u101a\u101b', '\u1004\u105a', '\u1009\u1025', '\u101d\u1040'); }
function pieces(s, l, letters) { const o = [];
  for (const r of norm(s).match(RUN) || []) { const c = r.match(cluster(l)) || [], a = r.charCodeAt(0);
    if (a < 0xe00 || a >= 0x1800 || c.join('') !== r) { o.push(r); continue; }
    const u = letters ? [...r] : 'km th lo'.includes(l) ? c : r.replaceAll('\u1039', '').match(SPLIT) || [];
    if (u.length < 2) o.push(r); for (let i = 0; i + 2 <= u.length; i++) o.push(u[i] + u[i + 1]); }
  return o; }
// the upgraded letter pieces (src/Tune.java, RSE): repeated letters count once, letters one apart, first and last letter
function sounds(s, l) { const o = [];
  for (const r of norm(fold(s, l).replace(/([\p{L}\p{M}])\1+/gu, '$1')).match(RUN) || []) { const a = r.charCodeAt(0), u = [...r], n = u.length; if (a < 0xe00 || a >= 0x1800) { o.push(r); continue; }
    if (n === 1) o.push(r); for (let i = 0; i + 2 <= n; i++) o.push(u[i] + u[i + 1]); for (let i = 0; i + 3 <= n; i++) o.push(u[i] + '0' + u[i + 2]); o.push('1' + u[0], u[n - 1] + '2'); }
  return o; }
// One syllable is too short to hold a typo we could recognise: use neighbouring letters only, then show what contains the exact search first (src/Tune.java, one()).
const one = (q, l) => { const c = norm(q).trim(), a = c.charCodeAt(0); return a >= 0xe00 && a < 0x1800 && (c.match(cluster(l)) || [])[0] === c; };
const seg = {};
const words = (s, l) => [...(seg[l] ??= new Intl.Segmenter(l, {granularity: 'word'})).segment(norm(s))].filter(x => x.isWordLike).map(x => x.segment);
const METHODS = {
  ours: {name: 'This project', fields: [(s, l) => pieces(s, l, false), sounds], once: 1, short: x => x[1] !== '0' && x[0] !== '1' && x[1] !== '2'},
  letters: {name: '2-letter pieces', fields: [(s, l) => pieces(s, l, true)]},
  words: {name: 'Word splitter', fields: [words]} };
class Index {
  constructor(docs, lang, method) { this.docs = docs; this.short = METHODS[method].short; this.lang = lang; this.n = docs.length;
    this.fields = METHODS[method].fields.map(cut => { const post = new Map(), len = []; let sum = 0, used = 0;
      docs.forEach((d, i) => { const tf = new Map(), t = cut(d, lang); len.push(t.length); sum += t.length; used += t.length > 0; for (const x of t) tf.set(x, (tf.get(x) || 0) + 1); for (const [x, c] of tf) { if (!post.has(x)) post.set(x, []); post.get(x).push(i, c); } });
      return {cut, once: METHODS[method].once === METHODS[method].fields.indexOf(cut), post, len, avg: sum / used, used}; }); }
  search(q, k = 10) { const score = new Map(), tiny = this.short && one(q, this.lang);
    for (const f of this.fields) for (const t of f.once ? new Set(f.cut(q, this.lang)) : f.cut(q, this.lang)) { if (tiny && f.once && !this.short(t)) continue; const p = f.post.get(t); if (!p) continue; const df = p.length / 2, idf = Math.log(1 + (f.used - df + .5) / (df + .5));
      for (let i = 0; i < p.length; i += 2) score.set(p[i], (score.get(p[i]) || 0) + idf * p[i + 1] / (p[i + 1] + 1.2 * (.25 + .75 * f.len[p[i]] / f.avg))); }
    const r = [...score].sort((a, b) => Math.abs(b[1] - a[1]) > 1e-6 ? b[1] - a[1] : a[0] - b[0]).slice(0, tiny ? 1000 : k).map(x => x[0]);
    if (tiny) { const e = norm(q).trim(), has = r.map(i => norm(this.docs[i]).includes(e)); return [...r.filter((_, i) => has[i]), ...r.filter((_, i) => !has[i])].slice(0, k); }
    return r; } }
globalThis.Abugida = {Index, METHODS, pieces, fold, words, norm};
})();
