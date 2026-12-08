/* Simulators added for findings A5 and A6: kernel layers (L11), key placement (L14), UDS 0x27 vs 0x29 and DoIP reach (L16),
   SBOM matches to VEX statements (L22), R156 checks before an update (L27). */
(function (AL) {
  const el = AL.el, L = AL.logic, W = AL.widgets;
  const box = (host, title) => { const w = el('div', { class: 'widget', role: 'group', 'aria-label': title }, el('div', { class: 'wtitle' }, title)); host.appendChild(w); return w; };
  const yes = (b, t, f) => `<span class="${b ? 'good' : 'bad'} verdict">${b ? t : f}</span>`;

  // L11
  W.kernelLadder = (host) => {
    const w = box(host, 'Kernel defence layers: one driver bug, step by step');
    const on = {}; let leak = false; const out = el('div', { class: 'readout big', 'aria-live': 'polite' });
    w.appendChild(el('p', { class: 'note' }, 'An app has found a bug in a kernel driver that lets it write past the end of a buffer. Turning that into control of the kernel needs every step below. Switch layers on and see which steps still stand open.'));
    const grid = el('div', { class: 'checks' }); w.appendChild(grid);
    for (const [k, label] of Object.entries(L.KERNEL_LAYERS)) grid.appendChild(AL.check(label, false, (v) => { on[k] = v; draw(); }));
    w.appendChild(AL.check('The attacker also has a second bug that reveals one kernel address', false, (v) => { leak = v; draw(); }));
    const list = el('ol', { class: 'steps' }); w.appendChild(list); w.appendChild(out);
    function draw() {
      const r = L.kernelLadder(on, leak); list.innerHTML = '';
      r.rows.forEach((x) => list.appendChild(el('li', { class: x.open ? 'hot' : 'safe' }, x.step + ': ', el('b', {}, x.open ? 'open' : 'stopped or made harder by ' + x.by.map((b) => L.KERNEL_LAYERS[b]).join(', ')))));
      out.innerHTML = r.open === 0 ? yes(true, 'Every step meets at least one layer.', '') + ' A real attacker would now need several more bugs, one per layer, which is the point of defence in depth.' : `${r.open} of ${r.rows.length} steps stand open. ` + (leak && on.kaslr ? 'KASLR only hides addresses; one leak of a kernel address undoes it.' : 'Each open step is one less bug the attacker needs.');
      out.dataset.open = r.open;
    }
    draw();
  };

  // L14
  W.keyPlacement = (host) => {
    const w = box(host, 'Where should this key live: TEE, StrongBox or app memory?');
    let use = 'unlock', place = 'tee', alg = 'ecp256'; const out = el('div', { class: 'readout big', 'aria-live': 'polite' });
    w.appendChild(AL.select('Key', Object.entries(L.KEY_USES).map(([k, v]) => [k, v.label]), use, (v) => { use = v; draw(); }));
    w.appendChild(AL.select('Algorithm', [['ecp256', 'ECDSA P-256'], ['rsa2048', 'RSA 2048'], ['rsa4096', 'RSA 4096'], ['aes256', 'AES-256'], ['hmacsha256', 'HMAC-SHA256']], alg, (v) => { alg = v; draw(); }));
    w.appendChild(AL.select('Kept in', [['tee', 'TEE (KeyMint)'], ['strongbox', 'StrongBox (separate secure chip)'], ['software', 'The app\'s own memory and files']], place, (v) => { place = v; draw(); }));
    w.appendChild(out);
    function draw() { const r = L.keyPlace(use, place, alg); const cls = r.fit === 'good' ? 'good' : r.fit === 'acceptable' ? 'warnc' : 'bad'; out.innerHTML = `<span class="${cls} verdict">Fit: ${r.fit}</span><br>${r.reasons.join('<br>')}`; out.dataset.fit = r.fit; }
    draw();
  };

  // L16
  W.udsAuth = (host) => {
    const w = box(host, 'SecurityAccess (0x27) or Authentication (0x29): what one leak costs');
    let method = 'fleet27', event = 'leak'; const out = el('div', { class: 'readout big', 'aria-live': 'polite' });
    w.appendChild(AL.select('Unlock method', [['fleet27', '0x27, one seed-to-key secret for the whole fleet'], ['ecu27', '0x27, a different key per ECU, fetched from the backend'], ['cert29', '0x29, certificates per tester']], method, (v) => { method = v; draw(); }));
    w.appendChild(AL.select('What happens', [['leak', 'A workshop tester\'s software and data are copied'], ['extract', 'Secrets are read out of one ECU on a bench'], ['insider', 'A technician misuses their access']], event, (v) => { event = v; draw(); }));
    w.appendChild(out);
    function draw() { const r = L.udsCompare(method, event); const lab = { fleet: 'the whole fleet', one: 'one ECU or one account', none: 'no vehicle' }[r.scope]; out.innerHTML = `<span class="${r.scope === 'fleet' ? 'bad' : 'good'} verdict">Exposed: ${lab}</span><br>${r.text}<br>Can access be withdrawn without reprogramming ECUs? <b>${r.revocable ? 'yes' : 'no'}</b>`; out.dataset.scope = r.scope; }
    draw();
  };
  W.doipReach = (host) => {
    const w = box(host, 'DoIP: who can find the gateway, and what do they get?');
    const cfg = { segmented: false, auth29: false, hotspotIsolated: false, tls: false }; let hasCert = true; const out = el('div', { class: 'readout', 'aria-live': 'polite' });
    w.appendChild(el('p', { class: 'note' }, 'The DoIP gateway announces itself and answers discovery requests, as the standard requires. Three parties try: a workshop tester at the diagnostic connector, a compromised head unit, and a phone on the car\'s Wi-Fi hotspot.'));
    const grid = el('div', { class: 'checks' }); w.appendChild(grid);
    [['segmented', 'DoIP reachable only from the diagnostic connector\'s network segment'], ['auth29', 'Authentication (0x29) required before any non-default session'], ['hotspotIsolated', 'Hotspot isolated from the car\'s internal network'], ['tls', 'TLS on the DoIP connection']].forEach(([k, t]) => grid.appendChild(AL.check(t, false, (v) => { cfg[k] = v; draw(); })));
    w.appendChild(AL.check('The workshop tester holds a valid certificate', true, (v) => { hasCert = v; draw(); }));
    const table = el('table', { class: 'mini' }); w.appendChild(table); w.appendChild(out);
    function draw() {
      const rows = [['obd', 'Workshop tester'], ['ivi', 'Compromised head unit'], ['hotspot', 'Phone on hotspot']].map(([k, n]) => [n, L.doipReach(k, cfg, hasCert)]);
      table.innerHTML = '<tr><th>Party</th><th>Finds gateway</th><th>Protected services</th></tr>' + rows.map(([n, r]) => `<tr><td>${n}</td><td>${r.discover ? 'yes' : 'no'}</td><td>${r.protectedServices ? 'unlocked' : 'refused'}</td></tr>`).join('');
      const bad = rows.slice(1).filter(([, r]) => r.protectedServices).length;
      out.innerHTML = (bad ? `<span class="bad verdict">${bad} untrusted part${bad > 1 ? 'ies' : 'y'} can unlock protected services.</span>` : '<span class="good verdict">Only the authorised tester unlocks protected services.</span>') + ' ' + rows[0][1].note;
      out.dataset.bad = bad;
    }
    draw();
  };

  // L22
  W.vexTriage = (host) => {
    const w = box(host, 'From SBOM matches to VEX statements');
    w.appendChild(el('p', { class: 'note' }, 'An advisory names a flaw in two libraries your SBOM lists. For each match, choose a status and, for "not affected", a justification. The checker applies the CISA minimum rules and compares your choice with the facts.'));
    let total = 0; const summary = el('div', { class: 'readout big', 'aria-live': 'polite' }); const state = {};
    for (const c of L.VEX_CASES) {
      const st = (state[c.id] = { status: 'under_investigation', justification: '', action: '' });
      const card = el('div', { class: 'card' }, el('b', {}, c.comp), el('p', { class: 'note' }, c.facts)); w.appendChild(card);
      card.appendChild(AL.select('Status', L.VEX_STATUS.map((s) => [s, s.replace(/_/g, ' ')]), st.status, (v) => { st.status = v; draw(); }));
      const JL = { component_not_present: 'component not present', vulnerable_code_not_present: 'vulnerable code not present', vulnerable_code_not_in_execute_path: 'code not on an execution path', vulnerable_code_cannot_be_controlled_by_adversary: 'attacker cannot control the code', inline_mitigations_already_exist: 'protections already in the product' };
      card.appendChild(AL.select('Justification', [['', '(none)'], ...L.VEX_JUST.map((s) => [s, JL[s]])], '', (v) => { st.justification = v; draw(); }));
      card.appendChild(AL.check('Action statement written (what to do, by when)', false, (v) => { st.action = v ? 'update in the next release' : ''; draw(); }));
      const r = el('div', { class: 'readout', 'aria-live': 'polite' }); card.appendChild(r); st.out = r;
    }
    w.appendChild(summary);
    function draw() {
      total = 0;
      for (const c of L.VEX_CASES) { const st = state[c.id]; const j = L.vexJudge(c.id, st); if (j.ok) total++;
        st.out.innerHTML = j.errors.length ? `<span class="bad verdict">Invalid statement:</span> ${j.errors.join('; ')}` : j.matches ? '<span class="good verdict">Valid, and consistent with the facts.</span>' : '<span class="warnc verdict">Valid form, but the facts do not support it.</span>'; }
      summary.textContent = `${total} of ${L.VEX_CASES.length} statements are valid and supported.`; summary.dataset.ok = total;
    }
    draw();
  };

  // L27
  W.sumsCheck = (host) => {
    const w = box(host, 'R156: is this update ready to send?');
    let update = 'media'; const done = {}; const out = el('div', { class: 'readout big', 'aria-live': 'polite' });
    w.appendChild(AL.select('Update', Object.entries(L.SUMS_UPDATES).map(([k, v]) => [k, v.label]), update, (v) => { update = v; draw(); }));
    const grid = el('div', { class: 'checks' }); w.appendChild(grid);
    for (const [k, para, t] of L.SUMS_ITEMS) grid.appendChild(AL.check(`${t} (${para})`, false, (v) => { done[k] = v; draw(); }));
    w.appendChild(out);
    function draw() {
      const r = L.sumsCheck(update, done); const name = (k) => L.SUMS_ITEMS.find((x) => x[0] === k)[1];
      out.innerHTML = r.ready ? '<span class="good verdict">Ready: every check this update needs has a record.</span>' + (r.extra.length ? ` Not needed for this update, but harmless: ${r.extra.map(name).join(', ')}.` : '') : `<span class="bad verdict">Not ready.</span> Missing: ${r.missing.map(name).join(', ')}.`;
      out.dataset.missing = r.missing.length;
    }
    draw();
  };
})(window.AL);
