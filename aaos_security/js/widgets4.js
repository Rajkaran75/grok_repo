/* Simulators for lessons 22-28. */
(function (AL) {
  const el = AL.el, L = AL.logic, W = AL.widgets;
  const box = (host, title) => { const w = el('div', { class: 'widget', role: 'group', 'aria-label': title }, el('div', { class: 'wtitle' }, title)); host.appendChild(w); return w; };

  // L22: CI policy gate
  W.ciGate = (host) => {
    const w = box(host, 'CI security gate: minutes added vs defects that escape to a release');
    const on = {}; const out = el('div', { class: 'readout big', 'aria-live': 'polite' }); const grid = el('div', { class: 'wgrid' });
    L.CI_CHECKS.forEach((c) => grid.appendChild(AL.check(`${c.name} (+${c.minutes} min)`, false, (v) => { on[c.id] = v; draw(); })));
    w.appendChild(el('p', { class: 'note' }, 'One sprint seeded with 14 defects: 4 known-vulnerable libraries, 2 policy mistakes, 3 manifest mistakes, 5 memory bugs. Minutes are illustrative.'));
    w.appendChild(grid); w.appendChild(out);
    function draw() { const r = L.ciRun(on); out.innerHTML = `Pipeline time added: <b>${r.minutes} min</b> · defects escaping to the release: <b class="${r.escaped ? 'bad' : 'good'}">${r.escaped}</b>`; out.dataset.escaped = r.escaped; out.dataset.minutes = r.minutes; }
    draw();
  };

  // L23: privacy data-flow mapper
  W.dataFlowMapper = (host) => {
    const w = box(host, 'Privacy data-flow mapper');
    const flows = [
      { data: 'Precise location trail', dest: 'OEM cloud', purpose: 'traffic service', consent: false, minimised: false, sensitive: true },
      { data: 'Voice recordings', dest: 'Voice assistant vendor', purpose: 'speech recognition', consent: true, minimised: false, sensitive: true },
      { data: 'Contacts', dest: 'on-device', purpose: 'hands-free calling', consent: true, minimised: true, sensitive: true },
      { data: 'Vehicle speed', dest: 'Insurance app', purpose: '', consent: false, minimised: false, sensitive: true },
      { data: 'Fault codes', dest: 'OEM cloud', purpose: 'warranty diagnostics', consent: false, minimised: true, sensitive: false },
    ];
    const tbl = el('table', { class: 'tbl' }); const out = el('div', { class: 'readout', 'aria-live': 'polite' });
    w.appendChild(el('div', { class: 'tablewrap' }, tbl)); w.appendChild(out);
    function draw() {
      tbl.innerHTML = '<tr><th>Data</th><th>Goes to</th><th>Purpose stated</th><th>Consent recorded</th><th>Minimised</th></tr>';
      flows.forEach((f) => { const tr = el('tr', {}, el('td', {}, f.data), el('td', {}, f.dest)); const p = el('input', { type: 'checkbox', checked: !!f.purpose, 'aria-label': `${f.data}: purpose stated` }); p.addEventListener('change', () => { f.purpose = p.checked ? (f._p || 'stated purpose') : ''; if (p.checked && !f._p) f._p = 'stated purpose'; draw(); }); tr.appendChild(el('td', {}, p, ' ', f.purpose || '')); ['consent', 'minimised'].forEach((k) => { const b = el('input', { type: 'checkbox', checked: f[k], 'aria-label': `${f.data}: ${k}` }); b.addEventListener('change', () => { f[k] = b.checked; draw(); }); tr.appendChild(el('td', {}, b)); }); tbl.appendChild(tr); });
      const iss = L.privacyIssues(flows); out.innerHTML = iss.length ? `<b class="bad">${iss.length} issue(s):</b><ul>${iss.map((i) => `<li>${AL.esc(i)}</li>`).join('')}</ul>` : '<b class="good">No issues: every flow has a purpose, sensitive flows that leave the car have consent recorded, and off-board flows are minimised.</b>'; out.dataset.issues = iss.length;
    }
    draw();
  };

  // L24: CVSS calculator + patch plan
  W.cvssCalc = (host) => {
    const w = box(host, 'CVSS v3.1 base-score calculator');
    const v = { AV: 'A', AC: 'L', PR: 'N', UI: 'N', S: 'U', C: 'H', I: 'H', A: 'H' };
    const opts = { AV: [['N', 'Network'], ['A', 'Adjacent (e.g. Bluetooth range)'], ['L', 'Local'], ['P', 'Physical']], AC: [['L', 'Low'], ['H', 'High']], PR: [['N', 'None'], ['L', 'Low'], ['H', 'High']], UI: [['N', 'None'], ['R', 'Required']], S: [['U', 'Unchanged'], ['C', 'Changed']], C: [['H', 'High'], ['L', 'Low'], ['N', 'None']], I: [['H', 'High'], ['L', 'Low'], ['N', 'None']], A: [['H', 'High'], ['L', 'Low'], ['N', 'None']] };
    const names = { AV: 'Attack vector', AC: 'Attack complexity', PR: 'Privileges required', UI: 'User interaction', S: 'Scope', C: 'Confidentiality', I: 'Integrity', A: 'Availability' };
    const grid = el('div', { class: 'wgrid' }); Object.keys(v).forEach((k) => grid.appendChild(AL.select(names[k], opts[k], v[k], (x) => { v[k] = x; draw(); })));
    const out = el('div', { class: 'readout big', 'aria-live': 'polite' }); w.appendChild(grid); w.appendChild(out);
    function draw() { const s = L.cvss31(v); const vec = 'CVSS:3.1/' + Object.entries(v).map(([k, x]) => `${k}:${x}`).join('/'); out.innerHTML = `<code>${vec}</code><br>Base score <b>${s.toFixed(1)}</b> (${L.cvssSeverity(s)}). CVSS rates the vulnerability in general; your TARA still decides the vehicle risk (for example, is the vulnerable code even reachable on the head unit?).`; out.dataset.score = s; }
    draw();
  };

  // L25: IDS threshold / ROC
  W.idsRoc = (host) => {
    const w = box(host, 'Intrusion detection on CAN message timing');
    let k = 3, sd = 0.4, shift = 1.5, rate = 36000, fleet = 100000; const out = el('div', { class: 'readout big', 'aria-live': 'polite' }); const cv = el('canvas', { class: 'wcanvas', width: 640, height: 240, 'aria-label': 'Detection rate against false-alarm rate (ROC curve)', role: 'img' });
    w.appendChild(AL.slider('Alarm threshold (multiples of normal jitter)', 1, 6, 0.1, k, (x) => { k = x; draw(); }, (x) => x.toFixed(1) + 'σ'));
    w.appendChild(AL.slider('Timing shift caused by injected frames (ms)', 0.2, 3, 0.1, shift, (x) => { shift = x; draw(); }, (x) => x.toFixed(1) + ' ms'));
    w.appendChild(AL.slider('Fleet size (vehicles)', 1000, 1000000, 1000, fleet, (x) => { fleet = x; draw(); }, (x) => x.toLocaleString('en-US')));
    let block = false;
    const mode = el('select', { 'aria-label': 'What the IDS does on an alarm' }, el('option', { value: 'monitor' }, 'Monitor only: report to the VSOC'), el('option', { value: 'block' }, 'Block: drop the frame that raised the alarm'));
    mode.addEventListener('change', () => { block = mode.value === 'block'; draw(); });
    w.appendChild(el('label', {}, 'On an alarm: ', mode));
    w.appendChild(el('p', { class: 'note' }, 'Model: one periodic message, nominal period with normal jitter σ = 0.4 ms, 36 000 messages per vehicle-hour. Alarms are raised per message.'));
    w.appendChild(cv); w.appendChild(out);
    function draw() {
      const r = L.idsRates(k, sd, shift, rate, fleet);
      out.innerHTML = `Detection rate per injected message: <b>${(100 * r.tpr).toFixed(1)}%</b> · false-alarm rate per normal message: <b>${r.fpr.toExponential(2)}</b> · alerts reaching the VSOC per day: <b class="${r.alertsPerDay > 1000 ? 'bad' : ''}">${Math.round(r.alertsPerDay).toLocaleString('en-US')}</b>`;
      const drop = block ? r.droppedPerHour : 0;
      out.innerHTML += `<br>What the customer sees: <b class="${drop >= 1 ? 'bad' : ''}">${block ? drop.toFixed(drop < 10 ? 2 : 0) + ' legitimate frames dropped per car per driving hour' : 'nothing (monitor mode never blocks traffic)'}</b>${block && drop >= 1 ? ': each one can be a warning light, a stutter or a feature that stops, and a service visit' : ''}`;
      out.dataset.alerts = r.alertsPerDay; out.dataset.tpr = r.tpr; out.dataset.dropped = drop;
      const c = cv.getContext('2d'); if (!c) return; const css = getComputedStyle(document.documentElement); c.clearRect(0, 0, 640, 240); c.strokeStyle = css.getPropertyValue('--muted'); c.strokeRect(40, 10, 580, 200);
      c.fillStyle = css.getPropertyValue('--fg'); c.font = '13px system-ui'; c.fillText('false alarms (log scale) →', 420, 232); c.fillText('detection ↑', 44, 26);
      c.strokeStyle = css.getPropertyValue('--accent'); c.lineWidth = 2; c.beginPath();
      for (let kk = 6; kk >= 0.5; kk -= 0.05) { const q = L.idsRates(kk, sd, shift, rate, fleet); const x = 40 + 580 * Math.min(1, Math.max(0, (Math.log10(Math.max(q.fpr, 1e-9)) + 9) / 9)); const y = 210 - 200 * q.tpr; kk === 6 ? c.moveTo(x, y) : c.lineTo(x, y); } c.stroke();
      const x0 = 40 + 580 * Math.min(1, Math.max(0, (Math.log10(Math.max(r.fpr, 1e-9)) + 9) / 9)); c.fillStyle = css.getPropertyValue('--bad'); c.beginPath(); c.arc(x0, 210 - 200 * r.tpr, 6, 0, 7); c.fill();
    }
    draw();
  };

  // L26: friction budget + fail modes
  W.frictionSlider = (host) => {
    const w = box(host, 'Security vs friction: spend a budget');
    const on = {}; const budget = { bootMs: 250, latencyMs: 5, prompts: 2 }; const out = el('div', { class: 'readout big', 'aria-live': 'polite' }); const bars = el('div', { class: 'bars' });
    const grid = el('div', { class: 'wgrid' }); L.FRICTION.forEach((c) => grid.appendChild(AL.check(c.name, false, (v) => { on[c.id] = v; draw(); })));
    w.appendChild(grid);
    w.appendChild(AL.slider('Boot-time budget (ms added)', 0, 500, 10, budget.bootMs, (v) => { budget.bootMs = v; draw(); }));
    w.appendChild(AL.slider('Extra prompts per week the UX team accepts', 0, 10, 1, budget.prompts, (v) => { budget.prompts = v; draw(); }));
    w.appendChild(bars); w.appendChild(out);
    const fm = el('div', { class: 'readout', 'aria-live': 'polite' });
    w.appendChild(el('h3', { class: 'wsub' }, 'When a check fails: what happens to the rear-view camera?'));
    w.appendChild(AL.select('Failure behaviour', [['fail-closed-all', 'Stop everything (fail closed, whole unit)'], ['degrade', 'Isolate the failing part, keep safety functions (safe degradation)'], ['fail-open', 'Ignore the failure (fail open)']], 'fail-closed-all', (v) => { const r = L.failMode(v, 'ivi'); fm.innerHTML = `Camera: <b class="${r.camera ? 'good' : 'bad'}">${r.camera ? 'works' : 'lost'}</b> · infotainment: ${r.ivi ? 'works' : 'stopped'}. ${r.note}`; fm.dataset.camera = r.camera; }));
    w.appendChild(fm); fm.innerHTML = 'Camera: <b class="bad">lost</b> · infotainment: stopped. Everything stops: secure but the camera is lost (a safety and regulatory problem).';
    function draw() {
      const r = L.friction(on, budget); bars.innerHTML = '';
      bars.appendChild(AL.bar('Security benefit', r.benefit / 23, String(r.benefit), 'good'));
      bars.appendChild(AL.bar('Boot time added', r.bootMs / 500, r.bootMs + ' ms', r.bootMs > budget.bootMs ? 'bad' : ''));
      bars.appendChild(AL.bar('Prompts per week', r.prompts / 10, String(r.prompts), r.prompts > budget.prompts ? 'bad' : ''));
      out.innerHTML = r.over.length ? '<span class="bad verdict">Over budget:</span> ' + r.over.join('; ') : '<span class="good verdict">Within budget.</span> Benefit ' + r.benefit + '.'; out.dataset.benefit = r.benefit; out.dataset.over = r.over.length;
    }
    draw();
  };

  // L27: R155 CSMS process map
  W.complianceMap = (host) => {
    const w = box(host, 'UN R155 CSMS processes mapped to this course');
    const items = [
      ['7.2.2.2 (a)', 'managing cyber security in the organisation', ['tara', 'regulations']],
      ['7.2.2.2 (b)', 'identifying risks to vehicle types, considering the Annex 5 threats', ['tara']],
      ['7.2.2.2 (c)', 'assessing, categorising and treating identified risks', ['tara', 'capstone']],
      ['7.2.2.2 (d)', 'verifying that identified risks are appropriately managed', ['capstone']],
      ['7.2.2.2 (e)', 'testing the cyber security of a vehicle type', ['supply-sdl']],
      ['7.2.2.2 (f)', 'keeping the risk assessment current', ['vuln-mgmt', 'tara']],
      ['7.2.2.2 (g)', 'monitoring, detecting and responding to attacks, threats and vulnerabilities', ['ids-vsoc', 'vuln-mgmt']],
      ['7.2.2.2 (h)', 'providing data to support analysis of attempted or successful attacks', ['ids-vsoc']],
    ];
    const tbl = el('table', { class: 'tbl' }); const out = el('div', { class: 'readout' }); const evidence = {};
    w.appendChild(el('p', { class: 'note' }, 'Paraphrased from paragraph 7.2.2.2 of UN R155 (EUR-Lex consolidated text). Tick the items your organisation can show evidence for.'));
    w.appendChild(el('div', { class: 'tablewrap' }, tbl)); w.appendChild(out);
    tbl.innerHTML = '<tr><th>R155</th><th>Process the CSMS must have (paraphrase)</th><th>Where this course teaches it</th><th>Evidence ready</th></tr>';
    items.forEach(([id, txt, ls]) => { const b = el('input', { type: 'checkbox', 'aria-label': 'Evidence ready for ' + id }); b.addEventListener('change', () => { evidence[id] = b.checked; draw(); }); tbl.appendChild(el('tr', {}, el('td', {}, id), el('td', {}, txt), el('td', {}, ...ls.map((l) => el('a', { href: '#/lesson/' + l, class: 'chip' }, l))), el('td', {}, b))); });
    function draw() { const n = Object.values(evidence).filter(Boolean).length; out.innerHTML = n === items.length ? '<b class="good">All seven process areas have evidence.</b> That is what an approval authority assesses before it issues a Certificate of Compliance for the CSMS.' : `<b>${n} of ${items.length}</b> process areas have evidence.`; out.dataset.n = n; }
    draw();
  };

  // L28: capstone board
  W.capstoneBoard = (host) => {
    const w = box(host, 'Capstone: secure the Aurora IVI with defence in depth and measured friction');
    const BUDGET = 10;
    const chosen = new Set(); const grid = el('div', { class: 'wgrid' }); const tbl = el('table', { class: 'tbl' }); const out = el('div', { class: 'readout big', 'aria-live': 'polite', role: 'group', 'aria-label': 'Capstone result' });
    const title = Object.fromEntries(AL.TARA.rows.map((t) => [t.id, t.title]));
    Object.entries(L.CAP_CONTROLS).forEach(([id, c]) => grid.appendChild(AL.check(`${c.name} (friction ${c.cost}${c.needs.length ? '; needs ' + c.needs.map((n) => L.CAP_CONTROLS[n].name.split(' ').slice(0, 2).join(' ')).join(', ') : ''})`, false, (v) => { v ? chosen.add(id) : chosen.delete(id); draw(); })));
    w.appendChild(el('p', { class: 'note' }, `Goal: (1) every threat scenario at risk 2 or lower; (2) every control's dependencies present, or it does not count; (3) scenarios marked "depth" treated by at least two working controls, and safety scenarios by one at the safety boundary (gateway, hypervisor, update verifier); (4) total friction ${BUDGET} or less. Turning everything on costs 11. Costs and steps are illustrative.`));
    w.appendChild(grid); w.appendChild(out); w.appendChild(el('div', { class: 'tablewrap' }, tbl));
    function draw() {
      const r = L.capstone(AL.TARA.rows, chosen);
      tbl.innerHTML = '<tr><th>Threat scenario</th><th>Risk before</th><th>Risk after</th><th>Depth rule</th><th>Treated by (working controls)</th></tr>';
      r.rows.forEach((x) => tbl.appendChild(el('tr', { 'data-ts': x.id },
        el('td', {}, el('a', { href: '#/tara' }, x.id), ' ', title[x.id] || ''),
        el('td', {}, String(x.before)), el('td', { class: x.after > 2 ? 'bad' : 'good' }, String(x.after)),
        el('td', { class: x.rule ? (x.depthOk ? 'good' : 'bad') : '' }, x.rule ? `${x.depthOk ? 'met' : 'not met'}: ≥${x.rule.min} controls${x.rule.boundary ? ', incl. ' + L.CAP_CONTROLS[x.rule.boundary].name : ''}` : '—'),
        el('td', {}, x.by.map((id) => L.CAP_CONTROLS[id].name).join('; ') || '—'))));
      const okRisk = r.maxAfter <= 2, okDepth = r.depthFails.length === 0, okCost = r.cost <= BUDGET, okAll = r.meetsGoal && okCost;
      out.innerHTML = `Highest residual risk <b class="${okRisk ? 'good' : 'bad'}">${r.maxAfter}</b> · depth rule <b class="${okDepth ? 'good' : 'bad'}">${okDepth ? 'met' : 'not met for ' + r.depthFails.join(', ')}</b> · total friction <b class="${okCost ? 'good' : 'bad'}">${r.cost}</b> / ${BUDGET}`
        + (r.inactive.length ? `<br><span class="bad">Not working (dependency missing): ${r.inactive.map((id) => L.CAP_CONTROLS[id].name + ' needs ' + L.CAP_CONTROLS[id].needs.map((n) => L.CAP_CONTROLS[n].name).join(' and ')).join('; ')}</span>` : '')
        + `<br>${okAll ? '<span class="good verdict">Design meets the goal.</span>' : 'Keep going.'}`;
      out.dataset.max = r.maxAfter; out.dataset.cost = r.cost; out.dataset.goal = okAll ? '1' : '0';
    }
    draw();
  };
})(window.AL);
