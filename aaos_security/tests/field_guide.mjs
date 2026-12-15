import assert from 'node:assert/strict';
import { chromium } from 'playwright';

const base = process.argv[2] || 'http://127.0.0.1:8781/aaos_security/';
const browser = await chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: 375, height: 820 } });
  const errors = [];
  page.on('pageerror', (error) => errors.push(error.message));
  await page.route(/pyodide/, route => route.abort());
  await page.goto(base);
  assert.equal(await page.locator('.chapter').count(), 5);
  const fits = () => page.evaluate(() => document.documentElement.scrollWidth <= innerWidth);
  assert.ok(await fits(), 'landing fits at 375px');
  assert.ok(await page.locator('#lesson-drawer').evaluate(e => e.inert));
  await page.getByRole('button', { name: 'Toggle lesson list' }).click();
  assert.equal(await page.locator('#menu').getAttribute('aria-expanded'), 'true');
  await page.locator('#search').fill('abcdefabcdef');
  await page.getByRole('status').filter({ hasText: 'No lessons match.' }).waitFor();
  await page.keyboard.press('Escape');
  assert.equal(await page.locator('#menu').getAttribute('aria-expanded'), 'false');
  assert.ok(await page.locator('#menu').evaluate(e => document.activeElement === e));
  await page.getByRole('link', { name: 'Start with the head unit' }).click();
  await page.getByRole('heading', { name: 'A route on the dashboard' }).waitFor();
  const ids = await page.evaluate(() => AL.COURSE.lessons.map(l => l.id));
  for (const id of ids) {
    await page.goto(base + '#/lesson/' + id);
    await page.locator('#' + id + '--brief').waitFor();
    assert.equal(await page.locator('.field-brief').getAttribute('id'), id + '--brief');
    assert.equal(await page.getByRole('heading', { name: 'Evidence check', exact: true }).count(), 1);
    assert.ok(await fits(), id + ' fits at 375px');
  }
  await page.goto(base + '#/lesson/sandbox');
  const run = page.getByRole('button', { name: 'Check declared permissions' });
  const field = page.getByLabel('Editable sample AndroidManifest.xml');
  const starting = await field.inputValue();
  await run.click();
  await page.getByRole('status').filter({ hasText: /Fail.*READ_CONTACTS/ }).waitFor();
  await field.fill(starting.replace(/^.*READ_CONTACTS.*\n/m, ''));
  await run.click();
  await page.getByRole('status').filter({ hasText: /Pass for the sample policy.*not been verified/ }).waitFor();
  await field.fill('<manifest');
  await run.click();
  await page.getByRole('status').filter({ hasText: /Not verified.*well-formed/ }).waitFor();
  await page.goto(base + '#/');
  await page.getByRole('link', { name: /Resume: The application sandbox/ }).waitFor();
  await page.getByRole('link', { name: 'Config and permissions index', exact: true }).click();
  await page.getByRole('heading', { name: 'Config and permissions index', exact: true }).waitFor();
  await page.getByRole('link', { name: 'Try the manifest check' }).click();
  await run.waitFor();
  assert.equal(new URL(page.url()).hash, '#/lesson/sandbox/evidence');
  assert.deepEqual(errors, []);
  console.log('PASS: mobile menu, all lesson briefs and evidence checks, manifest fail/pass/invalid, resume');
} finally {
  await browser.close();
}
