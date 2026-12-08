/* Simulators for lessons 15-21. */
(function (AL) {
  const el = AL.el, L = AL.logic, W = AL.widgets;
  const box = (host, title) => { const w = el('div', { class: 'widget', role: 'group', 'aria-label': title }, el('div', { class: 'wtitle' }, title)); host.appendChild(w); return w; };
  const fmtTime = (s) => s < 120 ? `${s.toFixed(1)} s` : s < 7200 ? `${(s / 60).toFixed(1)} min` : s < 172800 ? `${(s / 3600).toFixed(1)} h` : s < 63072000 ? `${(s / 86400).toFixed(1)} days` : `${(s / 31557600).toFixed(1)} years`;
  AL.fmtTime = fmtTime;

  // L15: users and data left behind
  W.userData = (host) => {
    const w = box(host, 'Profiles and the data they leave behind');
    let action = 'switch-user'; const out = el('div', { class: 'readout big', 'aria-live': 'polite' });
    w.appendChild(el('p', { class: 'note' }, 'Head unit with three profiles: Driver (admin), Passenger, Guest. Each has its own storage, encrypted with keys tied to that user.'));
    w.appendChild(AL.select('Event', [['switch-user', 'Driver switches to the Passenger profile'], ['guest-exit', 'A guest session ends'], ['remove-user', 'Passenger profile is removed'], ['factory-reset', 'Car returned at end of rental: factory reset']], action, (v) => { action = v; draw(); }));
    w.appendChild(out);
    function draw() { const r = L.userAction(action); out.innerHTML = `<b>Deleted:</b> ${r.gone.length ? r.gone.join('; ') : 'nothing'}<br><b>Stays:</b> ${r.stays.join('; ')}<br>${r.note}`; out.dataset.gone = r.gone.length; }
    draw();
    w.appendChild(el('div', { class: 'wtitle', style: 'margin-top:14px' }, 'When can a file be read?'));
    let state = 'booted', cls = 'ce', owner = 'driver', current = 'driver'; const out2 = el('div', { class: 'readout big', 'aria-live': 'polite' });
    w.appendChild(AL.select('Moment', [['booted', 'Just after start-up, before anyone unlocks'], ['unlocked', 'After the signed-in user has unlocked'], ['rebooted', 'After a reboot, before anyone unlocks again']], state, (v) => { state = v; draw2(); }));
    w.appendChild(AL.select('Signed-in user', [['driver', 'Driver'], ['passenger', 'Passenger']], current, (v) => { current = v; draw2(); }));
    w.appendChild(AL.select('File', [['ce', 'CE storage: recent destinations'], ['de', 'DE storage: alarm and language settings']], cls, (v) => { cls = v; draw2(); }));
    w.appendChild(AL.select('File belongs to', [['driver', 'Driver'], ['passenger', 'Passenger']], owner, (v) => { owner = v; draw2(); }));
    w.appendChild(out2);
    function draw2() { const r = L.fbeAccess(state, cls, owner, current); out2.innerHTML = `${r.readable ? '<span class="good verdict">Readable.</span>' : '<span class="bad verdict">Not readable.</span>'} ${r.why}`; out2.dataset.readable = r.readable ? 1 : 0; }
    draw2();
  };

  // L16: diagnostic access
  W.diagGate = (host) => {
    const w = box(host, 'Diagnostic access: how long does guessing take?');
    let bits = 16, tryMs = 20, free = 3, delay = 10; const out = el('div', { class: 'readout big', 'aria-live': 'polite' });
    w.appendChild(AL.slider('Key length (bits) for SecurityAccess 0x27', 8, 64, 8, bits, (v) => { bits = v; draw(); }));
    w.appendChild(AL.slider('Time per attempt (ms)', 5, 100, 5, tryMs, (v) => { tryMs = v; draw(); }));
    w.appendChild(AL.slider('Failed attempts allowed before a delay', 1, 10, 1, free, (v) => { free = v; draw(); }));
    w.appendChild(AL.slider('Delay after that many failures (s)', 0, 600, 10, delay, (v) => { delay = v; draw(); }));
    w.appendChild(out);
    function draw() { const r = L.seedKeyTime(bits, tryMs, free, delay); out.innerHTML = `Expected guesses: ${r.expected.toLocaleString('en-US')} · expected time: <b>${fmtTime(r.seconds)}</b>. <br>This assumes the key cannot be computed from the seed. If the seed-to-key algorithm is a shared secret that leaks from one ECU (or one tool), every vehicle with that algorithm falls at once, whatever the key length. Certificate-based Authentication (0x29) avoids that shared secret.`; out.dataset.seconds = r.seconds; }
    draw();
  };

  // L17: attack-surface map
  W.surfaceMap = (host) => {
    const w = box(host, 'Attack-surface map of the Aurora head unit');
    const st = {}; L.IFACES.forEach((f) => (st[f.id] = { on: true, exposed: f.id === 'bt' || f.id === 'wifi', sandboxed: false }));
    const tbl = el('table', { class: 'tbl' }); const tw = el('div', { class: 'tablewrap' }, tbl); const out = el('div', { class: 'readout big', 'aria-live': 'polite' });
    w.appendChild(tw); w.appendChild(out);
    const base = L.surfaceScore(st).score;
    function draw() {
      tbl.innerHTML = '<tr><th>Interface</th><th>Customer feature</th><th>On</th><th>Always discoverable / listening without authentication</th><th>Parsing isolated, least privilege</th></tr>';
      L.IFACES.forEach((f) => { const tr = el('tr', {}, el('td', {}, f.name), el('td', {}, f.feature)); ['on', 'exposed', 'sandboxed'].forEach((k) => { const c = el('input', { type: 'checkbox', checked: st[f.id][k], 'aria-label': `${f.name}: ${k}` }); c.addEventListener('change', () => { st[f.id][k] = c.checked; draw(); }); tr.appendChild(el('td', {}, c)); }); tbl.appendChild(tr); });
      const r = L.surfaceScore(st); out.innerHTML = `Exposure score <b>${r.score}</b> (start: ${base}) with <b>${r.features} of ${L.IFACES.length}</b> features still on. Lower the score without switching features off: that is the goal.`; out.dataset.score = r.score; out.dataset.features = r.features;
    }
    draw();
  };

  // L18: CAN gateway allowlist with a replayed trace
  W.canGateway = (host) => {
    const w = box(host, 'Gateway allowlist editor (head unit → vehicle)');
    const trace = L.demoTrace(); const ids = [0x3c2, 0x2f1, 0x0a5, 0x1a0]; const names = { 0x3c2: 'climate request', 0x2f1: 'door lock request', 0x0a5: 'brake-domain message', 0x1a0: 'engine torque message' };
    const rules = { allow: new Set(ids), rate: 0 }; const out = el('div', { class: 'readout big', 'aria-live': 'polite' });
    w.appendChild(el('p', { class: 'note' }, 'Replayed trace: 20 climate requests, 4 door-lock requests from the user, then an attack: 30 forged brake-domain frames and a flood of 30 door-lock frames.'));
    const grid = el('div', { class: 'wgrid' }); ids.forEach((id) => grid.appendChild(AL.check(`allow 0x${id.toString(16).toUpperCase().padStart(3, '0')} (${names[id]})`, true, (v) => { v ? rules.allow.add(id) : rules.allow.delete(id); draw(); })));
    w.appendChild(grid); w.appendChild(AL.slider('Rate limit per ID (frames per second, 0 = none)', 0, 10, 1, 0, (v) => { rules.rate = v; draw(); })); w.appendChild(out);
    function draw() { const r = L.gatewayRun(rules, trace); out.innerHTML = `Legitimate: <span class="good">${r.passLegit} passed</span>, <span class="${r.blockLegit ? 'bad' : ''}">${r.blockLegit} blocked</span> · Attack: <span class="${r.passAttack ? 'bad' : 'good'}">${r.passAttack} passed</span>, ${r.blockAttack} blocked`; Object.assign(out.dataset, { passLegit: r.passLegit, blockLegit: r.blockLegit, passAttack: r.passAttack }); }
    draw();
  };

  // L19: SecOC frame builder
  W.secocBuilder = (host) => {
    const w = box(host, 'SecOC frame builder');
    let mac = 24, fv = 8, pay = 4, fps = 100, fd = false; const out = el('div', { class: 'readout big', 'aria-live': 'polite' }); const frame = el('div', { class: 'flow' });
    w.appendChild(AL.slider('Truncated MAC length (bits)', 8, 128, 8, mac, (v) => { mac = v; draw(); }));
    w.appendChild(AL.slider('Freshness value bits sent in the frame', 0, 32, 4, fv, (v) => { fv = v; draw(); }));
    w.appendChild(AL.slider('Signal payload (bytes)', 1, 60, 1, pay, (v) => { pay = v; draw(); }));
    w.appendChild(AL.slider('Attacker forgery attempts per second', 10, 2000, 10, fps, (v) => { fps = v; draw(); }));
    w.appendChild(AL.check('CAN FD (64-byte frames) instead of classic CAN (8 bytes)', false, (v) => { fd = v; draw(); }));
    const rx = { lastFv: 41 }; const replay = el('div', { class: 'readout' });
    const rb = el('button', { class: 'btn small' }, 'Replay yesterday\'s valid frame (freshness value 37)');
    const fb = el('button', { class: 'btn small' }, 'Send the next genuine frame (freshness value 42)');
    rb.addEventListener('click', () => { const r = L.secocAccept(rx, { fv: 37, macOk: true }); replay.textContent = (r.ok ? 'Accepted: ' : 'Rejected: ') + r.why; replay.dataset.ok = r.ok; });
    fb.addEventListener('click', () => { const r = L.secocAccept(rx, { fv: 42, macOk: true }); replay.textContent = (r.ok ? 'Accepted: ' : 'Rejected: ') + r.why; replay.dataset.ok = r.ok; if (r.ok) rx.lastFv = 42; });
    w.appendChild(frame); w.appendChild(out); w.appendChild(el('div', { class: 'btnrow' }, rb, fb)); w.appendChild(replay);
    function draw() {
      const r = L.secoc(mac, fv, pay, fps, fd); frame.innerHTML = '';
      frame.appendChild(el('div', { class: 'node' }, `payload ${pay} B`)); frame.appendChild(el('div', { class: 'node' }, `freshness ${fv} bit`)); frame.appendChild(el('div', { class: 'node' }, `MAC ${mac} bit`)); frame.appendChild(el('div', { class: 'node ' + (r.fits ? 'safe' : 'hot') }, `${pay + r.overheadBytes} of ${r.cap} B ${r.fits ? 'fits' : 'does not fit'}`));
      out.innerHTML = `Chance one forged frame passes: 2<sup>-${mac}</sup> = ${r.pForge.toExponential(2)} · expected time to one success at ${fps}/s: <b>${fmtTime(r.secondsToForge)}</b> · security overhead ${r.overheadBytes} B (${r.overheadPct.toFixed(0)}% of the frame).`;
      Object.assign(out.dataset, { fits: r.fits, seconds: r.secondsToForge });
    }
    draw();
  };

  // L20: domain separation
  W.domainSep = (host) => {
    const w = box(host, 'Hypervisor domain separation: channels between virtual machines');
    const cfg = {}; L.CHANNELS.forEach((c) => (cfg[c.id] = { enabled: true, validated: false, readonly: false }));
    const tbl = el('table', { class: 'tbl' }); const out = el('div', { class: 'readout big', 'aria-live': 'polite' });
    w.appendChild(el('div', { class: 'flow' }, el('div', { class: 'node hot' }, 'Android VM (IVI, apps)'), el('span', { class: 'arrow' }, '⇄ channels ⇄'), el('div', { class: 'node safe' }, 'Cluster VM (speed, warning lights, camera)'), el('span', { class: 'arrow' }, 'on'), el('div', { class: 'node' }, 'Hypervisor')));
    w.appendChild(el('div', { class: 'tablewrap' }, tbl)); w.appendChild(out);
    function draw() {
      tbl.innerHTML = '<tr><th>Channel</th><th>Enabled</th><th>Receiver validates every message (fixed sizes, bounds)</th><th>One-way, no commands back</th></tr>';
      L.CHANNELS.forEach((c) => { const tr = el('tr', {}, el('td', {}, c.name)); ['enabled', 'validated', 'readonly'].forEach((k) => { const b = el('input', { type: 'checkbox', checked: cfg[c.id][k], 'aria-label': `${c.name}: ${k}` }); b.addEventListener('change', () => { cfg[c.id][k] = b.checked; draw(); }); tr.appendChild(el('td', {}, b)); }); tbl.appendChild(tr); });
      const r = L.domainPaths(cfg); out.innerHTML = r.risky.length ? `<span class="bad verdict">${r.risky.length} risky path(s) into the cluster VM:</span> ${r.risky.join('; ')}.` : `<span class="good verdict">No unvalidated path into the cluster VM</span>, with ${r.features} channel(s) still providing features.`; out.dataset.risky = r.risky.length;
    }
    draw();
  };

  // L21: Uptane simulator
  W.uptaneSim = (host) => {
    const w = box(host, 'Uptane simulator: attacks against the update system');
    const d = { versionCheck: false, timestampExpiry: false, directorPerVehicle: false, bothRepos: false, threshold: false };
    const labels = { versionCheck: 'ECUs reject versions lower than installed', timestampExpiry: 'Short-lived Timestamp metadata', directorPerVehicle: 'Director signs the exact image set per vehicle', bothRepos: 'ECUs require agreement of Director and Image repositories', threshold: 'Image repository Root and Targets keys kept offline, with k-of-n threshold signatures (our design choice)' };
    let ecu = 'full';
    w.appendChild(el('p', { class: 'muted' }, 'Topology: Director repository and Image repository → primary ECU (the head unit downloads and checks all metadata) → secondary ECUs (for example a brake controller), which check what they can themselves.'));
    const sel = el('select', { 'aria-label': 'ECU under attack' }, el('option', { value: 'full' }, 'Primary ECU, or a secondary doing full verification'), el('option', { value: 'partial' }, 'Secondary doing partial verification (Director Targets only)'));
    sel.addEventListener('change', () => { ecu = sel.value; draw(); });
    w.appendChild(el('label', {}, 'ECU under attack: ', sel));
    const grid = el('div', { class: 'wgrid' }); Object.keys(d).forEach((k) => grid.appendChild(AL.check(labels[k], false, (v) => { d[k] = v; draw(); })));
    const tbl = el('table', { class: 'tbl' }); w.appendChild(grid); w.appendChild(el('div', { class: 'tablewrap' }, tbl));
    function draw() { tbl.innerHTML = '<tr><th>Attack</th><th>Result</th></tr>'; let ok = 0; Object.entries(L.UPTANE_ATTACKS).forEach(([k, t]) => { const r = L.uptaneStops(k, d, ecu); const won = r.startsWith('succeeds'); if (!won) ok++; tbl.appendChild(el('tr', { 'data-attack': k }, el('td', {}, t), el('td', { class: won ? 'bad' : 'good' }, r))); }); tbl.dataset.stopped = ok; }
    draw();
  };
})(window.AL);
