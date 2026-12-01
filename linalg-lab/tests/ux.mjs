// Cold-load, performance, mobile, touch, keyboard and offline-Python checks.
import { chromium } from 'playwright';
const base = process.argv[2] || process.env.BASE || 'http://127.0.0.1:8765/';
let fails = 0; const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; return c; };
const browser = await chromium.launch();
const routes = await (async () => { const p = await browser.newPage(); await p.goto(base); const r = await p.evaluate(() => LA.LESSONS.map((l) => '#/lesson/' + l.id)); await p.close(); return ['', '#/map', '#/sandbox', '#/research', ...r]; })();

// 1. cold load: fresh context, no cache, every route; no HTTP >= 400, no console errors; Pyodide not fetched until a Python cell is near the viewport
{ const ctx = await browser.newContext(); const page = await ctx.newPage(); const bad = [], errs = [], reqs = [];
  page.on('response', (r) => { if (r.status() >= 400) bad.push(r.status() + ' ' + r.url()); }); page.on('requestfailed', (r) => bad.push('failed ' + r.url()));
  page.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); }); page.on('pageerror', (e) => errs.push(e.message)); page.on('request', (r) => reqs.push(r.url()));
  await page.goto(base, { waitUntil: 'networkidle' });
  const fcp = await page.evaluate(() => (performance.getEntriesByName('first-contentful-paint')[0] || {}).startTime);
  ok(!reqs.some((u) => /pyodide/.test(u)), 'home page does not download Pyodide (lazy-loaded)');
  ok(fcp > 0 && fcp < 3000, `first contentful paint on a cold load = ${Math.round(fcp)} ms (< 3000 ms; local server, no throttling — Lighthouse simulated-throttling FCP reported separately)`);
  for (const r of routes) { await page.goto(base + r, { waitUntil: 'domcontentloaded' }); await page.waitForTimeout(250); }
  await page.waitForLoadState('networkidle');
  const local = reqs.filter((u) => u.startsWith(base));
  ok(bad.length === 0, `cold load of ${routes.length} routes: no 404s / failed requests ${bad.slice(0, 5).join(' | ')}`);
  ok(errs.length === 0, `cold load: no console errors ${errs.slice(0, 3).join(' | ')}`);
  console.log(`   (${local.length} local requests, ${reqs.length - local.length} CDN requests)`);
  await ctx.close(); }

// 2. relative paths only (works from any sub-path such as GitHub Pages /linalg-lab/)
{ const html = await (await fetch(base + 'index.html')).text();
  const abs = [...html.matchAll(/(?:src|href)="(\/[^"]*)"/g)].map((m) => m[1]);
  ok(abs.length === 0, 'index.html uses only relative or absolute-CDN URLs ' + abs.join(' ')); }

// 3. usable without Python: block the Pyodide CDN, widgets + questions still work, Run shows a clear message
{ const ctx = await browser.newContext(); await ctx.route(/pyodide/, (r) => r.abort()); const page = await ctx.newPage(); const errs = [];
  page.on('pageerror', (e) => errs.push(e.message));
  await page.goto(base + '#/lesson/linear-maps'); await page.waitForTimeout(800);
  const w = await page.evaluate(() => document.querySelectorAll('[data-widget] canvas, [data-widget] table, [data-widget] svg').length);
  ok(w > 0, `with Pyodide blocked, the lesson's playgrounds still render (${w} widget elements)`);
  const btn = page.locator('.cell button:has-text("Run")').first(); await btn.scrollIntoViewIfNeeded(); await btn.click();
  await page.waitForFunction(() => /could not start/i.test((document.querySelector('.cell-out.err') || {}).textContent || ''), null, { timeout: 15000 }).catch(() => {});
  const msg = await page.evaluate(() => (document.querySelector('.cell-out.err') || {}).textContent || '');
  ok(/could not start/i.test(msg) && /still works/.test(msg), 'with Pyodide blocked, Run shows a clear failure message: “' + msg.slice(0, 90) + '…”');
  ok(errs.length === 0, 'no uncaught exceptions when Python is unavailable ' + errs.join(' | '));
  await ctx.close(); }

