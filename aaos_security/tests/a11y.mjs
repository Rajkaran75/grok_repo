// Accessibility audit (finding A19): axe-core (WCAG 2.x A/AA, 2.2 AA and best practice) on every route, both themes.
// Usage: node a11y.mjs [BASE_URL]
import { chromium } from 'playwright'; import fs from 'fs'; import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const base = process.argv[2] || process.env.BASE || 'http://127.0.0.1:8781/aaos_security/';
const axeSrc = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const browser = await chromium.launch(); const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
await page.goto(base, { waitUntil: 'networkidle' });
const routes = [...(await page.evaluate(() => AL.COURSE.lessons.map((l) => '#/lesson/' + l.id))), '#/', '#/map', '#/tara', '#/glossary', '#/sandbox', '#/research'];
let fails = 0;
for (const theme of ['light', 'dark']) {
  await page.evaluate((t) => localStorage.setItem('aaos-security-lab-theme', t), theme); await page.reload({ waitUntil: 'networkidle' });
  if (await page.evaluate(() => document.documentElement.dataset.theme) !== theme) { fails++; console.log('FAIL could not switch to', theme); }
  for (const r of routes) {
    await page.goto(base + r); await page.waitForTimeout(150); await page.addScriptTag({ content: axeSrc });
    const v = await page.evaluate(async () => (await axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa', 'best-practice'] })).violations.map((x) => `${x.id} ×${x.nodes.length} (${x.nodes[0].target.join(' ')})`));
    if (v.length) { fails++; console.log('FAIL', theme, r, v.join('; ')); }
  }
}
console.log(`\nSUMMARY a11y: ${routes.length * 2} route/theme combinations, failing=${fails}`);
await browser.close(); process.exit(fails ? 1 : 0);
