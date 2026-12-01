// Runs EVERY Python cell of every lesson headlessly in Pyodide (the same runtime the page uses):
//  - demo cells must run without error
//  - exercises: starter code must run, starter+check must FAIL (the exercise is not pre-solved),
//    solution+check must PASS, and every listed variant must pass/fail as declared
//  - spot checks: selected outputs must contain the claim stated in the lesson text
// Prints one line per cell and a JSON summary. Usage: node python_cells.mjs [base-url]
import { chromium } from 'playwright';
const base = process.argv[2] || process.env.BASE || 'http://127.0.0.1:8765/';
const browser = await chromium.launch();
const page = await browser.newPage();
const pageErrors = []; page.on('pageerror', (e) => pageErrors.push(e.message));
await page.goto(base, { waitUntil: 'networkidle' });
const t0 = Date.now();
await page.evaluate(() => LA.py.load());
console.log(`pyodide loaded in ${((Date.now() - t0) / 1000).toFixed(1)} s`);
// claims made in lesson text that the output must show (lesson, cell index, substring)
const CLAIMS = [
  ['why', 0, 'as a vector it has 48 entries'], ['basis', 0, 'v2 == 2*v1 + v3 ? True'],
  ['axioms', 0, ''],
  ['determinant', 0, 'det(AB) ='],
  ['change-basis', 0, 'in the basis (1,1), (1,-1)'],
  ['least-squares', 1, 'equal: True'], ['least-squares', 1, 'same fit: True  but longer: True'],
  ['svd', 1, 'SVD formula == lstsq: True'], ['svd', 1, 'V S^-1 U^T == np.linalg.pinv: True'], ['svd', 1, 'ridge via SVD == ridge via normal equations: True'],
  ['systems', 1, 'P L U == A: True'],
  ['pca', 1, 'matches sklearn PCA (up to sign): True'],
  ['ml-nn', 1, 'three linear layers == one matrix: True'],
  ['numerics', 0, '0.1 + 0.2 == 0.3 ? False'],
  ['diagonalization', 1, 'columns sum to 1'],
];
const res = await page.evaluate(async (CLAIMS) => {
  const out = []; let k = 0;
  const run = async (code, ns) => { const t = performance.now(); const r = await LA.py.run(code, ns); return { ...r, ms: Math.round(performance.now() - t) }; };
  for (const L of LA.LESSONS) {
    for (let i = 0; i < L.cells.length; i++) {
      const c = L.cells[i]; const rec = { lesson: L.id, i, title: (c.title || '').replace(/<[^>]+>/g, ''), kind: c.check ? 'exercise' : 'demo', problems: [] };
      const ns = `t${k++}`;
      const r = await run(c.code, ns); rec.ms = r.ms; rec.out = r.out.slice(0, 400); rec.figs = r.figs.length;
      if (r.error) rec.problems.push('starter/demo code raised: ' + r.error.split('\n').filter(Boolean).slice(-1)[0]);
      if (c.check) {
        const a = await run(c.check, ns); if (!a.error) rec.problems.push('starter code already passes the check');
        const ns2 = `t${k++}`; const s = await run(c.solution, ns2); const sc = await run(c.check, ns2);
        if (s.error || sc.error) rec.problems.push('solution fails: ' + (s.error || sc.error).split('\n').filter(Boolean).slice(-1)[0]); else rec.checkOut = sc.out.trim();
        rec.variants = [];
        for (const v of c.variants || []) { const ns3 = `t${k++}`; const vr = await run(v.code, ns3); const vc = vr.error ? vr : await run(c.check, ns3); const passed = !vc.error; rec.variants.push({ expected: v.pass, passed, msg: passed ? '' : vc.error.split('\n').filter(Boolean).slice(-1)[0] }); if (passed !== v.pass) rec.problems.push(`variant expected ${v.pass ? 'PASS' : 'FAIL'} but ${passed ? 'passed' : 'failed'}`); }
      }
      for (const [lid, ci, sub] of CLAIMS) if (lid === L.id && ci === i && sub && !r.out.includes(sub)) rec.problems.push(`output does not contain the claimed “${sub}”`);
      out.push(rec);
    }
  }
  return out;
}, CLAIMS);
let bad = 0, ex = 0, demo = 0, variants = 0;
for (const r of res) {
  if (r.kind === 'exercise') ex++; else demo++; variants += (r.variants || []).length;
  if (r.problems.length) bad++;
  console.log(`${r.problems.length ? 'FAIL' : 'ok  '} ${r.lesson.padEnd(16)} #${r.i} ${r.kind.padEnd(8)} ${String(r.ms).padStart(6)} ms  ${r.title}${r.problems.length ? '  <-- ' + r.problems.join('; ') : ''}${r.variants && r.variants.length ? '  variants: ' + r.variants.map((v) => (v.expected ? 'P' : 'F') + (v.passed === v.expected ? '✓' : '✗')).join(' ') : ''}`);
}
const falses = res.filter((r) => /\bFalse\b/.test(r.out)).map((r) => `${r.lesson}#${r.i}: ${r.out.split('\n').filter((l) => /\bFalse\b/.test(l)).join(' | ')}`);
console.log('\nlines printing False (reviewed manually):\n  ' + falses.join('\n  '));
console.log(`\nSUMMARY cells=${res.length} demos=${demo} exercises=${ex} variants=${variants} failing=${bad} pageErrors=${pageErrors.length}`);
await browser.close();
process.exit(bad ? 1 : 0);
