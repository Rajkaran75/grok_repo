// Smoke test: every route and lesson renders, every widget mounts, no console errors or failed requests.
import { chromium } from 'playwright';
const base = process.argv[2] || process.env.BASE || 'http://127.0.0.1:8781/aaos_security/';
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
const errors = [];
page.on('console', (m) => { if (m.type() === 'error') errors.push(['console', page.url(), m.text()]); });
page.on('pageerror', (e) => errors.push(['pageerror', page.url(), e.message]));
page.on('response', (r) => { if (r.status() >= 400) errors.push(['http', r.status(), r.url()]); });
await page.goto(base, { waitUntil: 'networkidle' });
const ids = await page.evaluate(() => AL.COURSE.lessons.map((l) => l.id));
let fails = 0;
for (const id of ids) {
  await page.goto(base + '#/lesson/' + id); await page.waitForTimeout(250);
  const info = await page.evaluate(() => ({
    widgets: [...document.querySelectorAll('[data-widget]')].map((w) => [w.dataset.widget, w.children.length, (w.querySelector('.warn,.werr') || {}).textContent || '']),
    sections: document.querySelectorAll('section.lsec').length, questions: document.querySelectorAll('.q').length, cells: document.querySelectorAll('.cell').length,
  }));
  const bad = info.widgets.filter((w) => w[1] === 0 || w[2]);
  if (!info.widgets.length || bad.length || info.questions < 6 || info.sections < 8) { fails++; console.log('FAIL', id, JSON.stringify(info)); }
  else console.log('ok', id, JSON.stringify(info));
}
for (const p of ['#/map', '#/tara', '#/glossary', '#/sandbox', '#/research', '#/']) {
  await page.goto(base + p); await page.waitForTimeout(250);
  const n = await page.evaluate(() => document.querySelector('main').innerText.length + (document.querySelector('main .cell') ? 1000 : 0));
  if (n < 200) { fails++; console.log('FAIL route', p, 'renders only', n, 'chars'); } else console.log('ok route', p, n);
}
if (errors.length) { fails += errors.length; console.log('ERRORS', JSON.stringify(errors, null, 1)); }
console.log(`SUMMARY smoke failing=${fails}`);
await browser.close(); process.exit(fails ? 1 : 0);
