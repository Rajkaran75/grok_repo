// Structural checks on the rendered site:
//  S. every lesson: sections in fixed order (cost from the TARA lesson on), each non-empty; bridge links every prerequisite;
//     guided tour >= 3 steps; a simulator in the intuition section; a Python lab; >= 6 questions incl. MC and numeric
//  M. concept map: one clickable node per lesson that opens it; edges point forward (DAG); all reachable from lesson 1;
//     no orphans or dead ends; completing lesson 1's checks marks it done and makes its dependants ready
//  R. every review link resolves to a rendered section that contains the quoted text
//  P. numeric parser accepts the documented formats and rejects junk
import { chromium } from 'playwright';
const base = process.argv[2] || process.env.BASE || 'http://127.0.0.1:8781/aaos_security/';
const browser = await chromium.launch(); const page = await browser.newPage();
const errors = []; page.on('pageerror', (e) => errors.push(e.message)); page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
let fails = 0; const ok = (c, m) => { if (!c) { console.log('FAIL ' + m); fails++; } return c; };
await page.goto(base, { waitUntil: 'networkidle' });
const lessons = await page.evaluate(() => AL.COURSE.lessons.map((l, i) => ({ id: l.id, index: i, prereqs: l.prereqs, cost: !!l.cost })));
const taraIdx = lessons.find((l) => l.id === 'tara').index;
let sOk = 0;
for (const L of lessons) {
  await page.goto(base + '#/lesson/' + L.id); await page.waitForSelector('#' + L.id + '--unlocks');
  const r = await page.evaluate((id) => {
    const secs = [...document.querySelectorAll('section.lsec')].map((s) => ({ id: s.id.split('--')[1], len: s.innerText.trim().length }));
    const intu = document.getElementById(id + '--intuition');
    return { secs, tour: intu.querySelectorAll('ol.tour li').length, widgets: intu.querySelectorAll('[data-widget]').length,
      cells: document.querySelectorAll('#' + id + '--python .cell').length,
      bridgeLinks: [...document.getElementById(id + '--bridge').querySelectorAll('a.chip')].map((a) => a.getAttribute('href')),
      qs: (AL.COURSE.questions[id] || []).map((q) => q.type), qdom: document.querySelectorAll('#' + id + '--check .q').length };
  }, L.id);
  const ORDER = ['bridge', 'motivation', 'intuition', 'example', 'formal', ...(L.index >= taraIdx ? ['cost'] : []), 'python', 'check', 'unlocks'];
  let good = true;
  good &= ok(JSON.stringify(r.secs.map((s) => s.id)) === JSON.stringify(ORDER), `${L.id}: sections ${r.secs.map((s) => s.id)} != ${ORDER}`);
  good &= ok(r.secs.every((s) => s.len > 60), `${L.id}: near-empty section ${r.secs.filter((s) => s.len <= 60).map((s) => s.id)}`);
  good &= ok(r.tour >= 3, `${L.id}: tour has ${r.tour} steps`);
  good &= ok(r.widgets >= 1, `${L.id}: no simulator in the intuition section`);
  good &= ok(r.cells >= 1, `${L.id}: no Python cell`);
  good &= ok(L.prereqs.every((p) => r.bridgeLinks.includes('#/lesson/' + p)), `${L.id}: bridge missing prerequisite links`);
  good &= ok(r.qs.length >= 6 && r.qs.includes('mc') && r.qs.includes('numeric') && r.qdom === r.qs.length, `${L.id}: questions ${r.qs} (rendered ${r.qdom})`);
  if (good) sOk++;
}
console.log(`S lessons passing all structure checks: ${sOk}/${lessons.length}`);
// ---- M ----
await page.evaluate(() => localStorage.clear());
await page.goto(base + '#/map'); await page.waitForSelector('svg.cmap');
const map = await page.evaluate(() => ({ nodes: [...document.querySelectorAll('svg.cmap g[data-id]')].map((g) => ({ id: g.dataset.id, link: g.getAttribute('role') === 'link', focus: g.getAttribute('tabindex') === '0' })),
  edges: [...document.querySelectorAll('svg.cmap [data-from]')].map((p) => [p.dataset.from, p.dataset.to]) }));
const idx = Object.fromEntries(lessons.map((l) => [l.id, l.index]));
ok(map.nodes.length === lessons.length && map.nodes.every((n) => n.link && n.focus && idx[n.id] !== undefined), `M every lesson has exactly one focusable, clickable node (${map.nodes.length})`);
let navOk = 0;
for (const n of map.nodes) { await page.goto(base + '#/map'); await page.waitForSelector('svg.cmap'); await page.evaluate((id) => document.querySelector(`svg.cmap g[data-id="${id}"]`).dispatchEvent(new MouseEvent('click', { bubbles: true })), n.id); await page.waitForTimeout(60);
  const h = await page.evaluate(() => location.hash); if (ok(h === '#/lesson/' + n.id, `M node ${n.id} → ${h}`)) navOk++; }
