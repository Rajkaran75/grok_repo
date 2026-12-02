// Numeric + behavioural checks of the interactive parts:
//  A. JS linear-algebra kernels (used by every widget) vs NumPy in Pyodide on random matrices
//  B. SVD image demo: displayed rank-k error == sqrt(sum of discarded sigma^2)/||A||_F (Eckart–Young identity)
//  C. Axiom checker and linearity tester give the correct verdicts on fixed cases (incl. traps)
//  D. Other widget invariants (attention rows sum to 1, PageRank is a probability vector, big-picture rank, elimination residual)
//  E. Question UI: per-option rationales, targeted numeric feedback, equivalent answer formats, review links resolve
import { chromium } from 'playwright';
const base = process.argv[2] || process.env.BASE || 'http://127.0.0.1:8765/';
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
const errors = []; page.on('pageerror', (e) => errors.push(e.message)); page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
let fails = 0; const ok = (cond, msg) => { console.log((cond ? 'PASS ' : 'FAIL ') + msg); if (!cond) fails++; };
await page.goto(base, { waitUntil: 'networkidle' });

// ---- A ----
const A = await page.evaluate(async () => {
  const M = LA.M, r = M.rng(42); const rand = (m, n) => Array.from({ length: m }, () => Array.from({ length: n }, () => r() * 2 - 1));
  const cases = []; for (let t = 0; t < 15; t++) { const n = 2 + (t % 4), m = n + (t % 3); /* tall or square: JS lstsq uses normal equations */ cases.push({ X: rand(m, n), S: (() => { const B = rand(n, n); return M.matmul(M.T(B), B); })(), b: Array.from({ length: m }, () => r() * 2 - 1), sq: rand(n, n), bs: Array.from({ length: n }, () => r() * 2 - 1) }); }
  const js = cases.map((c) => ({ sv: M.svd(c.X).S, ev: M.symEig(c.S).values.slice().sort((a, b) => a - b), sol: M.solve(c.sq, c.bs), ls: M.lstsq(c.X, c.b) }));
  await LA.py.load(); const py = LA.py.instance; py.globals.set('cases_json', JSON.stringify(cases));
  const ref = JSON.parse(py.runPython(`
import json, numpy as np
out = []
for c in json.loads(cases_json):
    X = np.array(c['X']); S = np.array(c['S']); A = np.array(c['sq'])
    out.append({'sv': np.linalg.svd(X, compute_uv=False).tolist(), 'ev': np.sort(np.linalg.eigvalsh(S)).tolist(),
                'sol': np.linalg.solve(A, c['bs']).tolist(), 'ls': np.linalg.lstsq(X, c['b'], rcond=None)[0].tolist()})
json.dumps(out)`));
  const maxdiff = (a, b) => { const n = Math.min(a.length, b.length); let d = 0; for (let i = 0; i < n; i++) d = Math.max(d, Math.abs(a[i] - b[i])); return d; };
  return js.map((j, i) => ({ sv: maxdiff(j.sv, ref[i].sv), ev: maxdiff(j.ev, ref[i].ev), sol: maxdiff(j.sol, ref[i].sol), ls: maxdiff(j.ls, ref[i].ls) }));
});
const worst = A.reduce((w, d) => ({ sv: Math.max(w.sv, d.sv), ev: Math.max(w.ev, d.ev), sol: Math.max(w.sol, d.sol), ls: Math.max(w.ls, d.ls) }), { sv: 0, ev: 0, sol: 0, ls: 0 });
ok(worst.sv < 1e-8, `A1 JS SVD singular values match numpy on 15 random tall/square matrices (max diff ${worst.sv.toExponential(1)})`);
ok(worst.ev < 1e-8, `A2 JS symmetric eigensolver matches numpy.eigvalsh (max diff ${worst.ev.toExponential(1)})`);
ok(worst.sol < 1e-6, `A3 JS solve matches numpy.linalg.solve (max diff ${worst.sol.toExponential(1)})`);
ok(worst.ls < 1e-6, `A4 JS lstsq matches numpy.linalg.lstsq (max diff ${worst.ls.toExponential(1)})`);

// ---- B ----
await page.goto(base + '#/lesson/svd'); await page.waitForTimeout(2500);
const B = await page.evaluate(async () => {
  const host = document.querySelector('[data-widget="svdImage"]'); const sl = host.querySelector('input[type=range]'); const res = [];
  for (const k of [1, 5, 20, 60]) { sl.value = k; sl.dispatchEvent(new Event('input')); await new Promise((r) => setTimeout(r, 150)); res.push([k, +host.dataset.relerr, +host.dataset.tailerr]); }
  return res;
});
B.forEach(([k, a, b]) => ok(Math.abs(a - b) < 1e-4, `B rank-${k}: displayed ||A-A_k||_F/||A||_F = ${a} equals sqrt(sum discarded sigma^2)/||A||_F = ${b}`));
ok(B[0][1] > B[1][1] && B[1][1] > B[2][1] && B[2][1] > B[3][1], 'B error decreases as k grows');

