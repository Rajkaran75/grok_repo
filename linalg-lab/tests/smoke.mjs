import { chromium } from 'playwright';
const base = process.argv[2] || process.env.BASE || 'http://127.0.0.1:8765/';
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
const errors = [];
page.on('console', (m) => { if (m.type() === 'error') errors.push(['console', page.url(), m.text()]); });
page.on('pageerror', (e) => errors.push(['pageerror', page.url(), e.message]));
page.on('response', (r) => { if (r.status() >= 400) errors.push(['http', r.status(), r.url()]); });
await page.goto(base, { waitUntil: 'networkidle' });
const ids = await page.evaluate(() => LA.LESSONS.map((l) => l.id));
console.log('lessons:', ids.length);
for (const id of ids) {
  await page.goto(base + '#/lesson/' + id); await page.waitForTimeout(700);
  const info = await page.evaluate(() => [...document.querySelectorAll('[data-widget]')].map((w) => [w.dataset.widget, w.querySelectorAll('canvas,table,.readout,.shapes').length, w.querySelector('.warn') ? w.querySelector('.warn').textContent : '']));
  const katexErr = await page.evaluate(() => document.querySelectorAll('.katex-error').length);
  console.log(id, JSON.stringify(info), 'katexErrors=' + katexErr);
}
for (const p of ['#/map', '#/sandbox', '#/research', '#/']) { await page.goto(base + p); await page.waitForTimeout(500); }
console.log('ERRORS', JSON.stringify(errors, null, 1));
await browser.close();
