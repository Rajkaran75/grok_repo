// Screenshots for review: node shots.mjs [base] [outdir]
import { chromium } from 'playwright';
const base = process.argv[2] || process.env.BASE || 'http://127.0.0.1:8781/aaos_security/';
import { fileURLToPath } from 'url';
const out = process.argv[3] || fileURLToPath(new URL('../../aaos_security-shots', import.meta.url)); // sibling of the aaos_security folder
const browser = await chromium.launch();
const shots = [['home', '#/', 1280], ['map', '#/map', 1280], ['tara', '#/tara', 1280], ['glossary', '#/glossary', 1280],
  ['why-jeep', '#/lesson/why/intuition', 1280], ['tara-workbench', '#/lesson/tara/intuition', 1280], ['binder', '#/lesson/binder/intuition', 1280],
  ['selinux', '#/lesson/selinux/intuition', 1280], ['avb', '#/lesson/avb/intuition', 1280], ['secoc', '#/lesson/secoc/intuition', 1280],
  ['gateway', '#/lesson/can-gateway/intuition', 1280], ['uptane', '#/lesson/ota-uptane/intuition', 1280], ['ids-roc', '#/lesson/ids-vsoc/intuition', 1280],
  ['privacy', '#/lesson/privacy/intuition', 1280], ['capstone', '#/lesson/capstone/intuition', 1280], ['questions', '#/lesson/secoc/check', 1280],
  ['exercise', '#/lesson/secoc/python', 1280], ['mobile-lesson', '#/lesson/vhal', 375]];
for (const [name, hash, w] of shots) {
  const page = await browser.newPage({ viewport: { width: w, height: 900 } });
  await page.goto(base + hash, { waitUntil: 'networkidle' }); await page.waitForTimeout(500);
  await page.screenshot({ path: `${out}/${name}.png` }); await page.close();
}
console.log('shots:', shots.length, '→', out);
await browser.close();
