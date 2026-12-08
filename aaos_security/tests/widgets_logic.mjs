// Unit tests for the simulator logic (js/logic.js) and consistency of the numbers the lessons quote.
// Usage: node widgets_logic.mjs   (no browser needed)
import { createRequire } from 'module'; import fs from 'fs';
const require = createRequire(import.meta.url);
const L = require('../js/logic.js');
const C = JSON.parse(fs.readFileSync(new URL('../data/course.json', import.meta.url)));
const text = (id) => JSON.stringify(C.lessons.find((l) => l.id === id)).replace(/<[^>]+>/g, ' ');
let fails = 0, n = 0;
const ok = (c, msg) => { n++; if (!c) { fails++; console.log('FAIL', msg); } else console.log('ok  ', msg); };
const near = (a, b, tol) => Math.abs(a - b) <= tol;
// L1 Jeep chain
ok(L.jeepChain({}) === -1, 'Jeep: no controls → the chain completes');
ok(L.jeepChain({ gateway: true }) === 4 && L.jeepChain({ closeport: true }) === 1 && L.jeepChain({ ids: true }) === -1, 'Jeep: gateway breaks step 5, closing the port breaks step 2, an IDS (detect only) breaks nothing');
// L21 Uptane: partial-verification secondaries lose key-compromise resilience (Uptane 2.1.0 5.4.4.1-5.4.4.2)
{ const all = { versionCheck: true, timestampExpiry: true, directorPerVehicle: true, bothRepos: true, threshold: true };
  ok(L.uptaneStops('directorkey', all) !== 'succeeds' && L.uptaneStops('directorkey', all, 'partial').startsWith('succeeds') && L.uptaneStops('both', all, 'partial').startsWith('succeeds'), 'Uptane: full verification stops a Director-key compromise, partial verification does not');
  ok(['rollback', 'freeze', 'mixmatch', 'imagekey'].every((a) => L.uptaneStops(a, all, 'partial') === L.uptaneStops(a, all)), 'Uptane: the other attacks behave the same on a partial-verification secondary'); }