// ---- C ----
await page.goto(base + '#/lesson/axioms'); await page.waitForTimeout(800);
const verdicts = await page.evaluate(async () => {
  const host = document.querySelector('[data-widget="axiomChecker"]'); const sel = host.querySelector('select'); const out = {};
  for (const o of sel.options) { sel.value = o.value; sel.dispatchEvent(new Event('change')); out[o.value] = [...host.querySelectorAll('tr.pass, tr.fail')].map((tr) => (tr.classList.contains('pass') ? 1 : 0)); }
  return out;
});
const EXP = { // 1 = holds, 0 = fails; order: closure+, closure·, comm, assoc+, zero, inverse, scalar assoc, 1u=u, distrib vec, distrib scal
  r2: [1, 1, 1, 1, 1, 1, 1, 1, 1, 1], poly: [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
  line1: [0, 0, 1, 1, 0, 0, 1, 1, 1, 1], pos: [1, 0, 1, 1, 0, 0, 1, 1, 1, 1], weird: [1, 1, 1, 1, 1, 1, 1, 1, 1, 0] };
for (const [k, e] of Object.entries(EXP)) ok(JSON.stringify(verdicts[k]) === JSON.stringify(e), `C axiom checker “${k}” verdicts ${JSON.stringify(verdicts[k])} == expected ${JSON.stringify(e)}`);
ok(verdicts.pix && verdicts.pix[0] === 1 && verdicts.pix.slice(6).includes(0), `C 8-bit pixels: closure holds (clipping) but scaling rules break ${JSON.stringify(verdicts.pix)}`);
await page.goto(base + '#/lesson/linear-maps'); await page.waitForTimeout(800);
const lin = await page.evaluate(() => {
  const host = document.querySelector('[data-widget="linearityTest"]'); const sel = host.querySelector('select'); const out = {};
  for (const o of sel.options) { sel.value = o.value; sel.dispatchEvent(new Event('change')); out[o.value] = host.querySelectorAll('b.bad').length === 0; }
  return out;
});
const LIN = { 'Rotation by 40°': true, 'Shear (x+y, y)': true, 'Translation (x+1, y)': false, 'Add 1 to every entry (x+1, y+1)': false, 'Square (x², y)': false, 'ReLU (max(0,x), max(0,y))': false, 'Projection onto y=x': true };
for (const [k, v] of Object.entries(LIN)) ok(lin[k] === v, `C linearity tester: “${k}” → ${lin[k] ? 'linear' : 'not linear'} (expected ${v ? 'linear' : 'not linear'})`);

// ---- D ----
await page.goto(base + '#/lesson/ml-attention'); await page.waitForTimeout(800);
const rs = await page.evaluate(() => document.querySelector('[data-widget="attentionPlay"]').dataset.rowsums.split(',').map(Number));
ok(rs.length > 1 && rs.every((x) => Math.abs(x - 1) < 1e-6), `D attention: every softmax row sums to 1 (${rs.join(', ')})`);
// eig2: a defective shear has exactly one eigendirection — never a duplicated vector
const eig = await page.evaluate(() => {
  const M = LA.M;
  return { shear: M.eig2([[1, 1], [0, 1]]), rot: M.eig2([[0, -1], [1, 0]]), scal: M.eig2([[2, 0], [0, 2]]) };
});
ok(eig.shear.real && eig.shear.defective === true && eig.shear.vectors.length === 1 && Math.abs(eig.shear.values[0] - 1) < 1e-9 && Math.abs(eig.shear.values[1] - 1) < 1e-9, `D eig2: shear [[1,1],[0,1]] returns exactly one eigendirection (defective, λ=1,1; v=${JSON.stringify(eig.shear.vectors[0])})`);
ok(eig.rot.real === false && Math.abs(eig.rot.im - 1) < 1e-9, `D eig2: rotation still has complex eigenvalues (λ = ${eig.rot.re} ± ${eig.rot.im}i)`);
ok(eig.scal.real && !eig.scal.defective && eig.scal.vectors.length === 2 && Math.abs(eig.scal.vectors[0][0] - 1) < 1e-9 && Math.abs(eig.scal.vectors[1][1] - 1) < 1e-9, `D eig2: repeated diagonal [[2,0],[0,2]] still yields two independent eigenvectors [1,0],[0,1]`);
await page.goto(base + '#/lesson/eigen'); await page.waitForTimeout(800);
const shearNote = await page.evaluate(async () => {
  const host = document.querySelector('[data-widget="eigenPlay"]');
  [...host.querySelectorAll('button')].find((b) => b.textContent === 'Shear').click();
  await new Promise((r) => setTimeout(r, 100));
  return host.querySelector('.readout').textContent;
});
ok(/only one eigendirection/.test(shearNote) && /defective/.test(shearNote), `D eigenPlay: Shear preset says only one eigendirection (defective), not two coincident lines (“${shearNote.slice(0, 120)}…”)`);
await page.goto(base + '#/lesson/change-basis'); await page.waitForTimeout(800);
const cb = await page.evaluate(async () => {
  const host = document.querySelector('[data-widget="changeBasis"]');
  const btn = [...host.querySelectorAll('button')].find((b) => /stretch-only/.test(b.textContent));
  const before = btn.disabled;
  const inputs = [...host.querySelectorAll('.matin input[type=number]')];
  const shear = [1, 1, 0, 1];
  inputs.forEach((inp, k) => { inp.value = shear[k]; inp.dispatchEvent(new Event('input', { bubbles: true })); });
  await new Promise((r) => setTimeout(r, 100));
  return { before, after: btn.disabled, note: host.querySelector('.readout').textContent };
});
ok(cb.before === false && cb.after === true && /defective/.test(cb.note), 'D changeBasis: “Find stretch-only basis” is enabled for a diagonalisable A but disabled (with explanation) once A is the shear [[1,1],[0,1]]');
await page.goto(base + '#/lesson/diagonalization'); await page.waitForTimeout(800);
const pr = await page.evaluate(() => document.querySelector('[data-widget="pagerank"]').dataset.rank.split(',').map(Number));
ok(Math.abs(pr.reduce((a, b) => a + b, 0) - 1) < 1e-6 && pr.every((x) => x > 0), `D PageRank vector is a probability vector (${pr.join(', ')})`);
await page.goto(base + '#/lesson/subspaces'); await page.waitForTimeout(800);
const ranks = await page.evaluate(async () => { const host = document.querySelector('[data-widget="bigPicture"]'); const out = {}; for (const b of host.querySelectorAll('button')) { if (/^Rank/.test(b.textContent)) { b.click(); await new Promise((r) => setTimeout(r, 50)); out[b.textContent] = +host.dataset.rank; } } return out; });
ok(ranks['Rank 0'] === 0 && ranks['Rank 1'] === 1 && ranks['Rank 2'] === 2, `D four-subspaces picture reports the right rank for each preset ${JSON.stringify(ranks)}`);
await page.goto(base + '#/lesson/systems'); await page.waitForTimeout(800);
const elim = await page.evaluate(async () => { const host = document.querySelector('[data-widget="elimination"]'); const b = [...host.querySelectorAll('button')].find((x) => /run all/i.test(x.textContent)); b.click(); await new Promise((r) => setTimeout(r, 200)); return host.textContent; });
const resid = (elim.match(/A·x − b = \[([^\]]*)\]/) || [])[1];
ok(resid !== undefined && resid.split(',').every((t) => Math.abs(eval(t.trim().replace(/[^0-9./-]/g, '') || '0')) < 1e-9), `D elimination stepper: back-substituted solution has zero residual [${resid}]`);

