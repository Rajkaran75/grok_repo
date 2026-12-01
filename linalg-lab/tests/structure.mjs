// Structural checks for Raj's requirements and the concept map:
//  S. every lesson: 8 sections in fixed order (bridge, motivation, intuition, example, formal, python, quiz, unlocks),
//     each non-empty; bridge links every prerequisite; a guided tour of >= 3 steps; an interactive widget or Python cell
//     in the intuition section; >= 3 questions incl. conceptual (MC) and computational (numeric)
//  M. concept map: every lesson node links to a lesson that renders; edges form a DAG; every edge goes forward in
//     teaching order; everything reachable from lesson 1; no orphans; completing a lesson's checks unlocks the next node
//  R. every review link used by any question rationale resolves to an element in the rendered page
import { chromium } from 'playwright';
const base = process.argv[2] || process.env.BASE || 'http://127.0.0.1:8765/';
const browser = await chromium.launch(); const page = await browser.newPage();
const errors = []; page.on('pageerror', (e) => errors.push(e.message)); page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
let fails = 0; const ok = (c, m) => { if (!c) { console.log('FAIL ' + m); fails++; } return c; };
await page.goto(base, { waitUntil: 'networkidle' });
const lessons = await page.evaluate(() => LA.LESSONS.map((l) => ({ id: l.id, index: l.index, title: l.title, prereqs: l.prereqs })));
const ORDER = ['bridge', 'motivation', 'intuition', 'example', 'formal', 'python', 'quiz', 'unlocks'];
let sOk = 0;
for (const L of lessons) {
  await page.goto(base + '#/lesson/' + L.id); await page.waitForSelector('#' + L.id + '--unlocks');
  const r = await page.evaluate((id) => {
    const secs = [...document.querySelectorAll('section.lsec')].map((s) => ({ id: s.id, len: s.innerText.replace(/^#?.*\n/, '').trim().length }));
    const intu = document.getElementById(id + '--intuition');
    return { secs, tour: intu.querySelectorAll('ol.tour li').length, interactive: intu.querySelectorAll('[data-widget]').length + intu.querySelectorAll('.cell').length,
      bridgeLinks: [...document.getElementById(id + '--bridge').querySelectorAll('a.chip')].map((a) => a.getAttribute('href')),
      qs: (window.LA_QUESTIONS[id] || []).map((q) => q.type), qdom: document.querySelectorAll('#' + id + '--quiz .q, #' + id + '--quiz [id^="q-"]').length };
  }, L.id);
  let good = true;
  good &= ok(JSON.stringify(r.secs.map((s) => s.id)) === JSON.stringify(ORDER.map((k) => L.id + '--' + k)), `${L.id}: sections out of order ${r.secs.map((s) => s.id.split('--')[1])}`);
  good &= ok(r.secs.every((s) => s.len > 40), `${L.id}: empty section ${r.secs.filter((s) => s.len <= 40).map((s) => s.id)}`);
  good &= ok(r.tour >= 3, `${L.id}: tour has ${r.tour} steps`);
  good &= ok(r.interactive >= 1, `${L.id}: no interactive widget/cell in intuition`);
  good &= ok(L.prereqs.every((p) => r.bridgeLinks.includes('#/lesson/' + p)), `${L.id}: bridge missing prereq links`);
  good &= ok(r.qs.length >= 3 && r.qs.includes('mc') && r.qs.includes('numeric') && r.qdom >= r.qs.length, `${L.id}: questions ${r.qs} (dom ${r.qdom})`);
  if (good) sOk++;
}
console.log(`S lessons passing all structure checks: ${sOk}/${lessons.length}`);

// ---- M ----
await page.goto(base + '#/map'); await page.waitForSelector('svg.cmap');
const map = await page.evaluate(() => ({ nodes: [...document.querySelectorAll('svg.cmap g.node')].map((g) => ({ id: g.dataset.id, link: g.getAttribute('role') === 'link', ml: g.classList.contains('mlnode') })),
  edges: [...document.querySelectorAll('svg.cmap path.edge')].map((p) => [p.dataset.a, p.dataset.b, p.classList.contains('ml')]) }));
const idx = Object.fromEntries(lessons.map((l) => [l.id, l.index]));
const lessonNodes = map.nodes.filter((n) => !n.ml), mlNodes = map.nodes.filter((n) => n.ml);
ok(lessonNodes.length === lessons.length && lessonNodes.every((n) => n.link && idx[n.id] !== undefined), 'M every lesson has exactly one clickable node');
let navOk = 0;
for (const n of lessonNodes) { await page.goto(base + '#/map'); await page.waitForSelector('svg.cmap'); await page.evaluate((id) => document.getElementById('map-' + id).dispatchEvent(new MouseEvent('click', { bubbles: true })), n.id); await page.waitForTimeout(80);
  const h = await page.evaluate(() => ({ hash: location.hash, h1: (document.querySelector('main h1') || {}).textContent || '' })); if (ok(h.hash === '#/lesson/' + n.id && h.h1.length > 0, `M node ${n.id} → ${h.hash}`)) navOk++; }
console.log(`M map nodes that open their lesson: ${navOk}/${lessonNodes.length}`);
const pre = map.edges.filter((e) => !e[2]);
ok(pre.every(([a, b]) => idx[a] < idx[b]), 'M every prerequisite edge points forward in teaching order (implies no cycles): ' + pre.filter(([a, b]) => idx[a] >= idx[b]).join(' '));
// explicit cycle check (Kahn)
const indeg = Object.fromEntries(lessons.map((l) => [l.id, 0])); pre.forEach(([, b]) => indeg[b]++); const q = Object.keys(indeg).filter((k) => !indeg[k]); let seen = 0;
while (q.length) { const x = q.shift(); seen++; pre.filter(([a]) => a === x).forEach(([, b]) => { if (!--indeg[b]) q.push(b); }); }
ok(seen === lessons.length, `M topological sort covers all ${lessons.length} lessons (no cycles)`);
const reach = new Set(['why']); let grew = true; while (grew) { grew = false; pre.forEach(([a, b]) => { if (reach.has(a) && !reach.has(b)) { reach.add(b); grew = true; } }); }
ok(reach.size === lessons.length, `M all lessons reachable from lesson 1 (${reach.size}/${lessons.length})`);
const orphans = lessons.filter((l) => l.id !== 'why' && !pre.some(([, b]) => b === l.id));
const deadEnds = lessons.filter((l) => !map.edges.some(([a]) => a === l.id));
ok(!orphans.length, 'M no orphan lessons (each non-root has a prerequisite) ' + orphans.map((l) => l.id));
ok(!deadEnds.length, 'M no dead ends (each lesson feeds a later lesson or an ML node) ' + deadEnds.map((l) => l.id));
ok(mlNodes.every((n) => map.edges.some(([, b, ml]) => ml && b === n.id)), 'M every ML node is fed by at least one lesson');
const directOk = lessons.every((l) => l.prereqs.every((p) => idx[p] < l.index));
ok(directOk, 'M declared prerequisites always come earlier in the course');
// unlock: complete all checks in "why" → "vectors" becomes ready
await page.evaluate(() => localStorage.clear()); await page.goto(base + '#/map'); await page.waitForSelector('svg.cmap');
const before = await page.evaluate(() => document.getElementById('map-vectors').classList.contains('ready'));
await page.goto(base + '#/lesson/why'); await page.waitForTimeout(400);
await page.evaluate(async () => { for (const q of window.LA_QUESTIONS.why) { const box = document.getElementById('q-' + q.id); if (q.type === 'mc') { const t = q.options.find((o) => o.correct).text; [...box.querySelectorAll('.opt')].find((b) => b.textContent === t).click(); } else { box.querySelector('input').value = q.answer.join(', '); box.querySelector('button').click(); } await new Promise((r) => setTimeout(r, 20)); } });
await page.goto(base + '#/map'); await page.waitForSelector('svg.cmap');
const afterU = await page.evaluate(() => ({ v: document.getElementById('map-vectors').classList.contains('ready'), w: document.getElementById('map-why').classList.contains('done') }));
ok(!before && afterU.v && afterU.w, `M passing lesson 1's checks marks it done and unlocks “vectors” on the map (before=${before}, after=${afterU.v})`);
await page.evaluate(() => localStorage.clear());

// ---- R ----
const hrefs = await page.evaluate(() => { const s = new Set(); Object.values(window.LA_QUESTIONS).flat().forEach((q) => (q.options || []).concat(q.wrong || [], q.otherwise ? [q.otherwise] : []).forEach((o) => o.review && s.add(o.review.href))); return [...s]; });
let rOk = 0;
for (const h of hrefs) { await page.goto(base + h); await page.waitForTimeout(120); const [, , id, sec] = h.split('/'); const found = await page.evaluate((t) => !!document.getElementById(t), id + '--' + sec); if (ok(found, `R review link ${h} has no target`)) rOk++; }
console.log(`R distinct review links resolving to a rendered section: ${rOk}/${hrefs.length}`);
ok(errors.length === 0, `console errors: ${errors.slice(0, 3)}`);
console.log(`\nSUMMARY structure+map+links failing=${fails}`);
await browser.close(); process.exit(fails ? 1 : 0);
