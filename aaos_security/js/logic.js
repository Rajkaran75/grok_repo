/* Pure logic behind every simulator. No DOM here, so tests/widgets_logic.mjs can test it in Node.
   Numbers that come from standards are cited next to the code; illustrative numbers say so. */
(function (root) {
  const L = {};
  const pow2 = (b) => Math.pow(2, b);

  // ---------- L1 Jeep 2015 incident replay (chain from the Miller & Valasek 2015 paper, simplified) ----------
  L.JEEP_STEPS = [
    { id: 'reach', text: 'Reach the head unit over the cellular network', breaks: ['carrier'] },
    { id: 'service', text: 'Talk to a network service the head unit left open (D-Bus on port 6667)', breaks: ['closeport'] },
    { id: 'code', text: 'Run commands on the head unit', breaks: [] },
    { id: 'reflash', text: 'Reprogram the chip that bridges the head unit to CAN with modified firmware', breaks: ['signedfw'] },
    { id: 'can', text: 'Send CAN messages that reach steering, brakes and engine ECUs', breaks: ['gateway'] },
  ];
  L.JEEP_CONTROLS = {
    carrier: 'Carrier network blocks inbound connections between vehicles and the internet',
    closeport: 'Head unit exposes no unauthenticated service on its network interfaces',
    signedfw: 'Bridge chip only accepts firmware signed by the manufacturer',
    gateway: 'A gateway lets the head unit send only an allowlisted set of CAN messages',
    ids: 'An intrusion detection system watches CAN traffic (detects, does not block)',
  };
  L.jeepChain = (on) => { // on: {controlId: bool}. Returns index of the first step that is blocked, or -1 if the attack completes
    for (let i = 0; i < L.JEEP_STEPS.length; i++) if (L.JEEP_STEPS[i].breaks.some((c) => on[c])) return i;
    return -1;
  };

  // ---------- L2 primitives: which property survives which attacker ----------
  // properties: integrity against an attacker who can modify the message (and recompute what they can)
  L.PRIMS = {
    none: { name: 'Plain message', integrity: false, authenticity: false, confidentiality: false, nonrep: false },
    hash: { name: 'Message + SHA-256 hash', integrity: false, authenticity: false, confidentiality: false, nonrep: false },
    mac: { name: 'Message + HMAC (shared key)', integrity: true, authenticity: true, confidentiality: false, nonrep: false },
    sig: { name: 'Message + digital signature', integrity: true, authenticity: true, confidentiality: false, nonrep: true },
    enc: { name: 'Encrypted only (no MAC)', integrity: false, authenticity: false, confidentiality: true, nonrep: false },
    aead: { name: 'Authenticated encryption (e.g. AES-GCM)', integrity: true, authenticity: true, confidentiality: true, nonrep: false },
  };
  L.primitiveVerdict = (prim, attacker) => { // attacker: 'tamper' | 'replay' | 'insider' (holds the shared key)
    const p = L.PRIMS[prim];
    if (attacker === 'replay') return { accepted: true, why: 'An exact copy of an old, valid message passes every check unless the receiver also checks freshness (a counter, timestamp or nonce).' };
    if (attacker === 'insider') {
      if (prim === 'sig') return { accepted: false, why: 'Only the private-key holder can sign; a party that can only verify cannot forge.' };
      if (prim === 'mac' || prim === 'aead') return { accepted: true, why: 'Anyone holding the shared key can create a valid tag, so a key holder can forge and the receiver cannot tell who sent it.' };
    }
    if (p.integrity) return { accepted: false, why: 'Changing even one bit breaks the tag, and computing a new tag needs a key the attacker lacks.' };
    if (prim === 'hash') return { accepted: true, why: 'A hash has no key: the attacker changes the message and simply recomputes the hash.' };
    if (prim === 'enc') return { accepted: true, why: 'Encryption hides content but does not stop bit-flipping; without a MAC the receiver decrypts altered data.' };
    return { accepted: true, why: 'Nothing protects the message.' };
  };

  // ---------- L3 certificate chain validation (simplified X.509-style) ----------
  // chain: [{name, issuer, notAfter, revoked, isCA, keyMatchesIssuer}] leaf first; trusted: Set of trust-anchor names; now: number
  L.validateChain = (chain, trusted, now) => {
    for (let i = 0; i < chain.length; i++) {
      const c = chain[i];
      if (c.notAfter < now) return { ok: false, at: i, reason: `${c.name} has expired` };
      if (c.revoked) return { ok: false, at: i, reason: `${c.name} is revoked` };
      if (i > 0 && !c.isCA) return { ok: false, at: i, reason: `${c.name} is not allowed to issue certificates (not a CA)` };
      if (!c.keyMatchesIssuer) return { ok: false, at: i, reason: `the signature on ${c.name} does not verify with ${c.issuer}'s public key` };
      const next = chain[i + 1];
      if (next && next.name !== c.issuer) return { ok: false, at: i, reason: `${c.name} names ${c.issuer} as issuer but the next certificate is ${next.name}` };
      if (!next) { if (!trusted.has(c.issuer) && !trusted.has(c.name)) return { ok: false, at: i, reason: `the chain ends at ${c.name}, which is not a trust anchor on this device` }; }
    }
    return { ok: true, at: -1, reason: 'every signature verifies, nothing expired or revoked, and the chain ends at a trust anchor' };
  };

  // ---------- L4 E/E reachability ----------
  L.EE_NODES = ['Cellular network', 'TCU', 'IVI', 'Gateway', 'Body ECU', 'Brake ECU', 'Engine ECU', 'Cluster', 'OBD-II port'];
  L.eeReach = (entry, gwMode) => { // gwMode: 'flat' (one bus), 'route' (gateway forwards everything), 'allow' (allowlist IVI->comfort only)
    const edges = { 'Cellular network': ['TCU'], TCU: ['IVI', 'Cellular network'], IVI: ['TCU'], 'OBD-II port': [] };
    if (gwMode === 'flat') { edges.IVI = ['TCU', 'Body ECU', 'Brake ECU', 'Engine ECU', 'Cluster']; edges['OBD-II port'] = ['Body ECU', 'Brake ECU', 'Engine ECU', 'Cluster', 'IVI']; }
    else { edges.IVI = ['TCU', 'Gateway']; edges['OBD-II port'] = ['Gateway']; edges.Gateway = gwMode === 'route' ? ['Body ECU', 'Brake ECU', 'Engine ECU', 'Cluster'] : ['Body ECU']; }
    const seen = new Set([entry]); const q = [entry];
    while (q.length) { const n = q.shift(); for (const m of edges[n] || []) if (!seen.has(m)) { seen.add(m); q.push(m); } }
    seen.delete(entry); return [...seen];
  };

  // ---------- L6 TARA ----------
  L.IMPACT = ['Negligible', 'Moderate', 'Major', 'Severe'];
  L.FEAS = ['Very low', 'Low', 'Medium', 'High'];
  L.MATRIX = [[1, 1, 1, 1], [1, 2, 2, 3], [1, 2, 3, 4], [2, 3, 4, 5]];
  L.risk = (impact, feas) => L.MATRIX[L.IMPACT.indexOf(impact)][L.FEAS.indexOf(feas)];
  L.treatment = (r) => (r >= 3 ? 'reduce' : r === 2 ? 'reduce or retain with a written rationale' : 'retain');
  // Illustrative attack-potential points in the style of the attack-potential approach (ISO/SAE 21434 15.7 names it;
  // calibrate your own table). Higher total = harder attack = lower feasibility.
  L.AP = {
    time: [['≤ 1 day', 0], ['≤ 1 week', 1], ['≤ 1 month', 4], ['≤ 6 months', 17], ['> 6 months', 19]],
    expertise: [['Layman', 0], ['Proficient', 3], ['Expert', 6], ['Multiple experts', 8]],
    knowledge: [['Public', 0], ['Restricted', 3], ['Confidential', 7], ['Strictly confidential', 11]],
    window: [['Unlimited', 0], ['Easy', 1], ['Moderate', 4], ['Difficult', 10]],
    equipment: [['Standard', 0], ['Specialised', 4], ['Bespoke', 7], ['Multiple bespoke', 9]],
  };
  L.apFeasibility = (total) => (total <= 13 ? 'High' : total <= 19 ? 'Medium' : total <= 24 ? 'Low' : 'Very low');

  // ---------- L7 manifest analyzer (tiny XML reader, enough for AndroidManifest-style input) ----------
  L.parseXml = (xml) => {
    const tags = []; const re = /<\s*([\w.:-]+)((?:\s+[\w.:-]+\s*=\s*"[^"]*")*)\s*(\/?)>|<\/\s*([\w.:-]+)\s*>/g; let m; const stack = [];
    xml = xml.replace(/<!--[\s\S]*?-->/g, '').replace(/<\?[\s\S]*?\?>/g, '');
    while ((m = re.exec(xml))) {
      if (m[4]) { stack.pop(); continue; }
      const attrs = {}; (m[2] || '').replace(/([\w.:-]+)\s*=\s*"([^"]*)"/g, (_, k, v) => { attrs[k] = v; });
      const t = { tag: m[1], attrs, parent: stack[stack.length - 1] || null, children: [] };
      if (t.parent) t.parent.children.push(t); tags.push(t);
      if (!m[3]) stack.push(t);
    }
    return tags;
  };
  L.DANGEROUS = new Set(['android.permission.ACCESS_FINE_LOCATION', 'android.permission.ACCESS_COARSE_LOCATION', 'android.permission.RECORD_AUDIO', 'android.permission.READ_CONTACTS', 'android.permission.CAMERA', 'android.car.permission.CAR_SPEED', 'android.car.permission.CAR_ENERGY']);
  L.analyzeManifest = (xml) => {
    const tags = L.parseXml(xml); const f = [];
    for (const t of tags) {
      const a = t.attrs;
      if (t.tag === 'application') {
        if (a['android:debuggable'] === 'true') f.push({ sev: 'high', rule: 'debuggable', msg: 'android:debuggable="true" in a release build lets anyone with ADB attach a debugger to the app.' });
        if (a['android:usesCleartextTraffic'] === 'true') f.push({ sev: 'medium', rule: 'cleartext', msg: 'usesCleartextTraffic="true" allows unencrypted HTTP.' });
      }
      if (t.tag === 'uses-permission' && L.DANGEROUS.has(a['android:name'])) f.push({ sev: 'info', rule: 'dangerous-perm', msg: `Requests ${a['android:name']} (runtime permission): check that a feature needs it.` });
      if (['activity', 'service', 'receiver', 'provider'].includes(t.tag)) {
        const hasFilter = t.children.some((c) => c.tag === 'intent-filter');
        const exp = a['android:exported'];
        const name = a['android:name'] || '(unnamed)';
        if (hasFilter && exp === undefined) f.push({ sev: 'high', rule: 'exported-missing', msg: `${t.tag} ${name} has an intent filter but no android:exported: apps targeting Android 12+ cannot even be installed this way.` });
        const isLauncher = t.children.some((c) => c.tag === 'intent-filter' && c.children.some((g) => g.tag === 'category' && g.attrs['android:name'] === 'android.intent.category.LAUNCHER'));
        if (exp === 'true' && !a['android:permission'] && !isLauncher) f.push({ sev: 'high', rule: 'exported-unprotected', msg: `${t.tag} ${name} is exported with no android:permission: any app on the head unit can call it.` });
      }
    }
    return f;
  };

  // ---------- L8 Binder permission check placement ----------
  // where: 'client' (check inside the app's own library), 'service' (service checks the kernel-supplied caller UID), 'none'
  L.binderOutcome = (where, appHasPerm, appPatched) => {
    if (where === 'none') return { allowed: true, why: 'Nobody checks, so every caller gets in.' };
    if (where === 'client') {
      if (appPatched) return { allowed: true, why: 'The check ran inside the attacker\'s own process, which the attacker controls: they removed it and called the service directly.' };
      return { allowed: appHasPerm, why: appHasPerm ? 'Honest app with the permission: allowed.' : 'Honest app without the permission stops itself, but nothing stops a dishonest one.' };
    }
    return { allowed: appHasPerm, why: appHasPerm ? 'Service looked up the caller\'s UID (supplied by the kernel, not by the caller) and found the permission.' : 'Service looked up the kernel-supplied caller UID and refused: patching the app cannot change that UID.' };
  };

  // ---------- L9 VHAL properties (permissions from android.car.VehiclePropertyIds, fetched 2026-12-07) ----------
  L.VPROPS = [
    { id: 'PERF_VEHICLE_SPEED', access: 'READ', perm: 'Car.PERMISSION_SPEED', level: 'dangerous' },
    { id: 'GEAR_SELECTION', access: 'READ', perm: 'Car.PERMISSION_POWERTRAIN', level: 'normal' },
    { id: 'PARKING_BRAKE_ON', access: 'READ', perm: 'Car.PERMISSION_POWERTRAIN', level: 'normal' },
    { id: 'EV_BATTERY_LEVEL', access: 'READ', perm: 'Car.PERMISSION_ENERGY', level: 'dangerous' },
    { id: 'INFO_MAKE', access: 'READ', perm: 'Car.PERMISSION_CAR_INFO', level: 'normal' },
    { id: 'INFO_VIN', access: 'READ', perm: 'Car.PERMISSION_IDENTIFICATION', level: 'signature' },
    { id: 'DOOR_LOCK', access: 'READ_WRITE', perm: 'Car.PERMISSION_CONTROL_CAR_DOORS', level: 'signature' },
    { id: 'HVAC_FAN_SPEED', access: 'READ_WRITE', perm: 'Car.PERMISSION_CONTROL_CAR_CLIMATE', level: 'signature' },
  ];
  // app: {kind:'store'|'oem-signed'|'privileged', granted:Set of runtime perms the user granted}
  L.canGetPerm = (app, level, perm) => level === 'normal' ? true : level === 'dangerous' ? app.granted.has(perm) : (app.kind === 'oem-signed' || app.kind === 'privileged');
  L.vhalAccess = (app, propId, op) => {
    const p = L.VPROPS.find((x) => x.id === propId);
    if (op === 'write' && p.access === 'READ') return { ok: false, why: `${propId} is read-only: Car Service rejects writes whatever the permission.` };
    if (!L.canGetPerm(app, p.level, p.perm)) return { ok: false, why: `${p.perm} is a ${p.level} permission and this app does not hold it.` };
    return { ok: true, why: `App holds ${p.perm} (${p.level}); Car Service forwards the ${op} to VHAL.` };
  };

  // ---------- L10 SELinux-style policy ----------
  // rules: [{kind:'allow'|'neverallow', src, tgt, cls, perms:[...]}]; request {src,tgt,cls,perm}
  L.parsePolicy = (text) => {
    const rules = []; const errors = [];
    text.split('\n').forEach((line, i) => {
      const s = line.replace(/#.*/, '').trim(); if (!s) return;
      const m = s.match(/^(allow|neverallow)\s+([\w-]+)\s+([\w-]+):([\w-]+)\s+(\{[^}]*\}|[\w-]+)\s*;$/);
      if (!m) { errors.push(`line ${i + 1}: cannot parse "${s}" (expected: allow SRC TGT:CLASS { perm ... };)`); return; }
      rules.push({ kind: m[1], src: m[2], tgt: m[3], cls: m[4], perms: m[5].replace(/[{}]/g, '').trim().split(/\s+/) });
    });
    return { rules, errors };
  };
  L.neverallowViolations = (rules) => {
    const out = [];
    for (const n of rules.filter((r) => r.kind === 'neverallow')) for (const a of rules.filter((r) => r.kind === 'allow'))
      if (a.src === n.src && a.tgt === n.tgt && a.cls === n.cls && a.perms.some((p) => n.perms.includes(p))) out.push(`allow ${a.src} ${a.tgt}:${a.cls} conflicts with neverallow ${n.src} ${n.tgt}:${n.cls} { ${n.perms.join(' ')} }`);
    return out;
  };
  L.selinuxDecide = (rules, req, mode) => {
    const allowed = rules.some((r) => r.kind === 'allow' && r.src === req.src && r.tgt === req.tgt && r.cls === req.cls && r.perms.includes(req.perm));
    if (allowed) return { result: 'granted', log: null };
    const avc = `avc: denied { ${req.perm} } scontext=u:r:${req.src}:s0 tcontext=u:object_r:${req.tgt}:s0 tclass=${req.cls} permissive=${mode === 'permissive' ? 1 : 0}`;
    return { result: mode === 'permissive' ? 'granted (logged only)' : 'denied', log: avc };
  };

  // ---------- L11 seccomp-style syscall filter ----------
  L.MEDIA_TRACE = [['openat', 'normal'], ['read', 'normal'], ['mmap', 'normal'], ['futex', 'normal'], ['ioctl', 'normal'], ['write', 'normal'], ['close', 'normal'], ['execve', 'attack'], ['socket', 'attack'], ['ptrace', 'attack']];
  L.seccompRun = (allow, trace) => {
    trace = trace || L.MEDIA_TRACE;
    const blockedNormal = trace.filter(([s, k]) => k === 'normal' && !allow.has(s)).map(([s]) => s);
    const blockedAttack = trace.filter(([s, k]) => k === 'attack' && !allow.has(s)).map(([s]) => s);
    const passedAttack = trace.filter(([s, k]) => k === 'attack' && allow.has(s)).map(([s]) => s);
    return { blockedNormal, blockedAttack, passedAttack, worksNormally: blockedNormal.length === 0 };
  };

  // ---------- L12 secure boot chain ----------
  // stages: [{name, tampered}] ; fuseHashOk: ROM's fused key hash matches the bootloader signing key; counter: image version vs fused counter
  L.secureBoot = (stages, fuseHashOk, imageVersion, fusedMin) => {
    if (!fuseHashOk) return { boots: false, stopAt: 1, why: 'The boot ROM compares the signing key against the hash burned into fuses; it does not match, so even a validly signed image from a different key is refused.' };
    if (imageVersion < fusedMin) return { boots: false, stopAt: 1, why: `Image security version ${imageVersion} is below the minimum ${fusedMin} recorded in the anti-rollback counter.` };
    for (let i = 1; i < stages.length; i++) if (stages[i].tampered) return { boots: false, stopAt: i, why: `${stages[i - 1].name} checked the signature of ${stages[i].name}; it failed because the image was modified.` };
    return { boots: true, stopAt: -1, why: 'Each stage verified the next before running it.' };
  };

  // ---------- L13 AVB boot state ----------
  // st = {locked, customKey, tamperedPart, vbmetaIndex, storedIndex}
  L.avbBoot = (st) => {
    if (!st.locked) return { state: 'ORANGE', boots: true, why: 'Unlocked: images are not enforced; the device warns on every boot and reports an unlocked state in attestation.' };
    if (st.vbmetaIndex < st.storedIndex) return { state: 'RED', boots: false, why: `Rollback index ${st.vbmetaIndex} is lower than the stored ${st.storedIndex}: an older image is refused even though its signature is valid.` };
    if (st.tamperedPart === 'boot') return { state: 'RED', boots: false, why: 'The boot partition hash does not match the hash descriptor in the signed vbmeta.' };
    if (st.tamperedPart === 'system') return { state: st.customKey ? 'YELLOW' : 'GREEN', boots: true, runtimeError: true, why: 'system is checked block by block by dm-verity as it is read: boot starts, and the first read of the modified block fails the hash tree check (a dm-verity error).' };
    return { state: st.customKey ? 'YELLOW' : 'GREEN', boots: true, why: st.customKey ? 'Locked with a user-set root of trust: verified, but the device warns (YELLOW).' : 'Locked, verified with the OEM key: GREEN.' };
  };
  L.newStoredIndex = (stored, vbmetaIndex, bootOk) => (bootOk ? Math.max(stored, vbmetaIndex) : stored);

  // ---------- L14 attestation policy ----------
  // rec: {securityLevel:'Software'|'TrustedEnvironment'|'StrongBox', verifiedBootState, deviceLocked, challengeMatches, chainToGoogleRoot}
  L.attestVerdict = (rec, policy) => {
    const reasons = [];
    if (!rec.chainToGoogleRoot) reasons.push('certificate chain does not end at the expected attestation root');
    if (!rec.challengeMatches) reasons.push('challenge in the record is not the fresh one the server sent (possible replay)');
    if (rec.securityLevel === 'Software') reasons.push('key is software-backed');
    if (policy.requireStrongBox && rec.securityLevel !== 'StrongBox') reasons.push('policy requires StrongBox');
    if (rec.verifiedBootState !== 'Verified') reasons.push(`verified boot state is ${rec.verifiedBootState}`);
    if (!rec.deviceLocked) reasons.push('bootloader is unlocked');
    return { accept: reasons.length === 0, reasons };
  };

  // ---------- L15 users and data ----------
  L.userAction = (action) => ({
    'remove-user': { gone: ['that user\'s CE and DE files', 'that user\'s app data'], stays: ['other users\' data', 'system settings'], note: 'Removing a user deletes their storage and its keys.' },
    'switch-user': { gone: [], stays: ['the Driver profile and its data, still encrypted with the Driver\'s keys'], note: 'Switching does not delete anything; each profile only sees its own storage.' },
    'guest-exit': { gone: ['guest session data (when the guest is ephemeral)'], stays: ['driver and passenger profiles'], note: 'Configure the guest as ephemeral so it is wiped on exit.' },
    'factory-reset': { gone: ['all users', 'all keys bound to the old data'], stays: ['the read-only system image'], note: 'Factory reset is the resale and end-of-rental step.' },
  }[action]);

  // ---------- L16 diagnostics brute force ----------
  // expected attempts to guess a b-bit key = 2^(b-1); each failed attempt beyond `free` costs `delay` seconds
  L.seedKeyTime = (bits, tryMs, freeAttempts, delayS) => {
    const expected = pow2(bits - 1); const free = Math.min(expected, freeAttempts);
    const seconds = (expected * tryMs) / 1000 + Math.max(0, expected - free) / Math.max(1, freeAttempts) * delayS;
    return { expected, seconds };
  };

  // ---------- L17 attack-surface score (illustrative weights) ----------
  L.IFACES = [
    { id: 'cell', name: 'Cellular (via TCU)', reach: 3, feature: 'Connected services, traffic, OTA' },
    { id: 'wifi', name: 'Wi-Fi hotspot', reach: 2, feature: 'Passenger internet' },
    { id: 'bt', name: 'Bluetooth', reach: 2, feature: 'Calls, audio streaming' },
    { id: 'usb', name: 'USB media', reach: 1, feature: 'Music from a stick' },
    { id: 'proj', name: 'Phone projection', reach: 1, feature: 'Android Auto / CarPlay' },
    { id: 'apps', name: 'Third-party apps', reach: 2, feature: 'App store' },
  ];
  // state per iface: {on, exposed (unauthenticated listeners or always-discoverable), sandboxed (parser isolated, least privilege)}
  L.surfaceScore = (state) => {
    let score = 0, features = 0;
    for (const f of L.IFACES) { const s = state[f.id] || {}; if (!s.on) continue; features++; score += f.reach * (s.exposed ? 3 : 1) * (s.sandboxed ? 1 : 2); }
    return { score, features };
  };

  // ---------- L18 CAN gateway ----------
  // rule set: {allow:Set of ids allowed IVI->vehicle, rate: max frames per id per second (0 = no limit)}
  L.gatewayRun = (rules, trace) => { // trace: [{t, id, kind:'legit'|'attack'}]
    const out = { passLegit: 0, blockLegit: 0, passAttack: 0, blockAttack: 0 }; const last = {};
    for (const f of trace) {
      let ok = rules.allow.has(f.id);
      if (ok && rules.rate > 0) { const w = (last[f.id] = (last[f.id] || []).filter((t) => f.t - t < 1)); if (w.length >= rules.rate) ok = false; else w.push(f.t); }
      out[(ok ? 'pass' : 'block') + (f.kind === 'legit' ? 'Legit' : 'Attack')]++;
    }
    return out;
  };
  L.demoTrace = () => {
    const tr = [];
    for (let i = 0; i < 20; i++) tr.push({ t: i * 0.5, id: 0x3c2, kind: 'legit' }); // climate request, 2 per second
    for (let i = 0; i < 4; i++) tr.push({ t: i * 2 + 0.1, id: 0x2f1, kind: 'legit' }); // door lock request from UI
    for (let i = 0; i < 30; i++) tr.push({ t: 3 + i * 0.01, id: 0x0a5, kind: 'attack' }); // forged brake-domain ID
    for (let i = 0; i < 30; i++) tr.push({ t: 6 + i * 0.01, id: 0x2f1, kind: 'attack' }); // flood of door-lock IDs
    return tr.sort((a, b) => a.t - b.t);
  };

  // ---------- L19 SecOC ----------
  L.secoc = (macBits, fvBits, payloadBytes, framesPerSec, canFd) => {
    const cap = canFd ? 64 : 8;
    const overheadBytes = Math.ceil((macBits + fvBits) / 8);
    const fits = payloadBytes + overheadBytes <= cap;
    const pForge = pow2(-macBits);
    const secondsToForge = 1 / (pForge * framesPerSec); // expected time if every frame is a forgery attempt
    return { cap, overheadBytes, fits, pForge, secondsToForge, overheadPct: (100 * overheadBytes) / cap };
  };
  L.secocAccept = (rx, msg) => { // rx: {lastFv, keyOk}; msg: {fv, macOk}
    if (!msg.macOk) return { ok: false, why: 'MAC does not verify' };
    if (msg.fv <= rx.lastFv) return { ok: false, why: `freshness value ${msg.fv} is not newer than the last accepted ${rx.lastFv} (replay)` };
    return { ok: true, why: 'MAC verifies and the freshness value is new' };
  };

  // ---------- L20 domain separation ----------
  L.CHANNELS = [
    { id: 'gpu', name: 'virtio-gpu (Android draws map tiles into the cluster)', toSafety: true },
    { id: 'shm', name: 'Shared-memory ring buffer for media metadata', toSafety: true },
    { id: 'vsock', name: 'vsock control channel to the cluster VM', toSafety: true },
    { id: 'can', name: 'Virtual CAN device to the gateway', toSafety: false },
  ];
  // cfg[id] = {enabled, validated (receiver parses defensively, fixed sizes), readonly (one-way)}
  L.domainPaths = (cfg) => {
    const risky = []; let features = 0;
    for (const c of L.CHANNELS) { const s = cfg[c.id] || {}; if (!s.enabled) continue; features++; if (c.toSafety && !(s.validated && s.readonly)) risky.push(c.name); }
    return { risky, features };
  };

  // ---------- L21 Uptane ----------
  L.UPTANE_ATTACKS = {
    rollback: 'Install an older, validly signed image',
    freeze: 'Keep serving old (but validly signed) metadata so the vehicle never sees the newest update',
    mixmatch: 'Install a combination of individually valid images that were never released together',
    imagekey: 'Attacker holds an Image repository signing key, but not the Director keys',
    directorkey: 'Attacker holds the Director repository keys (an automated, online service)',
    both: 'Attacker holds the Director keys and the Image repository\'s Timestamp and Snapshot keys (everything kept on online servers)',
  };
  // d: {versionCheck, timestampExpiry, directorPerVehicle, bothRepos, threshold}
  // ecu: 'full' (Primary, or a Secondary doing full verification) or 'partial' (a Secondary that checks only the
  // Director's Targets metadata, Uptane Standard 2.1.0 section 5.4.4.1); full verification is what gives key-compromise resilience (5.4.4.2).
  L.uptaneStops = (attack, d, ecu = 'full') => {
    if (ecu === 'partial' && (attack === 'directorkey' || attack === 'both'))
      return 'succeeds: a partial-verification Secondary checks only the Director\'s Targets metadata, so it cannot notice that the Image repository never signed the image';
    switch (attack) {
      case 'rollback': return d.versionCheck ? 'stopped: ECU refuses version numbers lower than the installed one' : 'succeeds';
      case 'freeze': return d.timestampExpiry ? 'stopped: Timestamp metadata expires quickly, so stale metadata is rejected' : 'succeeds';
      case 'mixmatch': return d.directorPerVehicle ? 'stopped: the Director signs the exact set of images for this vehicle' : 'succeeds';
      case 'imagekey': return d.bothRepos ? 'stopped: the image must also match what the Director lists for this vehicle' : 'succeeds';
      case 'directorkey': return d.bothRepos ? 'stopped: the Director can only choose among images the Image repository signed' : 'succeeds';
      case 'both': return d.threshold ? 'stopped: new images still need Image repository Targets signatures, and in this design those keys are held by people away from online servers, with a k-of-n threshold' : 'succeeds';
    }
    return 'unknown';
  };

  // ---------- L22 CI gate (illustrative minutes and catch rates) ----------
  L.CI_CHECKS = [
    { id: 'sbom', name: 'Generate SBOM + match against known CVEs', minutes: 3, catches: 'known-vuln' },
    { id: 'sepolicy', name: 'SELinux neverallow / permissive-domain check', minutes: 2, catches: 'policy' },
    { id: 'manifest', name: 'Manifest lint (exported, debuggable)', minutes: 1, catches: 'manifest' },
    { id: 'fuzz', name: '10-minute fuzz smoke on parsers', minutes: 10, catches: 'memory' },
    { id: 'sast', name: 'Static analysis on changed files', minutes: 6, catches: 'memory' },
  ];
  L.DEFECTS = [{ kind: 'known-vuln', n: 4 }, { kind: 'policy', n: 2 }, { kind: 'manifest', n: 3 }, { kind: 'memory', n: 5 }];
  L.ciRun = (on) => {
    let minutes = 0; const caught = new Set();
    for (const c of L.CI_CHECKS) if (on[c.id]) { minutes += c.minutes; caught.add(c.catches); }
    let escaped = 0; for (const d of L.DEFECTS) if (!caught.has(d.kind)) escaped += d.n;
    return { minutes, escaped };
  };

  // ---------- L23 privacy data-flow ----------
  // flow: {data, dest, purpose, consent, minimised, sensitive}
  L.privacyIssues = (flows) => flows.flatMap((f) => {
    const out = [];
    if (!f.purpose) out.push(`${f.data} → ${f.dest}: no stated purpose`);
    if (f.sensitive && f.dest !== 'on-device' && !f.consent) out.push(`${f.data} → ${f.dest}: sensitive data leaves the car with no legal basis such as consent recorded`);
    if (!f.minimised && f.dest !== 'on-device') out.push(`${f.data} → ${f.dest}: not minimised (send less: coarser, shorter, aggregated)`);
    return out;
  });

  // ---------- L24 CVSS v3.1 base score (FIRST specification, section 7) ----------
  const W = { AV: { N: 0.85, A: 0.62, L: 0.55, P: 0.2 }, AC: { L: 0.77, H: 0.44 }, UI: { N: 0.85, R: 0.62 }, CIA: { H: 0.56, L: 0.22, N: 0 } };
  const PRW = { U: { N: 0.85, L: 0.62, H: 0.27 }, C: { N: 0.85, L: 0.68, H: 0.5 } };
  L.roundup = (x) => { const i = Math.round(x * 100000); return i % 10000 === 0 ? i / 100000 : (Math.floor(i / 10000) + 1) / 10; };
  L.cvss31 = (v) => { // v: {AV,AC,PR,UI,S,C,I,A}
    const iss = 1 - (1 - W.CIA[v.C]) * (1 - W.CIA[v.I]) * (1 - W.CIA[v.A]);
    const impact = v.S === 'U' ? 6.42 * iss : 7.52 * (iss - 0.029) - 3.25 * Math.pow(iss - 0.02, 15);
    const expl = 8.22 * W.AV[v.AV] * W.AC[v.AC] * PRW[v.S][v.PR] * W.UI[v.UI];
    if (impact <= 0) return 0;
    return v.S === 'U' ? L.roundup(Math.min(impact + expl, 10)) : L.roundup(Math.min(1.08 * (impact + expl), 10));
  };
  L.cvssSeverity = (s) => (s === 0 ? 'None' : s < 4 ? 'Low' : s < 7 ? 'Medium' : s < 9 ? 'High' : 'Critical');
  L.parseVector = (str) => { const v = {}; String(str).replace(/^CVSS:3\.1\//, '').split('/').forEach((kv) => { const [k, x] = kv.split(':'); v[k] = x; }); return v; };

  // ---------- L25 IDS threshold (Gaussian model of message intervals) ----------
  const erf = (x) => { const t = 1 / (1 + 0.3275911 * Math.abs(x)); const y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x); return x >= 0 ? y : -y; };
  L.normCdf = (x, mu, sd) => 0.5 * (1 + erf((x - mu) / (sd * Math.SQRT2)));
  // alarm when |interval - nominal| > k*sd. Normal traffic: N(nominal, sd); injected traffic shifts the interval by `shift` ms.
  L.idsRates = (k, sd, shift, msgsPerHour, fleet) => {
    const fpr = 2 * (1 - L.normCdf(k * sd, 0, sd));
    const tpr = (1 - L.normCdf(k * sd, shift, sd)) + L.normCdf(-k * sd, shift, sd);
    const alertsPerDay = fpr * msgsPerHour * 24 * fleet;
    // if the IDS blocked on alarm instead of only reporting: legitimate frames dropped per vehicle per driving hour
    const droppedPerHour = fpr * msgsPerHour;
    return { fpr, tpr, alertsPerDay, droppedPerHour };
  };

  // ---------- L26 friction budget (illustrative costs) ----------
  L.FRICTION = [
    { id: 'avb', name: 'Verified boot with dm-verity', benefit: 5, bootMs: 150, latencyMs: 0, prompts: 0 },
    { id: 'fbe', name: 'File-based encryption (inline hardware crypto)', benefit: 4, bootMs: 50, latencyMs: 0, prompts: 0 },
    { id: 'secoc', name: 'SecOC on comfort CAN commands', benefit: 4, bootMs: 0, latencyMs: 2, prompts: 0 },
    { id: 'pinapps', name: 'PIN before every app install', benefit: 1, bootMs: 0, latencyMs: 0, prompts: 3 },
    { id: 'btprompt', name: 'Confirm every Bluetooth reconnect', benefit: 1, bootMs: 0, latencyMs: 0, prompts: 4 },
    { id: 'gw', name: 'Gateway allowlist', benefit: 5, bootMs: 0, latencyMs: 1, prompts: 0 },
    { id: 'ids', name: 'CAN IDS in monitor mode', benefit: 3, bootMs: 20, latencyMs: 0, prompts: 0 },
  ];
  L.friction = (on, budget) => {
    let benefit = 0, bootMs = 0, latencyMs = 0, prompts = 0;
    for (const c of L.FRICTION) if (on[c.id]) { benefit += c.benefit; bootMs += c.bootMs; latencyMs += c.latencyMs; prompts += c.prompts; }
    const over = [];
    if (bootMs > budget.bootMs) over.push(`boot time +${bootMs} ms > budget ${budget.bootMs} ms`);
    if (latencyMs > budget.latencyMs) over.push(`command latency +${latencyMs} ms > budget ${budget.latencyMs} ms`);
    if (prompts > budget.prompts) over.push(`${prompts} extra prompts per week > budget ${budget.prompts}`);
    return { benefit, bootMs, latencyMs, prompts, over };
  };
  L.failMode = (mode, faultIn) => { // what happens to the rear camera when a security check on the media VM fails
    if (mode === 'fail-closed-all') return { camera: false, ivi: false, note: 'Everything stops: secure but the camera is lost (a safety and regulatory problem).' };
    if (mode === 'degrade') return { camera: true, ivi: faultIn !== 'ivi', note: 'The failing component is isolated; the camera path, which does not depend on it, keeps running; the event is logged and reported.' };
    return { camera: true, ivi: true, note: 'Fail-open: the faulty or tampered component keeps running, so the control protects nothing.' };
  };

  // ---------- L28 capstone ----------
  // Each control lowers feasibility of the threats it treats by `steps` levels (illustrative), and costs friction.
  // Capstone model (illustrative costs). Three rules make it a defense-in-depth model, not a cheapest-cover puzzle:
  //  1. Each chosen control lowers the attack feasibility of the scenarios it treats by `steps`.
  //  2. Dependencies: a control only counts if everything in `needs` is also chosen. Head-unit software controls run on
  //     the Android OS, so an attacker who can rewrite the OS can remove them unless verified boot holds (lesson 13), and
  //     verified boot is only as strong as its hardware root of trust (lesson 12).
  //  3. Depth: scenarios in CAP_DEPTH need at least `min` effective controls, and safety scenarios need one of them at
  //     the boundary of the safety domain (`boundary`): the gateway for the vehicle networks (lessons 1 and 18), the
  //     hypervisor for the cluster VM (lesson 20), the update verifier for updates (lesson 21).
  L.CAP_CONTROLS = {
    gw: { name: 'Gateway allowlist + rate limit', ts: ['TS02', 'TS04', 'TS11'], steps: 1, cost: 1, needs: [] },
    secoc: { name: 'SecOC with freshness', ts: ['TS02', 'TS09'], steps: 1, cost: 1, needs: [] },
    closeports: { name: 'No unauthenticated listeners; firewall on IVI and TCU', ts: ['TS01'], steps: 2, cost: 0, needs: ['avb'] },
    perm: { name: 'Least-privilege car permissions + service-side checks', ts: ['TS03', 'TS04'], steps: 1, cost: 0, needs: ['avb'] },
    selinux: { name: 'SELinux enforcing, tight domains', ts: ['TS04', 'TS05', 'TS01'], steps: 1, cost: 0, needs: ['avb'] },
    hardening: { name: 'Isolated, memory-safe parsers + seccomp + kernel hardening', ts: ['TS05', 'TS14', 'TS16'], steps: 1, cost: 1, needs: ['avb'] },
    avb: { name: 'Verified boot with rollback index', ts: ['TS06', 'TS07', 'TS08'], steps: 2, cost: 1, needs: ['rot'] },
    rot: { name: 'Hardware root of trust + TEE-bound keys', ts: ['TS06', 'TS13', 'TS17'], steps: 1, cost: 1, needs: [] },
    attest: { name: 'Key attestation required by backend', ts: ['TS17'], steps: 1, cost: 0, needs: ['rot'] },
    debug: { name: 'Debug ports fused off; ADB off in production', ts: ['TS10'], steps: 2, cost: 0, needs: [] },
    diag: { name: 'UDS 0x29 certificate authentication; IVI not a diag bridge', ts: ['TS11'], steps: 1, cost: 0, needs: [] },
    users: { name: 'Ephemeral guest + reset on end of rental', ts: ['TS12'], steps: 2, cost: 1, needs: ['avb'] },
    fbe: { name: 'File-based encryption', ts: ['TS12', 'TS13'], steps: 1, cost: 0, needs: ['rot'] },
    privacy: { name: 'Minimised data flows + consent records', ts: ['TS03'], steps: 1, cost: 1, needs: [] },
    hyp: { name: 'Validated one-way VM channels', ts: ['TS16'], steps: 1, cost: 1, needs: ['rot'] },
    uptane: { name: 'Uptane with offline threshold keys', ts: ['TS07', 'TS08'], steps: 2, cost: 1, needs: [] },
    sbom: { name: 'SBOM + supplier patch SLAs', ts: ['TS15', 'TS14'], steps: 1, cost: 1, needs: [] },
    vsoc: { name: 'IDS + VSOC monitoring with logs', ts: ['TS18'], steps: 1, cost: 1, needs: [] },
    degrade: { name: 'Safe degradation design (camera path independent)', ts: ['TS19'], steps: 2, cost: 0, needs: [] },
  };
  L.CAP_DEPTH = {
    TS01: { min: 2, why: 'remote code execution on the head unit: block the entry and contain what gets through' },
    TS05: { min: 2, why: 'parser bugs will keep appearing: make them harder and contain the parser' },
    TS14: { min: 2, why: 'Bluetooth stack bugs: harden the stack and patch it quickly' },
    TS02: { min: 2, boundary: 'gw', why: 'safety: forged CAN must be stopped where the head unit meets the vehicle networks' },
    TS11: { min: 2, boundary: 'gw', why: 'safety: diagnostic routing must be stopped at the gateway as well as authenticated' },
    TS16: { min: 2, boundary: 'hyp', why: 'safety: the cluster VM must be protected at the hypervisor boundary' },
    TS08: { min: 2, boundary: 'uptane', why: 'safety: a compromised update source must be caught by the update verifier and by verified boot' },
  };
  L.CAP_REQUIRED = ['gw', 'avb', 'rot', 'hardening', 'hyp']; // what rules 2 and 3 force (tested by brute force)
  L.capEffective = (chosen) => { // controls whose dependencies are met (transitively)
    const eff = new Set();
    const ok = (id, seen = new Set()) => { if (!chosen.has(id) || seen.has(id)) return false; seen.add(id); return (L.CAP_CONTROLS[id].needs || []).every((n) => ok(n, seen)); };
    for (const id of chosen) if (L.CAP_CONTROLS[id] && ok(id)) eff.add(id);
    return eff;
  };
  L.capstone = (tara, chosen) => { // tara rows from data; chosen: Set of control ids
    const eff = L.capEffective(chosen);
    const inactive = [...chosen].filter((id) => L.CAP_CONTROLS[id] && !eff.has(id));
    const rows = tara.map((t) => {
      let f = L.FEAS.indexOf(t.feas); const by = [];
      for (const id of eff) { const c = L.CAP_CONTROLS[id]; if (c.ts.includes(t.id)) { f -= c.steps; by.push(id); } }
      f = Math.max(0, f); const nf = L.FEAS[f];
      const rule = L.CAP_DEPTH[t.id];
      const depthOk = !rule || (by.length >= rule.min && (!rule.boundary || by.includes(rule.boundary)));
      const after = L.risk(t.impact, nf);
      return { id: t.id, before: t.risk, after, feasAfter: nf, by, depthOk, rule, ok: after <= 2 && depthOk };
    });
    let cost = 0; for (const id of chosen) cost += (L.CAP_CONTROLS[id] || {}).cost || 0;
    const maxAfter = Math.max(...rows.map((r) => r.after));
    return { rows, cost, maxAfter, inactive, depthFails: rows.filter((r) => !r.depthOk).map((r) => r.id), meetsGoal: rows.every((r) => r.ok) };
  };


  // ---------- A5 / A6 additions ----------
  // L5: one request through the stack (finding A6: deeper stack tracer). stopAt = index of the layer that refuses, -1 = completes
  L.STACK_LAYERS = ['App', 'CarPropertyManager', 'Car Service', 'VHAL', 'Vehicle network'];
  L.stackTrace = (path) => ({
    api: { stopAt: -1, by: null, verdict: 'Supported path. Car Service checks the permission for speed, then reads it from VHAL for the app.' },
    noperm: { stopAt: 2, by: 'Car Service', verdict: 'Refused at Car Service: the app does not hold the car permission for speed, so Car Service never asks VHAL. The app gets a security exception.' },
    write: { stopAt: 2, by: 'Car Service', verdict: 'Refused at Car Service: speed is declared as read-only, so a request to set it is rejected before it reaches VHAL, whatever permissions the app holds.' },
    direct: { stopAt: 3, by: 'no handle', verdict: 'Not available to apps: Car Service is the only Java client of VHAL. An app has no handle to it, so the check in Car Service cannot be skipped.' },
  }[path]);

  // L11: kernel defence layers against the steps of turning one kernel memory bug into control (finding A5)
  L.KERNEL_STEPS = [
    { id: 'reach', step: 'Reach the buggy driver from the app', layers: ['selinux'] },
    { id: 'corrupt', step: 'Write past a kernel buffer or reuse freed memory', layers: ['usercopy', 'mte'] },
    { id: 'userdata', step: 'Make the kernel use data placed in user memory', layers: ['pan'] },
    { id: 'locate', step: 'Learn where kernel code sits in memory', layers: ['kaslr'] },
    { id: 'indirect', step: 'Redirect an indirect function call', layers: ['cfi'] },
    { id: 'ret', step: 'Overwrite a saved return address', layers: ['scs'] },
  ];
  L.KERNEL_LAYERS = { selinux: 'Narrow SELinux policy for the device file', usercopy: 'Hardened usercopy', mte: 'MTE (synchronous mode)', pan: 'PAN', kaslr: 'KASLR', cfi: 'Kernel CFI', scs: 'Shadow call stack' };
  L.kernelLadder = (on, leak) => { // on: {layer: bool}; leak: the attacker also has a bug that reveals a kernel address
    const rows = L.KERNEL_STEPS.map((s) => {
      const by = s.layers.filter((x) => on[x] && !(x === 'kaslr' && leak));
      return { id: s.id, step: s.step, by, open: by.length === 0 };
    });
    return { rows, open: rows.filter((r) => r.open).length, stoppedAt: rows.findIndex((r) => !r.open) };
  };

  // L16: SecurityAccess (0x27) with a fleet-wide secret, 0x27 with per-ECU keys from a backend, or certificate-based Authentication (0x29)
  L.udsCompare = (method, event) => {
    const T = {
      'fleet27': { leak: ['fleet', 'Every vehicle that uses the same seed-to-key secret is open until every ECU is reprogrammed.', false],
                   extract: ['fleet', 'The secret read from one ECU on a bench works on every vehicle that shares it.', false],
                   insider: ['fleet', 'Anyone holding the secret can unlock any vehicle, and nothing records who did.', false] },
      'ecu27':   { leak: ['none', 'The tester fetches each ECU key from the backend when needed; revoke the leaked tool\'s backend account and the copy is useless, provided the tool did not cache keys.', true],
                   extract: ['one', 'Only that ECU\'s own key is exposed; other vehicles have different keys.', true],
                   insider: ['one', 'The backend logs which account requested which ECU key, so misuse is traceable and can be stopped.', true] },
      'cert29':  { leak: ['none', 'Revoke or let expire the leaked tester\'s certificate; ECUs reject it after that. No secret shared with any vehicle leaked.', true],
                   extract: ['none', 'The ECU holds a trust anchor (a public key) and its own key pair, nothing that unlocks other vehicles.', true],
                   insider: ['one', 'Each session is tied to one tester certificate, which can carry roles that limit which services it unlocks, and can be revoked.', true] },
    };
    const [scope, text, revocable] = T[method][event];
    return { scope, text, revocable };
  };

  // L16: who can reach the DoIP gateway, and what they get. where: 'obd' | 'ivi' (compromised head unit) | 'hotspot'
  L.doipReach = (where, cfg, hasCert) => { // cfg: {segmented, auth29, hotspotIsolated, tls}
    const net = where === 'obd' ? true : where === 'ivi' ? !cfg.segmented : !(cfg.segmented || cfg.hotspotIsolated);
    const protectedOk = net && (!cfg.auth29 || (where === 'obd' && hasCert));
    return { discover: net, defaultSession: net, protectedServices: protectedOk,
      note: cfg.tls ? 'TLS protects the connection from eavesdropping and tampering; on its own it does not decide who may connect.' : 'Without TLS, anything on the path can read and alter diagnostic traffic.' };
  };

  // L14: where to keep a key (finding A6). StrongBox subset per AOSP: RSA 2048, AES 128/256, ECDSA/ECDH P-256, HMAC-SHA256, 3DES
  L.STRONGBOX_ALGS = new Set(['rsa2048', 'aes128', 'aes256', 'ecp256', 'hmacsha256', '3des']);
  L.KEY_USES = { unlock: { label: 'Remote-unlock signing key (rare use, high value)', rate: 'low', value: 'high' },
                 telemetry: { label: 'Signs every telemetry record (many per second)', rate: 'high', value: 'medium' },
                 tls: { label: 'Backend TLS client key (once per connection)', rate: 'low', value: 'medium' } };
  L.keyPlace = (use, place, alg) => {
    const u = L.KEY_USES[use]; const reasons = [];
    if (place === 'strongbox' && !L.STRONGBOX_ALGS.has(alg)) return { supported: false, fit: 'unsupported', reasons: ['StrongBox supports only a subset of algorithms and key sizes; this one is not in it.'] };
    if (place === 'software') reasons.push('The key exists in the app\'s memory and storage, so any compromise of the main system or a bench read of the storage can copy it.');
    if (place === 'tee') reasons.push('The key never leaves the TEE; the main system can use it but not copy it.');
    if (place === 'strongbox') reasons.push('A separate secure chip with its own processor and storage, more resistant to physical tampering and side-channel attacks than the TEE.');
    let fit;
    if (place === 'software') fit = 'poor';
    else if (place === 'strongbox' && u.rate === 'high') { fit = 'poor'; reasons.push('StrongBox is slower and supports fewer concurrent operations, so a key used many times per second is a bad fit.'); }
    else if (place === 'tee' && u.value === 'high') { fit = 'acceptable'; reasons.push('Workable, but for a rarely used, high-value key StrongBox adds protection at little cost.'); }
    else fit = 'good';
    return { supported: true, fit, reasons };
  };

  // L22: VEX statements (CISA minimum requirements, April 2023)
  L.VEX_STATUS = ['not_affected', 'affected', 'fixed', 'under_investigation'];
  L.VEX_JUST = ['component_not_present', 'vulnerable_code_not_present', 'vulnerable_code_not_in_execute_path', 'vulnerable_code_cannot_be_controlled_by_adversary', 'inline_mitigations_already_exist'];
  L.vexValid = (st) => { // st: {status, justification, impact, action}
    const e = [];
    if (!L.VEX_STATUS.includes(st.status)) e.push('status must be one of the four defined values');
    if (st.status === 'not_affected' && !st.justification && !st.impact) e.push('"not_affected" needs a justification or an impact statement');
    if (st.justification && !L.VEX_JUST.includes(st.justification)) e.push('unknown justification');
    if (st.justification && st.status !== 'not_affected') e.push('a justification belongs only to "not_affected"');
    if (st.status === 'affected' && !st.action) e.push('"affected" needs an action statement');
    return e;
  };
  L.VEX_CASES = [
    { id: 'zip-media', comp: 'a compression library, version 3.6.1 (fictional example), in the media player', facts: 'The vulnerable reader for one archive format is disabled at build time; the build configuration shows it is not compiled in.', ok: [['not_affected', 'vulnerable_code_not_present']] },
    { id: 'zip-ota', comp: 'the same library in the update client', facts: 'The reader is compiled in, but only bundles whose signature has already been verified are unpacked.', ok: [['not_affected', 'vulnerable_code_cannot_be_controlled_by_adversary'], ['under_investigation', '']] },
    { id: 'img-usb', comp: 'an image decoder used for album art from USB sticks', facts: 'The vulnerable function decodes every album-art file read from USB, which any passenger can plug in.', ok: [['affected', '']] },
  ];
  L.vexJudge = (caseId, st) => {
    const c = L.VEX_CASES.find((x) => x.id === caseId); const errors = L.vexValid(st);
    const matches = c.ok.some(([s, j]) => s === st.status && (j === '' || j === st.justification));
    return { errors, matches, ok: errors.length === 0 && matches };
  };

  // L27: what R156 asks before one update is sent (paragraphs paraphrased from UN R156)
  L.SUMS_ITEMS = [
    ['versions', '7.1.1.2', 'Software versions identified, with integrity validation data'],
    ['compat', '7.1.1.7', 'Compatibility checked against each target vehicle\'s last known configuration'],
    ['approval', '7.1.1.8–7.1.1.9', 'Effect on type-approved systems and new functions assessed and recorded'],
    ['rxswin', '7.1.1.3', 'RXSWIN information updated (before and after)'],
    ['inform', '7.2.2.2', 'User informed before the update: purpose, changes, duration, unavailable functions'],
    ['recover', '7.2.2.1.1', 'Recovery to the previous version or a safe state after a failed update'],
    ['power', '7.2.2.1.2', 'Enough power to finish, including recovery'],
    ['safeexec', '7.2.2.1.3', 'Update executed only in a state where it is safe (it may affect safety)'],
  ];
  L.SUMS_UPDATES = {
    media: { label: 'Security fix for the media player (no type-approved system affected)', need: ['versions', 'compat', 'approval', 'inform', 'recover', 'power'] },
    feature: { label: 'Update that adds a driver-assistance display function', need: ['versions', 'compat', 'approval', 'rxswin', 'inform', 'recover', 'power'] },
    brake: { label: 'Update to the brake controller software', need: ['versions', 'compat', 'approval', 'rxswin', 'inform', 'recover', 'power', 'safeexec'] },
  };
  L.sumsCheck = (update, done) => { const need = L.SUMS_UPDATES[update].need; const missing = need.filter((k) => !done[k]); const extra = Object.keys(done).filter((k) => done[k] && !need.includes(k)); return { missing, extra, ready: missing.length === 0 }; };

  // L15: FBE availability by boot state (finding A6: deeper userData)
  L.fbeAccess = (state, cls, owner, current) => {
    if (owner !== current) return { readable: false, why: 'Each user\'s files are encrypted with that user\'s own keys; the signed-in user has no access to another user\'s storage.' };
    if (cls === 'de') return { readable: true, why: 'DE storage is available as soon as the device has booted (Direct Boot) and stays available after unlock.' };
    if (state === 'unlocked') return { readable: true, why: 'CE storage became available when this user unlocked their profile.' };
    return { readable: false, why: 'CE storage is available only after the user unlocks; before that, its key has not been released by the TEE.' };
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = L; else { root.AL = root.AL || {}; root.AL.logic = L; }
})(typeof window !== 'undefined' ? window : globalThis);
