/* Simulators for Part 1 (lessons 1-6) and lesson 7. Logic lives in js/logic.js. */
(function (AL) {
  const el = AL.el, L = AL.logic, W = AL.widgets;
  const box = (host, title) => { const w = el('div', { class: 'widget', role: 'group', 'aria-label': title }, el('div', { class: 'wtitle' }, title)); host.appendChild(w); return w; };

  // L1: Jeep 2015 incident replay
  W.jeepReplay = (host) => {
    const w = box(host, 'Incident replay: the 2015 Jeep Cherokee chain');
    const on = {}; const flow = el('div', { class: 'flow', 'aria-live': 'polite' }); const out = el('div', { class: 'readout big', 'aria-live': 'polite' });
    w.appendChild(el('p', { class: 'note' }, 'Switch on defences and watch where the chain breaks. The steps are simplified from the researchers\' published paper; nothing here works against a real car.'));
    const ctl = el('div', { class: 'wgrid' });
    Object.entries(L.JEEP_CONTROLS).forEach(([id, txt]) => ctl.appendChild(AL.check(txt, false, (v) => { on[id] = v; draw(); })));
    w.appendChild(ctl); w.appendChild(flow); w.appendChild(out);
    function draw() {
      const stop = L.jeepChain(on); flow.innerHTML = '';
      L.JEEP_STEPS.forEach((s, i) => { if (i) flow.appendChild(el('span', { class: 'arrow', 'aria-hidden': 'true' }, '→')); flow.appendChild(el('div', { class: 'node ' + (stop === -1 || i < stop ? 'hot' : i === stop ? 'safe' : ''), 'data-step': s.id }, `${i + 1}. ${s.text}` + (i === stop ? ' ⛔ blocked here' : stop !== -1 && i > stop ? ' (never reached)' : ''))); });
      out.innerHTML = stop === -1 ? '<span class="bad verdict">Attack completes.</span> ' + (on.ids ? 'The IDS raises an alert, but detection alone does not stop the frames.' : 'No step is blocked.') : `<span class="good verdict">Chain broken at step ${stop + 1}.</span> Every later step is unreachable. Ask yourself: if this one control fails, which control catches the attacker next?`;
      out.dataset.stop = stop;
    }
    draw();
  };

  // L2: hash vs MAC vs signature
  W.primitiveLab = (host) => {
    const w = box(host, 'Which protection survives which attacker?');
    let prim = 'hash', att = 'tamper'; const out = el('div', { class: 'readout big', 'aria-live': 'polite' });
    w.appendChild(AL.select('Protection on the message', Object.entries(L.PRIMS).map(([k, p]) => [k, p.name]), prim, (v) => { prim = v; draw(); }));
    w.appendChild(AL.select('Attacker', [['tamper', 'Changes the message on the wire (no key)'], ['replay', 'Records a valid message and sends it again later'], ['insider', 'Can verify tags or signatures (holds the shared key / the public key)']], att, (v) => { att = v; draw(); }));
    const props = el('div', { class: 'readout' }); w.appendChild(out); w.appendChild(props);
    function draw() {
      const v = L.primitiveVerdict(prim, att); const p = L.PRIMS[prim];
      out.innerHTML = (v.accepted ? '<span class="bad verdict">Receiver accepts the attacker\'s message.</span> ' : '<span class="good verdict">Receiver rejects it.</span> ') + v.why;
      out.dataset.accepted = v.accepted;
      props.innerHTML = `Gives integrity: <b>${p.integrity ? 'yes' : 'no'}</b> · authenticity: <b>${p.authenticity ? 'yes' : 'no'}</b> · confidentiality: <b>${p.confidentiality ? 'yes' : 'no'}</b> · proof to a third party who sent it: <b>${p.nonrep ? 'yes' : 'no'}</b> · freshness: <b>no (needs a counter, timestamp or nonce)</b>`;
    }
    draw();
  };

  // L3: certificate chain validator
  W.certChain = (host) => {
    const w = box(host, 'Certificate chain validator');
    const now = 2026;
    const chain = [
      { name: 'Aurora-unit-0042', issuer: 'OEM Device CA', notAfter: 2041, revoked: false, isCA: false, keyMatchesIssuer: true },
      { name: 'OEM Device CA', issuer: 'OEM Root', notAfter: 2036, revoked: false, isCA: true, keyMatchesIssuer: true },
      { name: 'OEM Root', issuer: 'OEM Root', notAfter: 2046, revoked: false, isCA: true, keyMatchesIssuer: true },
    ];
    let trusted = true; const out = el('div', { class: 'readout big', 'aria-live': 'polite' }); const list = el('div', { class: 'flow' });
    const ctl = el('div', { class: 'wgrid' });
    ctl.appendChild(AL.check('Device CA certificate expired (notAfter 2025)', false, (v) => { chain[1].notAfter = v ? 2025 : 2036; draw(); }));
    ctl.appendChild(AL.check('Device certificate revoked (unit reported stolen)', false, (v) => { chain[0].revoked = v; draw(); }));
    ctl.appendChild(AL.check('Device certificate signed by a different key than the Device CA\'s', false, (v) => { chain[0].keyMatchesIssuer = !v; draw(); }));
    ctl.appendChild(AL.check('Device CA lacks the "may issue certificates" (CA) flag', false, (v) => { chain[1].isCA = !v; draw(); }));
    ctl.appendChild(AL.check('OEM Root is installed as a trust anchor on the backend', true, (v) => { trusted = v; draw(); }));
    w.appendChild(ctl); w.appendChild(list); w.appendChild(out);
    function draw() {
      const r = L.validateChain(chain, new Set(trusted ? ['OEM Root'] : []), now);
      list.innerHTML = ''; chain.forEach((c, i) => { if (i) list.appendChild(el('span', { class: 'arrow' }, '→ issued by')); list.appendChild(el('div', { class: 'node ' + (r.at === i ? 'hot' : r.ok ? 'safe' : '') }, `${c.name} (valid to ${c.notAfter})`)); });
      out.innerHTML = (r.ok ? '<span class="good verdict">Chain valid:</span> ' : '<span class="bad verdict">Chain rejected:</span> ') + r.reason + '.';
      out.dataset.ok = r.ok;
    }
    draw();
  };

  // L4: E/E reachability
  W.eeExplorer = (host) => {
    const w = box(host, 'E/E architecture: what can an attacker reach?');
    let entry = 'Cellular network', mode = 'flat'; const out = el('div', { class: 'readout big', 'aria-live': 'polite' }); const grid = el('div', { class: 'flow' });
    w.appendChild(AL.select('Attacker starts at', [['Cellular network', 'Cellular network (remote)'], ['IVI', 'Head unit (already compromised)'], ['OBD-II port', 'OBD-II port (physical)']], entry, (v) => { entry = v; draw(); }));
    w.appendChild(AL.select('Architecture', [['flat', 'Flat: head unit sits on the same CAN bus as everything'], ['route', 'Gateway that forwards every message'], ['allow', 'Gateway with an allowlist (head unit → comfort functions only)']], mode, (v) => { mode = v; draw(); }));
    w.appendChild(grid); w.appendChild(out);
    function draw() {
      const r = L.eeReach(entry, mode); grid.innerHTML = '';
      L.EE_NODES.filter((n) => n !== 'Gateway' || mode !== 'flat').forEach((n) => grid.appendChild(el('div', { class: 'node ' + (n === entry ? 'hot' : r.includes(n) ? 'hot' : 'safe') }, n + (n === entry ? ' (start)' : r.includes(n) ? ' reachable' : ''))));
      const safety = ['Brake ECU', 'Engine ECU'].filter((n) => r.includes(n));
      out.innerHTML = safety.length ? `<span class="bad verdict">Safety-relevant ECUs reachable:</span> ${safety.join(', ')}.` : '<span class="good verdict">No brake or engine ECU is reachable from here.</span> The head unit can still do its job: climate and door requests pass to the body ECU.';
      out.dataset.reach = r.join('|');
    }
    draw();
  };

  // L5: AAOS stack tracer
  W.stackTracer = (host) => {
    const w = box(host, 'Follow one request through the AAOS stack');
    const layers = [['App (e.g. a navigation app)', 'APK in /data or a system partition'], ['Car API library: CarPropertyManager', 'runs inside the app\'s own process'], ['Car Service', 'system service; checks the caller\'s car permission and whether the value may be written'], ['VHAL (AIDL on Android 13+)', 'vendor HAL process'], ['Vehicle network', 'messages to and from ECUs, through the gateway']];
    let path = 'api'; const out = el('div', { class: 'readout big', 'aria-live': 'polite' }); const flow = el('div', { class: 'flow' });
    w.appendChild(AL.select('The app tries to', [['api', 'read the vehicle speed through CarPropertyManager (permission held)'], ['noperm', 'read the speed without holding the car permission for it'], ['write', 'set the speed value through CarPropertyManager'], ['direct', 'open the VHAL itself, skipping Car Service']], path, (v) => { path = v; draw(); }));
    w.appendChild(flow); w.appendChild(out);
    function draw() {
      const r = L.stackTrace(path); flow.innerHTML = '';
      layers.forEach(([n, d], i) => {
        if (i) flow.appendChild(el('span', { class: 'arrow' }, '↓'));
        const cls = r.stopAt === -1 ? 'safe' : i === r.stopAt ? 'hot' : i < r.stopAt ? 'safe' : '';
        flow.appendChild(el('div', { class: 'node ' + cls }, el('b', {}, n), el('br'), el('span', { class: 'note' }, i === r.stopAt ? 'request stops here' : i > r.stopAt && r.stopAt !== -1 ? 'never reached' : d)));
      });
      out.innerHTML = (r.stopAt === -1 ? '<span class="good verdict">Completes.</span> ' : '<span class="bad verdict">Stopped.</span> ') + r.verdict;
      out.dataset.path = path; out.dataset.stop = r.stopAt;
    }
    draw();
  };

  // L6: TARA workbench (state saved in localStorage so it carries through the course)
  W.taraWorkbench = (host) => {
    const w = box(host, 'TARA workbench: the Aurora IVI running example');
    const KEY = 'aaos-security-lab-tara-v1'; let saved = {}; try { saved = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { saved = {}; }
    const rows = AL.TARA.rows; const tw = el('div', { class: 'tablewrap' }); const tbl = el('table', { class: 'tbl' }); tw.appendChild(tbl);
    w.appendChild(el('p', { class: 'note' }, 'Ratings start at the course\'s worked values. Change them to see how risk and treatment follow. Your edits are saved in this browser and reused in the capstone.'));
    const ap = el('div', { class: 'readout' }); const apSel = {};
    w.appendChild(el('h3', { class: 'wsub' }, 'Attack-potential calculator (illustrative points)'));
    const apgrid = el('div', { class: 'wgrid' });
    Object.entries(L.AP).forEach(([k, opts]) => { apSel[k] = 0; apgrid.appendChild(AL.select(k, opts.map(([t, p], i) => [String(i), `${t} (${p})`]), '0', (v) => { apSel[k] = +v; drawAp(); })); });
    w.appendChild(apgrid); w.appendChild(ap);
    function drawAp() { const total = Object.entries(apSel).reduce((s, [k, i]) => s + L.AP[k][i][1], 0); ap.textContent = `Total ${total} points → attack feasibility ${L.apFeasibility(total)}`; ap.dataset.feas = L.apFeasibility(total); }
    w.appendChild(el('h3', { class: 'wsub' }, 'Threat scenarios'));
    w.appendChild(tw);
    function draw() {
      tbl.innerHTML = '<tr><th>ID</th><th>Threat scenario</th><th>Impact</th><th>Feasibility</th><th>Risk</th><th>Treatment</th></tr>';
      rows.forEach((r) => {
        const s = saved[r.id] || {}; const imp = s.impact || r.impact, fe = s.feas || r.feas; const risk = L.risk(imp, fe);
        const mk = (vals, cur, key) => { const sel = el('select', { 'aria-label': `${key} of ${r.id}` }, vals.map((v) => el('option', { value: v, selected: v === cur }, v))); sel.addEventListener('change', () => { saved[r.id] = Object.assign({}, saved[r.id], { [key]: sel.value }); try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch (e) {} draw(); }); return sel; };
        tbl.appendChild(el('tr', { 'data-ts': r.id }, el('td', {}, r.id), el('td', {}, r.title), el('td', {}, mk(L.IMPACT, imp, 'impact')), el('td', {}, mk(L.FEAS, fe, 'feas')), el('td', { class: risk >= 4 ? 'bad' : risk >= 3 ? 'warnc' : 'good' }, String(risk)), el('td', {}, L.treatment(risk))));
      });
    }
    const reset = el('button', { class: 'btn small' }, 'Reset to the course values'); reset.addEventListener('click', () => { saved = {}; try { localStorage.removeItem(KEY); } catch (e) {} draw(); });
    w.appendChild(reset);
    drawAp(); draw();
  };

  // L7: manifest analyzer
  W.manifestAnalyzer = (host) => {
    const w = box(host, 'Manifest analyzer');
    const sample = `<manifest package="com.example.parkpay">
  <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION"/>
  <uses-permission android:name="android.car.permission.CAR_SPEED"/>
  <application android:debuggable="true">
    <activity android:name=".Main" android:exported="true">
      <intent-filter><action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/></intent-filter>
    </activity>
    <service android:name=".PaymentService" android:exported="true"/>
    <receiver android:name=".BootReceiver">
      <intent-filter><action android:name="android.intent.action.BOOT_COMPLETED"/></intent-filter>
    </receiver>
  </application>
</manifest>`;
    const ta = el('textarea', { class: 'code', rows: 14, 'aria-label': 'Manifest XML', spellcheck: 'false' }); ta.value = sample;
    const out = el('div', { class: 'readout', 'aria-live': 'polite' });
    ta.addEventListener('input', draw); w.appendChild(ta); w.appendChild(out);
    function draw() {
      const f = L.analyzeManifest(ta.value);
      out.innerHTML = f.length ? '<ul>' + f.map((x) => `<li><b class="${x.sev === 'high' ? 'bad' : x.sev === 'medium' ? 'warnc' : ''}">${x.sev}</b> ${AL.esc(x.msg)}</li>`).join('') + '</ul>' : '<span class="good">No findings.</span>';
      out.dataset.count = f.length; out.dataset.rules = f.map((x) => x.rule).join(',');
    }
    draw();
  };
})(window.AL);
