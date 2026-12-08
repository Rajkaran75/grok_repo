/* Simulators for lessons 8-14. */
(function (AL) {
  const el = AL.el, L = AL.logic, W = AL.widgets;
  const box = (host, title) => { const w = el('div', { class: 'widget', role: 'group', 'aria-label': title }, el('div', { class: 'wtitle' }, title)); host.appendChild(w); return w; };

  // L8: where does the permission check happen?
  W.binderSim = (host) => {
    const w = box(host, 'Binder call simulator: an app asks Car Service to unlock the doors');
    let where = 'client', perm = false, patched = false; const out = el('div', { class: 'readout big', 'aria-live': 'polite' });
    w.appendChild(AL.select('Where is the permission checked?', [['client', 'In the app-side library, before the call is sent'], ['service', 'In Car Service, using the caller UID from Binder'], ['none', 'Nowhere']], where, (v) => { where = v; draw(); }));
    w.appendChild(AL.check('The app holds Car.PERMISSION_CONTROL_CAR_DOORS', perm, (v) => { perm = v; draw(); }));
    w.appendChild(AL.check('The app is malicious and has removed the library check from its own code', patched, (v) => { patched = v; draw(); }));
    w.appendChild(out);
    function draw() { const r = L.binderOutcome(where, perm, patched); out.innerHTML = (r.allowed ? (perm ? '<span class="good verdict">Allowed.</span> ' : '<span class="bad verdict">Doors unlocked for an app without the permission.</span> ') : '<span class="good verdict">Refused.</span> ') + r.why; out.dataset.allowed = r.allowed; }
    draw();
  };

  // L9: VHAL property access-control explorer
  W.vhalExplorer = (host) => {
    const w = box(host, 'VHAL property access explorer');
    const app = { kind: 'store', granted: new Set() }; let prop = 'PERF_VEHICLE_SPEED', op = 'read';
    const out = el('div', { class: 'readout big', 'aria-live': 'polite' });
    w.appendChild(AL.select('App type', [['store', 'Third-party app from the store'], ['oem-signed', 'OEM app signed with the platform key'], ['privileged', 'Privileged system app (allowlisted)']], 'store', (v) => { app.kind = v; draw(); }));
    w.appendChild(AL.check('User granted the speed permission (Car.PERMISSION_SPEED)', false, (v) => { v ? app.granted.add('Car.PERMISSION_SPEED') : app.granted.delete('Car.PERMISSION_SPEED'); draw(); }));
    w.appendChild(AL.check('User granted the energy permission (Car.PERMISSION_ENERGY)', false, (v) => { v ? app.granted.add('Car.PERMISSION_ENERGY') : app.granted.delete('Car.PERMISSION_ENERGY'); draw(); }));
    w.appendChild(AL.select('Property', L.VPROPS.map((p) => [p.id, `${p.id} (${p.access}, ${p.perm}, ${p.level})`]), prop, (v) => { prop = v; draw(); }));
    w.appendChild(AL.select('Operation', [['read', 'read'], ['write', 'write']], op, (v) => { op = v; draw(); }));
    w.appendChild(out);
    function draw() { const r = L.vhalAccess(app, prop, op); out.innerHTML = (r.ok ? '<span class="good verdict">Granted.</span> ' : '<span class="bad verdict">Refused by Car Service.</span> ') + r.why; out.dataset.ok = r.ok; }
    draw();
  };

  // L10: SELinux playground
  W.selinuxPlayground = (host) => {
    const w = box(host, 'SELinux policy playground');
    const ta = el('textarea', { class: 'code', rows: 7, 'aria-label': 'Policy rules', spellcheck: 'false' });
    ta.value = '# domain media_svc parses files from USB\nallow media_svc usb_media_file:file { open read };\nallow media_svc media_svc_data_file:file { open read write };\n# a media parser must never write to vehicle settings\nneverallow media_svc vehicle_settings_file:file { write };';
    let mode = 'enforcing'; let req = { src: 'media_svc', tgt: 'usb_media_file', cls: 'file', perm: 'read' };
    const out = el('div', { class: 'readout big', 'aria-live': 'polite' }); const log = el('pre', { class: 'readout', 'aria-label': 'Kernel log' });
    w.appendChild(ta);
    w.appendChild(AL.select('Mode', [['enforcing', 'enforcing (production)'], ['permissive', 'permissive (development only)']], mode, (v) => { mode = v; draw(); }));
    w.appendChild(AL.select('Access attempt', [['media_svc|usb_media_file|file|read', 'media_svc reads a song from USB'], ['media_svc|vehicle_settings_file|file|write', 'compromised media_svc writes vehicle settings'], ['media_svc|system_file|file|write', 'compromised media_svc writes a system file'], ['media_svc|media_svc_data_file|file|write', 'media_svc writes its own cache']], 'media_svc|usb_media_file|file|read', (v) => { const [src, tgt, cls, perm] = v.split('|'); req = { src, tgt, cls, perm }; draw(); }));
    const addBad = el('button', { class: 'btn small' }, 'Add a too-broad rule: allow media_svc vehicle_settings_file:file { write };');
    addBad.addEventListener('click', () => { ta.value += '\nallow media_svc vehicle_settings_file:file { write };'; draw(); });
    w.appendChild(addBad); ta.addEventListener('input', draw); w.appendChild(out); w.appendChild(log);
    function draw() {
      const p = L.parsePolicy(ta.value); const nv = L.neverallowViolations(p.rules);
      if (p.errors.length) { out.innerHTML = '<span class="bad verdict">Policy does not compile:</span> ' + AL.esc(p.errors[0]); log.textContent = ''; out.dataset.result = 'error'; return; }
      if (nv.length) { out.innerHTML = '<span class="bad verdict">Build fails: neverallow violated.</span> ' + AL.esc(nv[0]) + '. A neverallow is checked when the policy is built, so the bad rule never reaches a car.'; log.textContent = ''; out.dataset.result = 'neverallow'; return; }
      const d = L.selinuxDecide(p.rules, req, mode);
      out.innerHTML = (d.result === 'granted' ? '<span class="good verdict">Granted</span> by an allow rule.' : d.result === 'denied' ? '<span class="good verdict">Denied</span>: no allow rule matches (default deny).' : '<span class="bad verdict">Allowed anyway:</span> permissive mode only logs.');
      log.textContent = d.log || '(no denial logged)'; out.dataset.result = d.result;
    }
    draw();
  };

  // L11: seccomp-style filter
  W.seccompSim = (host) => {
    const w = box(host, 'System-call filter for a media parser process');
    const allow = new Set(['openat', 'read', 'mmap', 'futex', 'ioctl', 'write', 'close', 'execve', 'socket', 'ptrace']);
    const out = el('div', { class: 'readout big', 'aria-live': 'polite' }); const grid = el('div', { class: 'wgrid' });
    L.MEDIA_TRACE.forEach(([s, k]) => grid.appendChild(AL.check(`allow ${s}` + (k === 'attack' ? ' (used only by the injected code)' : ' (used while decoding)'), true, (v) => { v ? allow.add(s) : allow.delete(s); draw(); })));
    w.appendChild(grid); w.appendChild(out);
    function draw() { const r = L.seccompRun(allow); out.innerHTML = (r.worksNormally ? '<span class="good">Decoding works.</span> ' : `<span class="bad">Decoding breaks: ${r.blockedNormal.join(', ')} blocked.</span> `) + (r.passedAttack.length ? `<span class="bad">Injected code can still call ${r.passedAttack.join(', ')}.</span>` : '<span class="good">Every call the injected code needs is blocked.</span>'); out.dataset.works = r.worksNormally; out.dataset.passed = r.passedAttack.join(','); }
    draw();
  };

  // L12: secure boot chain stepper
  W.bootChain = (host) => {
    const w = box(host, 'Secure boot chain stepper');
    const stages = [{ name: 'Boot ROM (in silicon)' }, { name: 'First-stage bootloader' }, { name: 'Bootloader' }, { name: 'Kernel + boot image' }];
    let fuse = true, ver = 3, min = 3; const out = el('div', { class: 'readout big', 'aria-live': 'polite' }); const flow = el('div', { class: 'flow' });
    stages.slice(1).forEach((s, i) => w.appendChild(AL.check(`Tamper with ${s.name}`, false, (v) => { stages[i + 1].tampered = v; draw(); })));
    w.appendChild(AL.check('Bootloader signed with the key whose hash is in the fuses', true, (v) => { fuse = v; draw(); }));
    w.appendChild(AL.slider('Security version of the image', 1, 5, 1, ver, (v) => { ver = v; draw(); }));
    w.appendChild(AL.slider('Minimum version in the anti-rollback fuses', 1, 5, 1, min, (v) => { min = v; draw(); }));
    w.appendChild(flow); w.appendChild(out);
    function draw() { const r = L.secureBoot(stages, fuse, ver, min); flow.innerHTML = ''; stages.forEach((s, i) => { if (i) flow.appendChild(el('span', { class: 'arrow' }, '→ verifies →')); flow.appendChild(el('div', { class: 'node ' + (r.boots || i < r.stopAt ? 'safe' : i === r.stopAt ? 'hot' : '') }, s.name)); }); out.innerHTML = (r.boots ? '<span class="good verdict">Boots.</span> ' : '<span class="bad verdict">Stops.</span> ') + r.why; out.dataset.boots = r.boots; }
    draw();
  };

  // L13: AVB stepper
  W.avbStepper = (host) => {
    const w = box(host, 'Android Verified Boot stepper');
    const st = { locked: true, customKey: false, tamperedPart: 'none', vbmetaIndex: 4, storedIndex: 4 };
    const out = el('div', { class: 'readout big', 'aria-live': 'polite' }); const stored = el('div', { class: 'readout' });
    w.appendChild(AL.check('Bootloader locked', true, (v) => { st.locked = v; draw(); }));
    w.appendChild(AL.check('Locked with a user-set (custom) root of trust instead of the OEM key', false, (v) => { st.customKey = v; draw(); }));
    w.appendChild(AL.select('Modify one byte in', [['none', 'nothing'], ['boot', 'boot partition (whole-image hash)'], ['system', 'system partition (hash tree)']], 'none', (v) => { st.tamperedPart = v; draw(); }));
    const s1 = AL.slider('Rollback index inside the image\'s vbmeta', 1, 8, 1, 4, (v) => { st.vbmetaIndex = v; draw(); }); w.appendChild(s1);
    const bootBtn = el('button', { class: 'btn small' }, 'Boot successfully and update the stored index'); w.appendChild(bootBtn);
    bootBtn.addEventListener('click', () => { const r = L.avbBoot(st); st.storedIndex = L.newStoredIndex(st.storedIndex, st.vbmetaIndex, r.boots && st.locked && !r.runtimeError); draw(); });
    w.appendChild(out); w.appendChild(stored);
    function draw() { const r = L.avbBoot(st); out.innerHTML = `Boot state <b class="${r.state === 'GREEN' ? 'good' : 'bad'}">${r.state}</b>${r.boots ? '' : ' (does not boot)'}${r.runtimeError ? ' · dm-verity error at runtime' : ''}. ${r.why}`; out.dataset.state = r.state; stored.textContent = `Stored rollback index in tamper-evident storage: ${st.storedIndex}`; }
    draw();
  };

  // L14: attestation flow
  W.attestFlow = (host) => {
    const w = box(host, 'Key attestation: should the backend trust this head unit?');
    const rec = { securityLevel: 'TrustedEnvironment', verifiedBootState: 'Verified', deviceLocked: true, challengeMatches: true, chainToGoogleRoot: true }; const pol = { requireStrongBox: false };
    const out = el('div', { class: 'readout big', 'aria-live': 'polite' });
    w.appendChild(AL.select('Where the key lives (attestation security level)', [['TrustedEnvironment', 'TEE (TrustedEnvironment)'], ['StrongBox', 'StrongBox secure element'], ['Software', 'Software only']], rec.securityLevel, (v) => { rec.securityLevel = v; draw(); }));
    w.appendChild(AL.select('Verified boot state in the record', [['Verified', 'Verified (GREEN)'], ['SelfSigned', 'SelfSigned (YELLOW)'], ['Unverified', 'Unverified (ORANGE)']], 'Verified', (v) => { rec.verifiedBootState = v; draw(); }));
    w.appendChild(AL.check('deviceLocked = true', true, (v) => { rec.deviceLocked = v; draw(); }));
    w.appendChild(AL.check('Record contains the fresh challenge the server just sent', true, (v) => { rec.challengeMatches = v; draw(); }));
    w.appendChild(AL.check('Certificate chain ends at the expected attestation root', true, (v) => { rec.chainToGoogleRoot = v; draw(); }));
    w.appendChild(AL.check('Server policy: require StrongBox', false, (v) => { pol.requireStrongBox = v; draw(); }));
    w.appendChild(out);
    function draw() { const r = L.attestVerdict(rec, pol); out.innerHTML = (r.accept ? '<span class="good verdict">Accept the key.</span> This proves where the key lives and the boot state, not that the apps on the unit are benign.' : '<span class="bad verdict">Reject:</span> ' + r.reasons.join('; ') + '.'); out.dataset.accept = r.accept; }
    draw();
  };
})(window.AL);