// L6 TARA matrix and spine
ok(L.risk('Severe', 'Very low') === 2 && L.risk('Major', 'High') === 4 && L.risk('Negligible', 'High') === 1, 'TARA: matrix corners as in lesson 6');
for (const r of C.tara.rows) ok(L.risk(r.impact, r.feas) === r.risk, `TARA ${r.id}: stored risk ${r.risk} equals matrix value`);
const covered = new Set(Object.values(L.CAP_CONTROLS).flatMap((c) => c.ts));
ok(C.tara.rows.every((r) => covered.has(r.id)), 'Capstone: every TARA scenario is treated by at least one capstone control');
for (const r of C.tara.rows) for (const lid of r.lessons) ok(C.lessons.find((l) => l.id === lid).tara.includes(r.id), `Spine: ${r.id} listed in lesson ${lid}, and that lesson lists it back`);
// L16 seed-key
const sk = L.seedKeyTime(16, 0, 3, 10); ok(sk.expected === 32768 && near(sk.seconds / 3600, 30.3, 0.1), `Diag: 16-bit key, 3 attempts per 10 s → 32768 expected guesses, ${(sk.seconds / 3600).toFixed(1)} h`);
// L17 surface
const all = Object.fromEntries(L.IFACES.map((f) => [f.id, { on: true, exposed: true, sandboxed: false }]));
const best = Object.fromEntries(L.IFACES.map((f) => [f.id, { on: true, exposed: false, sandboxed: true }]));
ok(L.surfaceScore(best).score === 11 && L.surfaceScore(best).features === 6, 'Surface: all features on, none exposed, all sandboxed → score 11 with 6 features');
// L18 gateway
const tr = L.demoTrace();
const g0 = L.gatewayRun({ allow: new Set([0x3c2, 0x2f1]), rate: 0 }, tr), g2 = L.gatewayRun({ allow: new Set([0x3c2, 0x2f1]), rate: 2 }, tr), g1 = L.gatewayRun({ allow: new Set([0x3c2, 0x2f1]), rate: 1 }, tr);
const gAll = L.gatewayRun({ allow: new Set(tr.map((f) => f.id)), rate: 0 }, tr);
ok(gAll.passAttack === 60, 'Gateway: allow-everything passes all 60 attack frames');
ok(g0.passAttack === 30 && g0.blockLegit === 0, 'Gateway: allowlist without rate limit passes the 30 door-lock flood frames, blocks no legit frame');
ok(g2.passAttack === 2 && g2.blockLegit === 1, `Gateway: rate 2/s passes 2 attack frames and blocks 1 legit frame (got ${g2.passAttack}, ${g2.blockLegit})`);
ok(g1.blockLegit === 11, `Gateway: rate 1/s blocks 11 legit frames (got ${g1.blockLegit})`);
// L19 SecOC
const s = L.secoc(24, 8, 4, 100, false); ok(s.overheadBytes === 4 && s.overheadPct === 50 && s.fits && Math.round(s.secondsToForge) === 167772, 'SecOC: 24-bit MAC + 8-bit FV on classic CAN = 4 of 8 bytes (50 %), 167772 s at 100 tries/s');
ok(!L.secocAccept({ lastFv: 7 }, { fv: 7, macOk: true }).ok && L.secocAccept({ lastFv: 7 }, { fv: 8, macOk: true }).ok && !L.secocAccept({ lastFv: 7 }, { fv: 9, macOk: false }).ok, 'SecOC: replayed FV rejected, newer FV accepted, bad MAC rejected');
// L22 CI gate
ok(L.ciRun({}).escaped === 14 && L.ciRun({ sbom: 1, sepolicy: 1, manifest: 1, sast: 1 }).minutes === 12 && L.ciRun({ sbom: 1, sepolicy: 1, manifest: 1, sast: 1 }).escaped === 0, 'CI: nothing on → 14 defects escape; cheapest full set is 12 minutes');
// L23 privacy
const flows = [{ data: 'driving style', dest: 'insurer', purpose: '', sensitive: true, consent: false, minimised: false }, { data: 'voice', dest: 'on-device', purpose: 'voice', sensitive: true, consent: false, minimised: false }];
ok(L.privacyIssues(flows).length === 3, 'Privacy: insurer flow has 3 issues; on-device voice has none');
// L24 CVSS (values from the FIRST v3.1 equations)
const cv = (v) => L.cvss31(L.parseVector(v));
ok(cv('CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H') === 9.8 && cv('AV:A/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H') === 8.8 && cv('AV:N/AC:L/PR:N/UI:R/S:U/C:H/I:N/A:N') === 6.5 && cv('AV:P/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H') === 6.8 && cv('AV:A/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H') === 9.6, 'CVSS: 9.8, 8.8, 6.5 (round up), 6.8, 9.6 (scope changed)');
ok(L.roundup(4.02) === 4.1 && L.roundup(4.0) === 4.0, 'CVSS: Roundup(4.02)=4.1, Roundup(4.00)=4.0 (spec Appendix A)');
ok(L.cvssSeverity(8.8) === 'High' && L.cvssSeverity(9.0) === 'Critical' && L.cvssSeverity(0) === 'None', 'CVSS: severity bands');
// L25 IDS
const ids = L.idsRates(3, 0.4, 1.5, 36000, 100000);
ok(near(ids.fpr, 0.0027, 0.00001) && near(ids.fpr * 864000, 2333, 1), `IDS: k=3 → FPR 0.27 %, ≈2333 false alarms per car per day (${(ids.fpr * 864000).toFixed(0)})`);
ok(Math.abs(ids.droppedPerHour - ids.fpr * 36000) < 1e-9 && ids.droppedPerHour > 90 && ids.droppedPerHour < 100, 'IDS: blocking at 3σ would drop about 97 legitimate frames per car per hour (FPR 0.27 % × 36 000)');
ok(L.idsRates(5, 0.4, 1.5, 36000, 1).tpr < ids.tpr && L.idsRates(5, 0.4, 1.5, 36000, 1).fpr < ids.fpr, 'IDS: raising k lowers both TPR and FPR');
ok(text('ids-vsoc').includes('2,333') && text('ids-vsoc').includes('0.055 %'), 'IDS: lesson quotes 2,333 and Cho & Shin 0.055 %');
// L26 friction
const fb = L.friction({ avb: 1, fbe: 1, secoc: 1, gw: 1, ids: 1 }, { bootMs: 250, latencyMs: 5, prompts: 2 });
ok(fb.benefit === 21 && fb.bootMs === 220 && fb.over.length === 0, 'Friction: avb+fbe+secoc+gw+ids = benefit 21, 220 ms, within the default budget');
ok(L.friction({ pinapps: 1 }, { bootMs: 250, latencyMs: 5, prompts: 2 }).over.length === 1, 'Friction: PIN before every install breaks the 2-prompt budget');
ok(L.failMode('degrade', 'ivi').camera && !L.failMode('fail-closed-all', 'ivi').camera && L.failMode('fail-open', 'ivi').ivi, 'Fail modes: degrade keeps the camera; fail-closed loses it; fail-open keeps running');
// L28 capstone (finding A4): brute-force all 2^N plans. Every plan that meets the goal (risk and depth rules), and so every
// cheapest one, must contain the defense-in-depth core taught in lessons 1, 12, 13, 18 and 20.
{ const idsC = Object.keys(L.CAP_CONTROLS); let best = Infinity; let cheapest = []; let goalPlans = 0; const lacking = new Set();
  for (let m = 0; m < 1 << idsC.length; m++) {
    const set = new Set(idsC.filter((_, i) => (m >> i) & 1)); const r = L.capstone(C.tara.rows, set);
    if (!r.meetsGoal) continue; goalPlans++;
    for (const req of L.CAP_REQUIRED) if (!set.has(req)) lacking.add(req);
    if (r.cost < best) { best = r.cost; cheapest = [set]; } else if (r.cost === best) cheapest.push(set);
  }
  const allOn = L.capstone(C.tara.rows, new Set(idsC));
  ok(goalPlans > 0 && lacking.size === 0, `Capstone: all ${goalPlans} goal-meeting plans of 2^${idsC.length} include ${L.CAP_REQUIRED.join(', ')}${lacking.size ? ' (missing in some: ' + [...lacking].join(', ') + ')' : ''}`);
  ok(cheapest.length > 0 && cheapest.every((p) => L.CAP_REQUIRED.every((x) => p.has(x))), `Capstone: every one of the ${cheapest.length} cheapest goal-meeting plans (friction ${best}) includes the gateway, verified boot, root of trust, hardening and the hypervisor boundary`);
  const capText = text('capstone');
  ok(best === 10 && allOn.cost === 11 && allOn.meetsGoal, `Capstone: cheapest goal plan costs ${best} (lesson says 10), everything on costs ${allOn.cost} (lesson says 11)`);
  ok(/friction 10/.test(capText) && /costs 11/.test(capText) && !/friction 5\b/.test(capText), 'Capstone: the lesson text quotes 10 and 11 and no longer the old 5');
  const capN1 = C.questions.capstone.find((q) => q.id === 'cap-n1'); ok(capN1 && capN1.answer === best, `Capstone: cap-n1 answer (${capN1 && capN1.answer}) equals the brute-forced minimum ${best}`);
  // each rule is load-bearing: removing one required control breaks the goal, and the reason is visible
  const full = new Set(cheapest[0]);
  for (const req of L.CAP_REQUIRED) { const s2 = new Set(full); s2.delete(req); const r2 = L.capstone(C.tara.rows, s2); ok(!r2.meetsGoal, `Capstone: dropping ${req} from a cheapest plan fails the goal (${r2.depthFails.join(', ') || 'risk'}${r2.inactive.length ? '; inactive: ' + r2.inactive.join(', ') : ''})`); }
  const noAvb = L.capstone(C.tara.rows, new Set(['selinux', 'rot'])); ok(noAvb.inactive.includes('selinux'), 'Capstone: SELinux without verified boot is inactive (an OS-level attacker can remove the policy)');
  const sec = L.capstone(C.tara.rows, new Set(['secoc', 'vsoc'])); ok(sec.depthFails.includes('TS02'), 'Capstone: TS02 resting on SecOC alone fails the depth rule (no gateway at the boundary)');
}
// A5/A6 simulators
ok(L.stackTrace('api').stopAt === -1 && L.stackTrace('noperm').stopAt === 2 && L.stackTrace('write').stopAt === 2 && L.stackTrace('direct').stopAt === 3, 'Stack tracer: permission and read-only checks stop at Car Service; direct VHAL has no handle');
{ const allOn = Object.fromEntries(Object.keys(L.KERNEL_LAYERS).map((k) => [k, true]));
  ok(L.kernelLadder({}, false).open === 6 && L.kernelLadder(allOn, false).open === 0 && L.kernelLadder(allOn, true).open === 1 && L.kernelLadder(allOn, true).rows.find((r) => r.id === 'locate').open, 'Kernel layers: none on → 6 open; all on → 0; an address leak reopens only the KASLR step'); }