console.log(`M map nodes that open their lesson: ${navOk}/${map.nodes.length}`);
const declared = lessons.flatMap((l) => l.prereqs.map((p) => [p, l.id]));
ok(declared.length === map.edges.length && declared.every(([a, b]) => map.edges.some(([x, y]) => x === a && y === b)), `M map draws every declared prerequisite edge (${map.edges.length}/${declared.length})`);
ok(declared.every(([a, b]) => idx[a] < idx[b]), 'M every prerequisite comes earlier in the course (no cycles, no topic jumps backward)');
const reach = new Set(['why']); let grew = true; while (grew) { grew = false; declared.forEach(([a, b]) => { if (reach.has(a) && !reach.has(b)) { reach.add(b); grew = true; } }); }
ok(reach.size === lessons.length, `M all lessons reachable from lesson 1 (${reach.size}/${lessons.length})`);
ok(lessons.every((l) => l.id === 'why' || l.prereqs.length), 'M no orphan lessons');
ok(lessons.every((l, i) => i === lessons.length - 1 || declared.some(([a]) => a === l.id)), 'M no dead ends (each lesson except the capstone feeds a later one): ' + lessons.filter((l, i) => i < lessons.length - 1 && !declared.some(([a]) => a === l.id)).map((l) => l.id));
const dependants = declared.filter(([a]) => a === 'why').map(([, b]) => b).filter((b) => lessons.find((l) => l.id === b).prereqs.length === 1);
await page.goto(base + '#/map'); await page.waitForSelector('svg.cmap');
const before = await page.evaluate((d) => d.map((id) => document.querySelector(`svg.cmap g[data-id="${id}"]`).classList.contains('ready')), dependants);
await page.goto(base + '#/lesson/why'); await page.waitForSelector('#why--check');
await page.evaluate(async () => { for (const q of AL.COURSE.questions.why) { const box = document.getElementById('q-' + q.id);
  if (q.type === 'mc') { const k = q.options.findIndex((o) => o.correct); box.querySelector(`.opt[data-k="${k}"]`).click(); }
  else { box.querySelector('input').value = String(q.answer); box.querySelector('.numrow button').click(); } await new Promise((r) => setTimeout(r, 20)); } });
await page.goto(base + '#/map'); await page.waitForSelector('svg.cmap');
const after = await page.evaluate((d) => ({ done: document.querySelector('svg.cmap g[data-id="why"]').classList.contains('done'), ready: d.map((id) => document.querySelector(`svg.cmap g[data-id="${id}"]`).classList.contains('ready')) }), dependants);
ok(dependants.length > 0 && before.every((x) => !x) && after.done && after.ready.every(Boolean), `M answering lesson 1 correctly marks it done and makes ${dependants} ready`);
await page.evaluate(() => localStorage.clear());
// ---- R ----
const links = await page.evaluate(() => { const s = new Map(); Object.values(AL.COURSE.questions).flat().forEach((q) => (q.options || []).map((o) => o.review).concat((q.wrong || []).map((w) => w.review), q.otherwise ? [q.otherwise.review] : []).filter(Boolean).forEach((r) => s.set(r.lesson + '/' + r.section + '/' + r.find, r))); return [...s.values()]; });
let rOk = 0; const norm = (t) => t.replace(/\s+/g, ' ').toLowerCase();
for (const r of links) { await page.goto(base + `#/lesson/${r.lesson}/${r.section}`); await page.waitForTimeout(40);
  const t = await page.evaluate((id) => { const e = document.getElementById(id); return e ? e.innerText : null; }, r.lesson + '--' + r.section);
  if (ok(t !== null && norm(t).includes(norm(r.find.replace(/<[^>]+>/g, ''))), `R review link #/lesson/${r.lesson}/${r.section} lacks “${r.find}”`)) rOk++; }
console.log(`R distinct review links resolving to a section containing the quoted text: ${rOk}/${links.length}`);
// ---- P ----
const P = await page.evaluate(() => [['4096', 4096], ['4,096', 4096], ['4.1e3', 4100], ['2^12', 4096], ['1/256', 1 / 256], ['−3', -3], ['50%', 50], [' 8.8 ', 8.8], ['abc', null], ['', null], ['1e', null], ['alert(1)', null], ['2^', null]].map(([s, v]) => { const p = AL.parseNumber(s); return [s, v, p.ok ? p.value : null]; }));
for (const [s, v, got] of P) ok(got === v || (v !== null && got !== null && Math.abs(got - v) < 1e-12), `P parseNumber(${JSON.stringify(s)}) = ${got}, expected ${v}`);
ok(errors.length === 0, `console errors: ${errors.slice(0, 3)}`);
console.log(`\nSUMMARY structure+map+links+parser failing=${fails}`);
await browser.close(); process.exit(fails ? 1 : 0);
