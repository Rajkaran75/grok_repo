// Rendering test for simulators (finding A12): drives each simulator's controls in a real browser and checks the
// readout the page shows matches js/logic.js. Usage: node widgets_ui.mjs [BASE_URL]
import { chromium } from 'playwright';
const base = process.argv[2] || process.env.BASE || 'http://127.0.0.1:8781/aaos_security/';
const browser = await chromium.launch(); const page = await browser.newPage({ viewport: { width: 390, height: 900 } });
const errors = []; page.on('pageerror', (e) => errors.push(e.message));
let n = 0, fails = 0; const ok = (c, m) => { n++; if (!c) { fails++; console.log('FAIL', m); } else console.log('ok  ', m); };
const go = async (id) => { await page.goto(base + '#/lesson/' + id); await page.waitForSelector('[data-widget]'); };
const W = (name) => `[data-widget="${name}"]`;
const data = (sel, key) => page.$eval(sel, (e, k) => e.dataset[k], key);
const selectIn = (w, i, v) => page.locator(`${W(w)} select`).nth(i).selectOption(v);
const checkIn = (w, i) => page.locator(`${W(w)} input[type=checkbox]`).nth(i).check();

await go('aaos-arch');
for (const [v, stop] of [['api', '-1'], ['noperm', '2'], ['write', '2'], ['direct', '3']]) { await selectIn('stackTracer', 0, v); ok(await data(`${W('stackTracer')} .readout`, 'stop') === stop, `stackTracer ${v} stops at ${stop}`); }
ok(await page.locator(`${W('stackTracer')} .node.hot`).count() === 1, 'stackTracer highlights the layer that stops the request');

await go('hardening');
ok(await data(`${W('kernelLadder')} .readout`, 'open') === '6', 'kernelLadder: 6 steps open with no layers');
const nLayers = await page.locator(`${W('kernelLadder')} .checks input`).count();
for (let i = 0; i < nLayers; i++) await page.locator(`${W('kernelLadder')} .checks input`).nth(i).check();
ok(await data(`${W('kernelLadder')} .readout`, 'open') === '0', 'kernelLadder: all layers → 0 open');
await checkIn('kernelLadder', nLayers); ok(await data(`${W('kernelLadder')} .readout`, 'open') === '1', 'kernelLadder: address leak reopens one step');

await go('keymint');
await selectIn('keyPlacement', 1, 'rsa4096'); await selectIn('keyPlacement', 2, 'strongbox');
ok(await data(`${W('keyPlacement')} .readout`, 'fit') === 'unsupported', 'keyPlacement: RSA 4096 in StrongBox unsupported');
await selectIn('keyPlacement', 0, 'telemetry'); await selectIn('keyPlacement', 1, 'ecp256');
ok(await data(`${W('keyPlacement')} .readout`, 'fit') === 'poor', 'keyPlacement: high-rate key in StrongBox is poor');

await go('physical-diag');
await selectIn('udsAuth', 0, 'fleet27'); await selectIn('udsAuth', 1, 'extract'); ok(await data(`${W('udsAuth')} .readout`, 'scope') === 'fleet', 'udsAuth: fleet secret → fleet');
await selectIn('udsAuth', 0, 'cert29'); ok(await data(`${W('udsAuth')} .readout`, 'scope') === 'none', 'udsAuth: 0x29 → no vehicle');
ok(await data(`${W('doipReach')} .readout`, 'bad') === '2', 'doipReach: flat network → 2 untrusted parties unlock');
await checkIn('doipReach', 0); await checkIn('doipReach', 1); ok(await data(`${W('doipReach')} .readout`, 'bad') === '0', 'doipReach: segmentation + 0x29 → 0');

await go('data-users');
ok(await page.locator(`${W('userData')} .readout`).nth(1).getAttribute('data-readable') === '0', 'userData: CE before unlock not readable');
await selectIn('userData', 1, 'unlocked'); ok(await page.locator(`${W('userData')} .readout`).nth(1).getAttribute('data-readable') === '1', 'userData: CE after unlock readable');

