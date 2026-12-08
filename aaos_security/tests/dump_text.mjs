// Dumps the rendered learner-facing text of every lesson (after widgets mount and with every MC feedback opened),
// excluding look-ahead parts (.fwd, .ahead and the whole "What this unlocks" section) and the site navigation.
// Usage: node dump_text.mjs [out.json] [BASE_URL]   (or BASE env, or the default URL)
import { chromium } from 'playwright'; import fs from 'fs';
const base = process.argv[3] || process.env.BASE || 'http://127.0.0.1:8781/aaos_security/';
const out = process.argv[2] || '/tmp/aaos_lesson_text.json';
const browser = await chromium.launch(); const page = await browser.newPage();
await page.goto(base, { waitUntil: 'networkidle' });
const ids = await page.evaluate(() => AL.COURSE.lessons.map((l) => l.id));
const res = {};
for (const id of ids) {
  await page.goto(base + '#/lesson/' + id); await page.waitForSelector(`#${id}--unlocks`);
  res[id] = await page.evaluate((id) => {
    const parts = [];
    for (const q of document.querySelectorAll('.q')) for (const b of q.querySelectorAll('.opt')) { b.click(); parts.push(q.querySelector('.fb').innerText); }
    document.querySelectorAll('.cell details').forEach((d) => (d.open = true));
    const main = document.getElementById('main').cloneNode(true);
    main.querySelectorAll(`.fwd, .ahead, #${id}--unlocks, nav.chips, .chips a.chip:not(.ts)`).forEach((e) => e.remove());
    main.querySelectorAll('textarea').forEach((t) => t.remove()); // code is checked separately
    return main.innerText + '\n' + parts.join('\n');
  }, id);
}
await page.evaluate(() => localStorage.clear());
fs.writeFileSync(out, JSON.stringify(res)); console.log('wrote', out, Object.keys(res).length, 'lessons');
await browser.close();
