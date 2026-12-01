// Dumps, for every lesson, the rendered prose that a learner reads *before* the forward-looking parts
// (KaTeX replaced by its TeX source; .fwd / .eyebrow / .toc excluded) plus all Python cell code.
// Output JSON is consumed by tests/check_glossary.py.
import { chromium } from 'playwright';
import fs from 'fs';
const base = process.env.BASE || 'http://127.0.0.1:8765/';
const out = process.argv[2] || 'lesson_text.json';
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
await page.goto(base, { waitUntil: 'networkidle' });
const ids = await page.evaluate(() => LA.LESSONS.map((l) => l.id));
const res = {};
for (const id of ids) {
  await page.goto(base + '#/lesson/' + id); await page.waitForTimeout(600);
  res[id] = await page.evaluate((id) => {
    const m = document.querySelector('#main').cloneNode(true);
    m.querySelectorAll('.fwd, .eyebrow, .toc, .sec-quiz, .pysec').forEach((e) => e.remove());
    m.querySelectorAll('.katex').forEach((k) => { const a = k.querySelector('annotation'); k.replaceWith(document.createTextNode(' ' + (a ? a.textContent : '') + ' ')); });
    const L = LA.LESSONS.find((l) => l.id === id);
    const cells = L.cells.map((c) => [c.title || '', c.prompt || '', c.code || '', c.solution || '', c.check || '', ...(c.variants || []).map((v) => v.code || '')].join('\n'));
    const prompts = L.cells.map((c) => (c.title || '') + '\n' + (c.prompt || '') + '\n' + (c.predict || '') + '\n' + (c.hint || '')).join('\n');
    return { prose: m.innerText + '\n' + prompts, code: cells.join('\n'), index: LA.LESSONS.indexOf(L) };
  }, id);
}
fs.writeFileSync(out, JSON.stringify(res, null, 1));
console.log('dumped', ids.length, 'lessons to', out);
await browser.close();
