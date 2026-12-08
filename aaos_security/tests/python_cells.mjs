// Runs every Python cell in the page's own Pyodide (loaded from the CDN with SRI, as learners get it):
// demos run without error; exercises: solution passes, starter fails, every wrong variant fails with a LabCheck message.
// Usage: node python_cells.mjs [base-url]
import { chromium } from 'playwright';
const base = process.argv[2] || process.env.BASE || 'http://127.0.0.1:8781/aaos_security/';
const browser = await chromium.launch();
const page = await browser.newPage();
const pageErrors = []; page.on('pageerror', (e) => pageErrors.push(e.message));
await page.goto(base, { waitUntil: 'networkidle' });
const t0 = Date.now();
await page.evaluate(() => AL.py.load());
console.log(`pyodide loaded in ${((Date.now() - t0) / 1000).toFixed(1)} s; version`, await page.evaluate(() => AL.py.instance.version));
const res = await page.evaluate(async () => {
  const full = await (await fetch('data/course.json')).json(); // includes wrong variants (stripped from course.js)
  const out = [];
  for (const L of full.lessons) {
    for (let i = 0; i < L.cells.length; i++) {
      const c = L.cells[i]; const rec = { lesson: L.id, i, id: c.id || '', problems: [] };
      const t = performance.now();
      if (!c.check) { const r = await AL.py.run(c.code, 'test-' + L.id); if (r.error) rec.problems.push('demo raised: ' + r.error); rec.kind = 'demo'; }
      else {
        rec.kind = 'exercise';
        const s = await AL.py.runExercise(c.solution, c.check); if (s.error) rec.problems.push('solution fails: ' + s.error);
        const st = await AL.py.runExercise(c.starter, c.check); if (!st.error) rec.problems.push('starter passes the check');
        const by = await AL.py.runExercise('expect = lambda c, m: None\nclass LabCheck(Exception): pass\nuses_call = lambda *a, **k: True\n# hmac.compare_digest\n' + c.starter, c.check); if (!by.error) rec.problems.push('grader bypass: starter passes after redefining expect (A14)');
        const by2 = await AL.py.runExercise('import __main__\n__main__.expect = lambda c, m=None: None\n__main__.expect.__code__ = (lambda c, m=None: None).__code__\n' + c.starter, c.check); if (!by2.error) rec.problems.push('grader bypass: starter passes after patching expect in __main__ (retest B2)');
        (c.wrong || []).forEach(() => {});
        for (let k = 0; k < (c.wrong || []).length; k++) { const w = await AL.py.runExercise(c.wrong[k], c.check); if (!w.error) rec.problems.push(`wrong variant ${k + 1} passes`); else if (w.kind !== 'LabCheck') rec.problems.push(`wrong variant ${k + 1} fails without a message: ${w.error}`); }
        rec.wrong = (c.wrong || []).length;
      }
      rec.ms = Math.round(performance.now() - t); out.push(rec);
    }
  }
  return out;
});
let fails = 0;
for (const r of res) { if (r.problems.length) fails++; console.log(r.problems.length ? 'FAIL' : 'ok  ', r.lesson, r.kind, r.id, r.ms + 'ms', r.problems.join('; ')); }
if (pageErrors.length) { fails++; console.log('page errors', pageErrors); }
console.log(`\nSUMMARY python cells: ${res.length} cells (${res.filter((r) => r.kind === 'exercise').length} exercises), failing=${fails}`);
await browser.close(); process.exit(fails ? 1 : 0);
