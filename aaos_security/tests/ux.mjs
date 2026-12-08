// UX and accessibility checks: font size, contrast (both themes), 375px overflow, focusable scroll regions,
// lazy Pyodide, relative URLs and SRI, behaviour without Python, keyboard operation.
import { chromium } from 'playwright';
const base = process.argv[2] || process.env.BASE || 'http://127.0.0.1:8781/aaos_security/';
let fails = 0; const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; return c; };
const browser = await chromium.launch();
const routes = await (async () => { const p = await browser.newPage(); await p.goto(base); const r = await p.evaluate(() => AL.COURSE.lessons.map((l) => '#/lesson/' + l.id)); await p.close(); return ['#/', '#/map', '#/tara', '#/glossary', '#/sandbox', '#/research', ...r]; })();

// in-page audit: text size, contrast of every visible text node's element against its effective background, scroll regions
const AUDIT = () => {
  const parse = (c) => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(',').map((x) => parseFloat(x)); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; };
  const lum = ({ r, g, b }) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
  const bgOf = (el) => { const stack = []; for (let e = el; e; e = e.parentElement) { const c = parse(getComputedStyle(e).backgroundColor); if (c && c.a > 0) { stack.push(c); if (c.a >= 1) break; } } let out = { r: 255, g: 255, b: 255 }; if (stack.length && stack[stack.length - 1].a >= 1) out = stack.pop(); while (stack.length) { const c = stack.pop(); out = { r: c.r * c.a + out.r * (1 - c.a), g: c.g * c.a + out.g * (1 - c.a), b: c.b * c.a + out.b * (1 - c.a) }; } return out; };
  const small = [], low = [], scroll = []; const seen = new Set();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    if (!n.textContent.trim()) continue; const el = n.parentElement; if (!el || seen.has(el)) continue; seen.add(el);
    const cs = getComputedStyle(el); const r = el.getBoundingClientRect(); if (!r.width || !r.height || cs.visibility === 'hidden' || cs.display === 'none') continue;
    if (el.closest('svg')) { /* map labels are checked for size below */ }
    const fs = parseFloat(cs.fontSize); if (fs < 12.5) small.push(`${el.tagName}.${el.className} ${fs}px “${n.textContent.trim().slice(0, 30)}”`);
    const fg = parse(el.closest('svg') ? cs.fill !== 'none' && cs.fill.startsWith('rgb') ? cs.fill : cs.color : cs.color); if (!fg) continue;
    const bg = bgOf(el); const L1 = lum(fg), L2 = lum(bg); const ratio = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
    const large = fs >= 24 || (fs >= 18.66 && parseInt(cs.fontWeight) >= 700);
    if (ratio < (large ? 3 : 4.5) && !el.closest('[disabled]') && !el.closest('pre.solution, details:not([open])')) low.push(`${el.tagName}.${(el.className.baseVal ?? el.className)} ${ratio.toFixed(2)} “${n.textContent.trim().slice(0, 30)}”`);
  }
  document.querySelectorAll('*').forEach((e) => { const cs = getComputedStyle(e); if (/(auto|scroll)/.test(cs.overflowX + cs.overflowY) && (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) && e !== document.documentElement && e !== document.body && !['TEXTAREA', 'SELECT'].includes(e.tagName)) { const focusable = e.tabIndex >= 0 || e.querySelector('a,button,input,select,textarea,[tabindex="0"]'); if (!(e.tabIndex >= 0)) scroll.push(`${e.tagName}.${e.className}${focusable ? ' (has focusable child, but region itself not focusable)' : ''}`); } });
  return { small, low, scroll };
};
for (const theme of ['dark', 'light']) {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } }); await ctx.addInitScript((t) => localStorage.setItem('aaos-security-lab-theme', t), theme);
  const page = await ctx.newPage(); const small = [], low = [], scroll = [];
  for (const r of routes) {
    await page.goto(base + r); await page.waitForTimeout(200);
    // open feedback + hints so their text is audited too
    await page.evaluate(() => { document.querySelectorAll('.q').forEach((q) => { const b = q.querySelectorAll('.opt')[1]; if (b) b.click(); }); document.querySelectorAll('details').forEach((d) => (d.open = true)); });
    const a = await page.evaluate(AUDIT); small.push(...a.small.map((x) => r + ' ' + x)); low.push(...a.low.map((x) => r + ' ' + x)); scroll.push(...a.scroll.map((x) => r + ' ' + x));
  }
  ok(small.length === 0, `${theme}: no text smaller than 12.5px on ${routes.length} routes ${[...new Set(small)].slice(0, 6).join(' | ')}`);
  ok(low.length === 0, `${theme}: all text meets WCAG AA contrast (4.5:1, 3:1 large) ${[...new Set(low)].slice(0, 8).join(' | ')}`);
  ok(scroll.length === 0, `${theme}: every scrollable region is keyboard-focusable ${[...new Set(scroll)].slice(0, 6).join(' | ')}`);
  await ctx.close();
}
// cold load, lazy Pyodide, no failed requests
{ const ctx = await browser.newContext(); const page = await ctx.newPage(); const bad = [], errs = [], reqs = [];
  page.on('response', (r) => { if (r.status() >= 400) bad.push(r.status() + ' ' + r.url()); }); page.on('requestfailed', (r) => bad.push('failed ' + r.url()));
  page.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); }); page.on('pageerror', (e) => errs.push(e.message)); page.on('request', (r) => reqs.push(r.url()));
  await page.goto(base, { waitUntil: 'networkidle' });
  ok(!reqs.some((u) => /pyodide/.test(u)), 'home page does not download Pyodide (lazy-loaded)');
  ok(bad.length === 0 && errs.length === 0, `cold load: no failed requests or console errors ${bad.concat(errs).slice(0, 3)}`);
  await ctx.close(); }