// 4. 375px phone: no horizontal page overflow on any route; touch drag works
{ const ctx = await browser.newContext({ viewport: { width: 375, height: 740 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 }); const page = await ctx.newPage(); const over = [];
  for (const r of routes) { await page.goto(base + r); await page.waitForTimeout(350); const sw = await page.evaluate(() => document.documentElement.scrollWidth); if (sw > 376) over.push(`${r || 'home'}=${sw}px`); }
  ok(over.length === 0, `375px viewport: no horizontal scrolling on ${routes.length} routes ${over.join(' ')}`);
  await page.goto(base + '#/lesson/linear-maps'); await page.waitForTimeout(800);
  const host = page.locator('[data-widget="transformPlay"]'); await host.scrollIntoViewIfNeeded();
  const before = await host.locator('.readout').innerText();
  const pt = await page.evaluate(() => { const c = document.querySelector('[data-widget="transformPlay"] canvas.plane'); const p = c._plane; const [x, y] = p.toPx(...p.handles[0].get()); const r = c.getBoundingClientRect(); return [r.left + x, r.top + y]; });
  const cdp = await ctx.newCDPSession(page);
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: pt[0], y: pt[1] }] });
  for (let i = 1; i <= 5; i++) await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: pt[0] - 8 * i, y: pt[1] - 8 * i }] });
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); await page.waitForTimeout(150);
  const after = await host.locator('.readout').innerText();
  ok(before !== after, 'touch: dragging î with a finger on a phone-size screen updates the transform playground');
  await ctx.close(); }

// 5. keyboard: plots, buttons, questions and map nodes are reachable and operable without a mouse
{ const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  await page.goto(base + '#/lesson/linear-maps'); await page.waitForTimeout(800);
  const host = page.locator('[data-widget="transformPlay"]'); await host.scrollIntoViewIfNeeded();
  const before = await host.locator('.readout').innerText();
  await page.focus('[data-widget="transformPlay"] canvas.plane'); for (let i = 0; i < 5; i++) await page.keyboard.press('ArrowUp');
  const after = await host.locator('.readout').innerText();
  ok(before !== after, 'keyboard: focusing the transform plot and pressing arrow keys moves î');
  let seen = new Set(); await page.focus('body');
  for (let i = 0; i < 400; i++) { if (await page.evaluate(() => document.activeElement && document.activeElement.tagName === 'TEXTAREA')) await page.keyboard.press('Escape'); await page.keyboard.press('Tab'); const t = await page.evaluate(() => { const a = document.activeElement; return a ? (a.className.baseVal !== undefined ? 'svg' : a.tagName + '.' + (a.className || '').toString().split(' ')[0]) : ''; }); seen.add(t); }
  const kinds = [...seen].join(' ');
  ok(/A\.navitem/.test(kinds) && /SELECT|INPUT/.test(kinds) && /CANVAS/.test(kinds) && /BUTTON/.test(kinds) && /INPUT/.test(kinds) && /TEXTAREA/.test(kinds), 'Tab reaches sidebar links, plots, buttons, sliders and code editors with no keyboard trap (Esc then Tab leaves an editor): ' + kinds.slice(0, 160));
  await page.goto(base + '#/lesson/determinant'); await page.waitForTimeout(500);
  await page.focus('#q-' + (await page.evaluate(() => window.LA_QUESTIONS.determinant[0].id)) + ' .opt'); await page.keyboard.press('Enter'); await page.waitForTimeout(50);
  ok(await page.evaluate(() => !!document.querySelector('.fb:not(:empty)')), 'keyboard: Enter on a focused answer option grades it');
  await page.goto(base + '#/map'); await page.waitForTimeout(500); await page.focus('#map-vectors'); await page.keyboard.press('Enter'); await page.waitForTimeout(200);
  ok(await page.evaluate(() => location.hash === '#/lesson/vectors'), 'keyboard: Enter on a focused concept-map node opens the lesson');
  await page.close(); }
console.log(`\nSUMMARY ux checks failing=${fails}`);
await browser.close(); process.exit(fails ? 1 : 0);