// ---- E ----
await page.evaluate(() => localStorage.clear());
await page.goto(base + '#/lesson/determinant'); await page.waitForTimeout(800);
const qs = await page.evaluate(() => window.LA_QUESTIONS.determinant.map((q) => q.id));
const mcRes = await page.evaluate(async (qid) => {
  const box = document.getElementById('q-' + qid); const out = [];
  for (const b of box.querySelectorAll('.opt')) { b.click(); await new Promise((r) => setTimeout(r, 20)); const fb = box.querySelector('.fb'); out.push({ right: b.classList.contains('right'), text: fb.innerText, links: [...fb.querySelectorAll('a')].map((a) => a.getAttribute('href')) }); }
  return out;
}, qs[0]);
ok(mcRes.filter((r) => r.right).length === 1, 'E exactly one option is marked correct');
ok(mcRes.filter((r) => !r.right).every((r) => /Why this is not right/.test(r.text) && /What this answer assumes/.test(r.text) && /If true/.test(r.text) && r.links.length === 1), 'E every wrong option shows why-wrong + misconception/implication + one review link');
ok(mcRes.filter((r) => r.right).every((r) => /Correct/.test(r.text) && /Why:/.test(r.text)), 'E the correct option shows a “why” explanation');
ok(!mcRes.some((r) => /try again/i.test(r.text)), 'E no generic “try again” feedback');
const numId = qs[2];
const numFb = async (v) => page.evaluate(async ([qid, v]) => { const box = document.getElementById('q-' + qid); box.querySelector('input').value = v; box.querySelector('button').click(); await new Promise((r) => setTimeout(r, 20)); return box.querySelector('.fb').innerText; }, [numId, v]);
ok(/added the cross terms/.test(await numFb('32')), 'E numeric: 32 (ad + bc) is recognised as “added the cross terms”');
ok(/sign error/i.test(await numFb('-8')), 'E numeric: −8 is recognised as a sign error');
ok(/Not yet/.test(await numFb('7')), 'E numeric: an unanticipated value gets specific guidance, not a generic message');
ok(/Correct/.test(await numFb('8')), 'E numeric: 8 accepted');
ok(/Correct/.test(await numFb('16/2')), 'E numeric: equivalent form 16/2 accepted');
await page.goto(base + '#/lesson/least-squares'); await page.waitForTimeout(600);
const lsId = await page.evaluate(() => window.LA_QUESTIONS['least-squares'].find((q) => q.type === 'numeric').id);
const lsFb = async (v) => page.evaluate(async ([qid, v]) => { const box = document.getElementById('q-' + qid); box.querySelector('input').value = v; box.querySelector('button').click(); await new Promise((r) => setTimeout(r, 20)); return box.querySelector('.fb').innerText; }, [lsId, v]);
ok(/Correct/.test(await lsFb('7/6, 1.5')), 'E least squares: “7/6, 1.5” accepted (fraction form)');
ok(/Correct/.test(await lsFb('1.1667 1.5')), 'E least squares: “1.1667 1.5” accepted (within tolerance)');
ok(/swapped/.test(await lsFb('1.5, 1.1667')), 'E least squares: swapped order detected');
ok(/Wrong shape/.test(await lsFb('1.5')), 'E least squares: wrong number of entries detected as a shape error');
ok(!/Correct/.test(await lsFb('1.2, 1.5')), 'E least squares: near miss 1.2 rejected');
// complete all determinant questions -> lesson completes, persists across reload, reset clears
await page.goto(base + '#/lesson/determinant'); await page.waitForTimeout(600);
await page.evaluate(async () => { for (const q of window.LA_QUESTIONS.determinant) { const box = document.getElementById('q-' + q.id); if (q.type === 'mc') { const correct = q.options.find((o) => o.correct).text; [...box.querySelectorAll('.opt')].find((b) => b.textContent === correct).click(); } else { box.querySelector('input').value = q.answer.join(', '); box.querySelector('button').click(); } await new Promise((r) => setTimeout(r, 20)); } });
const st = await page.evaluate(() => JSON.parse(localStorage.getItem('linalg-lab-progress-v1')));
ok(st.done.determinant === true, 'E answering every question correctly completes the lesson');
await page.reload(); await page.waitForTimeout(800);
const after = await page.evaluate(() => ({ done: JSON.parse(localStorage.getItem('linalg-lab-progress-v1')).done.determinant, side: document.querySelector('a.navitem.done[href="#/lesson/determinant"]') !== null, status: document.querySelector('.qstatus').textContent }));
ok(after.done && after.side && /3 of 3/.test(after.status), `E progress survives a reload (sidebar ✓, “${after.status.slice(0, 40)}…”)`);
page.once('dialog', (d) => d.accept()); await page.click('#reset'); await page.waitForTimeout(800);
const cleared = await page.evaluate(() => { const p = JSON.parse(localStorage.getItem('linalg-lab-progress-v1') || '{}'); return !(p.done && p.done.determinant); });
ok(cleared, 'E the Reset button clears saved progress');
// review links resolve and scroll
await page.goto(base + '#/lesson/determinant'); await page.waitForTimeout(600);
const link = await page.evaluate(async (qid) => { const box = document.getElementById('q-' + qid); const wrong = [...box.querySelectorAll('.opt')].find((b) => !window.LA_QUESTIONS.determinant[0].options.find((o) => o.text === b.textContent).correct); wrong.click(); await new Promise((r) => setTimeout(r, 20)); return box.querySelector('.fb a').getAttribute('href'); }, qs[0]);
await page.click(`.fb a[href="${link}"]`); await page.waitForTimeout(700);
const landed = await page.evaluate((href) => { const [, , id, sec] = href.split('/'); const t = document.getElementById(id + '--' + sec); if (!t) return null; const r = t.getBoundingClientRect(); return { hash: location.hash, top: Math.round(r.top) }; }, link);
ok(landed && landed.hash === link && landed.top >= 0 && landed.top < 200, `E clicking a review link (${link}) scrolls to that section (top=${landed && landed.top}px)`);
ok(errors.length === 0, `no console/page errors during widget tests (${errors.length}) ${errors.slice(0, 3).join(' | ')}`);
console.log(`\nSUMMARY widget/math/UI checks failing=${fails}`);
await browser.close(); process.exit(fails ? 1 : 0);