// relative URLs only; every external script/stylesheet has SRI
{ const html = await (await fetch(base + 'index.html')).text();
  const abs = [...html.matchAll(/(?:src|href)="(\/[^"]*)"/g)].map((m) => m[1]);
  ok(abs.length === 0, 'index.html uses only relative URLs for its own files ' + abs.join(' '));
  const ext = [...html.matchAll(/<(script|link)\b[^>]*(?:src|href)="https?:[^"]*"[^>]*>/g)].map((m) => m[0]);
  ok(ext.every((t) => /integrity="sha(256|384|512)-/.test(t) && /crossorigin/.test(t)), `every external <script>/<link> in index.html has SRI + crossorigin (${ext.length} found)`);
  const py = await (await fetch(base + 'js/python.js')).text();
  ok(/PYODIDE_SRI = 'sha384-[A-Za-z0-9+/=]{64}'/.test(py) && /s\.integrity = PYODIDE_SRI/.test(py), 'Pyodide loader sets a sha384 integrity hash'); }
// without Python: widgets and questions still work; Run shows a clear message
{ const ctx = await browser.newContext(); await ctx.route(/pyodide/, (r) => r.abort()); const page = await ctx.newPage(); const errs = [];
  page.on('pageerror', (e) => errs.push(e.message));
  await page.goto(base + '#/lesson/secoc'); await page.waitForTimeout(500);
  ok(await page.evaluate(() => document.querySelectorAll('[data-widget] .widget').length > 0), 'with Pyodide blocked, the simulator still renders');
  await page.evaluate(() => { const q = AL.COURSE.questions.secoc[0]; const k = q.options.findIndex((o) => o.correct); document.querySelector(`#q-${q.id} .opt[data-k="${k}"]`).click(); });
  ok(await page.evaluate(() => /Correct/.test(document.querySelector('.q .fb').textContent)), 'with Pyodide blocked, questions still grade');
  const btn = page.locator('.cell button:has-text("Run")').first(); await btn.scrollIntoViewIfNeeded(); await btn.click();
  await page.waitForFunction(() => /Could not load Python/.test((document.querySelector('.cell-out') || {}).textContent || ''), null, { timeout: 15000 }).catch(() => {});
  const msg = await page.evaluate(() => (document.querySelector('.cell-out') || {}).textContent || '');
  ok(/Could not load Python/.test(msg) && /still works/.test(msg), 'with Pyodide blocked, Run explains what happened: “' + msg.slice(0, 80) + '…”');
  ok(errs.length === 0, 'no uncaught exceptions when Python is unavailable ' + errs.join(' | '));
  await ctx.close(); }
// 375px phone: no horizontal page overflow
{ const ctx = await browser.newContext({ viewport: { width: 375, height: 740 }, hasTouch: true, isMobile: true }); const page = await ctx.newPage(); const over = [];
  for (const r of routes) { await page.goto(base + r); await page.waitForTimeout(250); const sw = await page.evaluate(() => document.documentElement.scrollWidth); if (sw > 376) over.push(`${r}=${sw}px`); }
  ok(over.length === 0, `375px viewport: no horizontal scrolling on ${routes.length} routes ${over.join(' ')}`);
  const sc = []; for (const r of routes) { await page.goto(base + r); await page.waitForTimeout(150); sc.push(...(await page.evaluate(AUDIT)).scroll.map((x) => r + ' ' + x)); }
  ok(sc.length === 0, `375px viewport: every scrollable region is keyboard-focusable ${[...new Set(sc)].slice(0, 6).join(' | ')}`);
  await ctx.close(); }
// keyboard
{ const page = await browser.newPage(); await page.goto(base + '#/lesson/can-gateway'); await page.waitForTimeout(400);
  const seen = new Set(); await page.focus('body');
  for (let i = 0; i < 700; i++) { if (await page.evaluate(() => document.activeElement && document.activeElement.tagName === 'TEXTAREA')) await page.keyboard.press('Escape'); await page.keyboard.press('Tab'); seen.add(await page.evaluate(() => { const a = document.activeElement; return a ? a.tagName + (a.classList.contains('opt') ? '.opt' : '') + (a.type ? ':' + a.type : '') : ''; })); }
  const kinds = [...seen].join(' ');
  ok(/A/.test(kinds) && /BUTTON\.opt/.test(kinds) && /INPUT:checkbox|INPUT:range/.test(kinds) && /TEXTAREA/.test(kinds), 'Tab reaches links, answer options, simulator controls and the code editor with no keyboard trap (Esc then Tab leaves an editor): ' + kinds.slice(0, 140));
  const qid = await page.evaluate(() => AL.COURSE.questions['can-gateway'][0].id);
  await page.focus(`#q-${qid} .opt`); await page.keyboard.press('Enter'); await page.waitForTimeout(50);
  ok(await page.evaluate((id) => !!document.querySelector(`#q-${id} .fb`).textContent.trim(), qid), 'Enter on a focused answer option grades it');
  await page.goto(base + '#/map'); await page.waitForTimeout(300); await page.focus('svg.cmap g[data-id="binder"]'); await page.keyboard.press('Enter'); await page.waitForTimeout(150);
  ok(await page.evaluate(() => location.hash === '#/lesson/binder'), 'Enter on a focused concept-map node opens the lesson');
  await page.close(); }
// finding A9: wrong-answer feedback and its review link never show the answer (every numeric question, every targeted wrong value)
{ const page = await browser.newPage(); const leaks = []; let n = 0;
  const ids = await page.goto(base + '#/').then(() => page.evaluate(() => AL.COURSE.lessons.map((l) => l.id)));
  for (const id of ids) {
    await page.goto(base + '#/lesson/' + id); await page.waitForTimeout(120);
    leaks.push(...await page.evaluate(() => {
      window.__n = 0; const out = []; const L = location.hash.split('/')[2];
      for (const q of AL.COURSE.questions[L].filter((x) => x.type === 'numeric')) {
        const box = document.querySelector(`#q-${q.id}`), inp = box.querySelector('input'), btn = box.querySelector('button');
        for (const v of [...q.wrong.map((w) => w.value), 987654321]) {
          inp.value = String(v); btn.click(); const fb = box.querySelector('.fb'); const t = fb.textContent; const a = fb.querySelector('a.review');
          if (!a || !/^Review: lesson \d+, .+, section “.+”$/.test(a.textContent)) out.push(`${q.id}/${v}: review link label “${a ? a.textContent : 'missing'}”`);
          const ans = q.answer; const forms = Number.isInteger(ans) ? (Math.abs(ans) >= 10 ? [String(ans), ans.toLocaleString('en-US')] : []) : [String(+ans.toPrecision(3))];
          for (const f of forms) if (new RegExp('(^|[^\\d.,])' + f.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '($|[^\\d]|[.,][^\\d])').test(t)) out.push(`${q.id}/${v}: feedback shows ${f}`);
          window.__n = (window.__n || 0) + 1;
        }
        localStorage.clear();
      }
      return out; }));
    n += await page.evaluate(() => window.__n || 0);
  }
  ok(leaks.length === 0 && n > 100, `numeric wrong-answer feedback hides the answer and links with a neutral label (${n} attempts) ${leaks.slice(0, 5).join(' | ')}`);
  await page.close(); }
console.log(`\nSUMMARY ux checks failing=${fails}`);
await browser.close(); process.exit(fails ? 1 : 0);