await go('supply-sdl');
ok(await page.locator(`${W('vexTriage')} .readout.big`).last().getAttribute('data-ok') === '1', 'vexTriage: at start only the "under investigation" default for the update-client case is acceptable');
await selectIn('vexTriage', 0, 'not_affected'); await selectIn('vexTriage', 1, 'vulnerable_code_not_present');
ok(await page.locator(`${W('vexTriage')} .readout.big`).last().getAttribute('data-ok') === '2', 'vexTriage: correct statement for case 1 counts');

await go('regulations');
await selectIn('sumsCheck', 0, 'brake'); ok(await data(`${W('sumsCheck')} .readout`, 'missing') === '8', 'sumsCheck: brake update missing 8');
for (let i = 0; i < 8; i++) await page.locator(`${W('sumsCheck')} .checks input`).nth(i).check();
ok(await data(`${W('sumsCheck')} .readout`, 'missing') === '0', 'sumsCheck: all checks → ready');

// A15: a checkbox stays on the same row as the start of its label, even when the label wraps (390 px)
const misaligned = await page.$$eval('label.chk', (ls) => ls.filter((l) => { const b = l.querySelector('input').getBoundingClientRect(), t = l.querySelector('span').getBoundingClientRect(); return Math.abs(b.top - t.top) > 8 || b.right > t.left; }).length);
ok(misaligned === 0, `checkbox labels aligned at 390 px (${misaligned} misaligned)`);
// A16: every control is at least 24 x 24 px at 390 px (WCAG 2.2 SC 2.5.8); links inside running text are exempt (inline exception)
{ const ids = await page.evaluate(() => AL.COURSE.lessons.map((l) => '#/lesson/' + l.id)); let small = [];
  for (const r of [...ids, '#/research', '#/tara', '#/map', '#/glossary', '#/']) { await page.goto(base + r); await page.waitForTimeout(120);
    const bad = await page.evaluate(() => [...document.querySelectorAll('main a, main button, main input, main select, main summary')].filter((e) => { const st = getComputedStyle(e); if (st.display === 'none' || st.visibility === 'hidden') return false; const q = e.getBoundingClientRect(); if (!q.width) return false; if (e.tagName === 'A' && e.closest('p,li,td,dd,figcaption,.note') && !e.classList.contains('chip') && !e.classList.contains('btn')) return false; return q.width < 24 || q.height < 24; }).length);
    if (bad) small.push(`${r}:${bad}`); }
  ok(small.length === 0, 'touch targets ≥ 24 px at 390 px on every route ' + small.join(' ')); }
// A18: threat scenarios are shown with their titles, not as bare IDs (TARA page and capstone board)
await page.goto(base + '#/tara'); await page.waitForTimeout(150);
ok(await page.evaluate(() => AL.COURSE.tara.rows.every((r) => { const tr = document.getElementById('ts-' + r.id); return tr && tr.children[1].textContent.trim() === r.title; })), 'TARA page: every scenario row shows its title');
await go('capstone');
ok(await page.evaluate(() => AL.COURSE.tara.rows.every((r) => document.querySelector('[data-widget="capstoneBoard"]').textContent.includes(r.title))), 'capstone board: every scenario shown with its title');
// A17: concept map fits the window at 1280 px and 390 px, no clipped titles
for (const vw of [1280, 390]) { await page.setViewportSize({ width: vw, height: 900 }); await page.goto(base + '#/'); await page.waitForTimeout(400); await page.goto(base + '#/map'); await page.waitForSelector('svg.cmap');
  const m = await page.evaluate(() => { const wr = document.querySelector('.cmapwrap'); const nodes = [...document.querySelectorAll('svg.cmap g[data-id]')]; const r = wr.getBoundingClientRect(); return { over: wr.scrollWidth - wr.clientWidth, out: nodes.filter((g) => g.getBoundingClientRect().right > r.right + 1).length, cut: nodes.filter((g) => g.textContent.includes('…')).length }; });
  ok(m.over <= 0 && m.out === 0 && m.cut === 0, `concept map at ${vw} px: no sideways scroll, all nodes visible, no truncated titles ${JSON.stringify(m)}`); }
ok(errors.length === 0, 'no page errors ' + errors.join('; '));
console.log(`\nSUMMARY widgets_ui: ${n - fails}/${n} passed, failing=${fails}`);
await browser.close(); process.exit(fails ? 1 : 0);