ok(L.udsCompare('fleet27', 'extract').scope === 'fleet' && L.udsCompare('cert29', 'extract').scope === 'none' && !L.udsCompare('fleet27', 'leak').revocable && L.udsCompare('cert29', 'leak').revocable, 'UDS: a fleet-wide 0x27 secret exposes the fleet; 0x29 exposes no vehicle and is revocable');
{ const none = { segmented: false, auth29: false, hotspotIsolated: false, tls: false }, good = { segmented: true, auth29: true, hotspotIsolated: true, tls: true };
  ok(L.doipReach('ivi', none, true).protectedServices && L.doipReach('hotspot', none, true).protectedServices && !L.doipReach('ivi', good, true).protectedServices && L.doipReach('obd', good, true).protectedServices && !L.doipReach('obd', good, false).protectedServices, 'DoIP: flat network lets head unit and hotspot unlock; segmentation + 0x29 leaves only the certified tester');
  ok(L.doipReach('ivi', { ...none, tls: true }, true).protectedServices, 'DoIP: TLS alone does not decide who may connect'); }
ok(L.keyPlace('unlock', 'strongbox', 'rsa4096').fit === 'unsupported' && L.keyPlace('unlock', 'strongbox', 'ecp256').fit === 'good' && L.keyPlace('telemetry', 'strongbox', 'ecp256').fit === 'poor' && L.keyPlace('telemetry', 'tee', 'ecp256').fit === 'good' && L.keyPlace('tls', 'software', 'ecp256').fit === 'poor', 'Keys: StrongBox subset excludes RSA 4096; high-rate key fits the TEE, not StrongBox; software keys are poor');
ok(L.vexValid({ status: 'not_affected' }).length === 1 && L.vexValid({ status: 'affected' }).length === 1 && L.vexValid({ status: 'affected', justification: 'component_not_present', action: 'x' }).length === 1 && L.vexValid({ status: 'fixed' }).length === 0, 'VEX: not_affected needs justification/impact, affected needs action, justification only on not_affected');
ok(L.vexJudge('zip-media', { status: 'not_affected', justification: 'vulnerable_code_not_present' }).ok && !L.vexJudge('img-usb', { status: 'not_affected', justification: 'component_not_present' }).ok && L.vexJudge('img-usb', { status: 'affected', action: 'x' }).ok, 'VEX: cases judged against their facts');
{ const all = Object.fromEntries(L.SUMS_ITEMS.map(([k]) => [k, true]));
  ok(L.sumsCheck('brake', {}).missing.length === 8 && L.sumsCheck('brake', all).ready && L.sumsCheck('media', all).extra.includes('safeexec') && !L.sumsCheck('feature', { ...all, rxswin: false }).ready, 'SUMS: brake update needs all 8 checks; a new function needs the RXSWIN update'); }
ok(!L.fbeAccess('booted', 'ce', 'driver', 'driver').readable && L.fbeAccess('booted', 'de', 'driver', 'driver').readable && L.fbeAccess('unlocked', 'ce', 'driver', 'driver').readable && !L.fbeAccess('unlocked', 'de', 'passenger', 'driver').readable && !L.fbeAccess('rebooted', 'ce', 'driver', 'driver').readable, 'FBE: CE only after unlock, DE from boot, never another user\'s files');
console.log(`\nSUMMARY widget logic: ${n - fails}/${n} passed, failing=${fails}`);
process.exit(fails ? 1 : 0);
