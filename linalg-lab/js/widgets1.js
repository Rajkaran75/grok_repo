/* Widgets part 1: motivation demos, axioms, vectors, span, basis, transformations. */
(function (LA) {
  const W = (LA.W = LA.W || {}); const M = LA.M, el = LA.el, C = LA.color;
  const loadImg = (src) => new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = rej; i.src = src; });
  LA.imagePixels = async (src, N = 160) => {
    const img = typeof src === 'string' ? await loadImg(src) : src;
    const c = document.createElement('canvas'); c.width = N; c.height = N; const x = c.getContext('2d', { willReadFrequently: true });
    const s = Math.min(img.width, img.height); x.drawImage(img, (img.width - s) / 2, (img.height - s) / 2, s, s, 0, 0, N, N);
    return x.getImageData(0, 0, N, N);
  };
  const fileButton = (host, label, onImg) => {
    const inp = el('input', { type: 'file', accept: 'image/*', style: 'display:none' });
    inp.addEventListener('change', async () => { const f = inp.files[0]; if (!f) return; const url = URL.createObjectURL(f); onImg(await loadImg(url)); });
    host.appendChild(el('label', { class: 'btn ghost' }, label, inp));
  };

  // ---- WHY: image blending a*img1 + b*img2 ----
  W.imageBlend = async (host) => {
    host.classList.add('wide');
    const N = 160; let A = await LA.imagePixels('assets/img_a.png', N), B = await LA.imagePixels('assets/img_b.png', N);
    let a = 0.6, b = 0.4, mode = 'blend';
    const row = el('div', { class: 'imgrow' });
    const mk = (cap) => { const c = el('canvas', { width: N, height: N, class: 'pix' }); const f = el('figure', {}, c, el('figcaption', { html: cap })); row.appendChild(f); return c; };
    const ca = mk('image 1 (a vector in ℝ<sup>76800</sup>)'), cb = mk('image 2'), cr = mk('<b>result</b>');
    host.appendChild(row);
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl);
    const eq = LA.readout(host);
    const sa = LA.slider(ctl, 'a', -1, 2, 0.01, a, (v) => { a = v; render(); });
    const sb = LA.slider(ctl, 'b', -1, 2, 0.01, b, (v) => { b = v; render(); });
    LA.buttons(ctl, [
      ['Average (½,½)', () => { a = b = 0.5; sa.set(a); sb.set(b); mode = 'blend'; render(); }],
      ['Cross-fade', () => { mode = 'fade'; let t = 0; const id = setInterval(() => { t += 0.02; a = 1 - t; b = t; sa.set(a); sb.set(b); render(); if (t >= 1) clearInterval(id); }, 30); }],
      ['Difference (1,−1)', () => { a = 1; b = -1; sa.set(a); sb.set(b); render(); }],
      ['Brighten (1.5·img1)', () => { a = 1.5; b = 0; sa.set(a); sb.set(b); render(); }],
    ]);
    const up = el('div', { class: 'btnrow' }); ctl.appendChild(up);
    fileButton(up, 'Use my image 1…', async (img) => { A = await LA.imagePixels(img, N); render(); });
    fileButton(up, 'Use my image 2…', async (img) => { B = await LA.imagePixels(img, N); render(); });
    function render() {
      ca.getContext('2d').putImageData(A, 0, 0); cb.getContext('2d').putImageData(B, 0, 0);
      const out = new ImageData(N, N); let clipped = 0;
      for (let i = 0; i < A.data.length; i += 4) { for (let k = 0; k < 3; k++) { const v = a * A.data[i + k] + b * B.data[i + k]; if (v < 0 || v > 255) clipped++; out.data[i + k] = v; } out.data[i + 3] = 255; }
      cr.getContext('2d').putImageData(out, 0, 0);
      LA.tex(eq, `\\text{result} = ${M.fmt(a)}\\cdot \\mathbf{x}_1 + ${M.fmt(b)}\\cdot \\mathbf{x}_2 \\quad (\\mathbf{x}_i \\in \\mathbb{R}^{160\\times160\\times3}=\\mathbb{R}^{76800}) \\quad \\text{clipped values: } ${(100 * clipped / (N * N * 3)).toFixed(1)}\\%`);
    }
    render();
    return { state: () => ({ a, b }) };
  };

  // ---- WHY: audio mixing ----
  W.audioMix = (host) => {
    const sr = 8000, dur = 1.0, n = sr * dur;
    const s1 = new Float32Array(n), s2 = new Float32Array(n), rnd = M.rng(7);
    for (let i = 0; i < n; i++) { const t = i / sr; s1[i] = 0.6 * Math.sin(2 * Math.PI * 220 * t) * Math.min(1, t * 20) * Math.min(1, (dur - t) * 20) + 0.25 * Math.sin(2 * Math.PI * 440 * t); s2[i] = 0.5 * (rnd() * 2 - 1); }
    let a = 1, b = 0.3;
    const cv = el('canvas', { class: 'wave' }); host.appendChild(cv);
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl);
    LA.slider(ctl, 'a (tone)', -1, 1.5, 0.01, a, (v) => { a = v; draw(); });
    LA.slider(ctl, 'b (noise)', -1, 1.5, 0.01, b, (v) => { b = v; draw(); });
    const play = (arr) => { const ctx = new (window.AudioContext || window.webkitAudioContext)(); const buf = ctx.createBuffer(1, n, sr); buf.copyToChannel(Float32Array.from(arr, (v) => Math.max(-1, Math.min(1, v))), 0); const src = ctx.createBufferSource(); src.buffer = buf; src.connect(ctx.destination); src.start(); };
    const mix = () => Float32Array.from(s1, (v, i) => a * v + b * s2[i]);
    LA.buttons(ctl, [['▶ Play tone s₁', () => play(s1)], ['▶ Play noise s₂', () => play(s2)], ['▶ Play a·s₁ + b·s₂', () => play(mix())], ['Remove noise (b=0)', () => { b = 0; ctl.querySelectorAll('input')[1].value = 0; ctl.querySelectorAll('.sl-val')[1].textContent = '0'; draw(); }]]);
    const eq = LA.readout(host);
    function draw() {
      const dpr = window.devicePixelRatio || 1, w = cv.clientWidth || 600, h = 180; cv.width = w * dpr; cv.height = h * dpr; const c = cv.getContext('2d'); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, w, h);
      const m = mix(), lanes = [[s1, C('c1'), 's₁'], [s2, C('c2'), 's₂'], [m, C('c3'), 'mix']];
      lanes.forEach(([arr, col, lab], L) => { const y0 = h * (L + 0.5) / 3, amp = h / 7; c.strokeStyle = col; c.lineWidth = 1.2; c.beginPath(); for (let x = 0; x < w; x++) { const i = Math.floor(x / w * 400); const y = y0 - arr[i] * amp; x ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); c.fillStyle = col; c.font = '600 12px Inter, system-ui'; c.fillText(lab, 4, y0 - amp - 2 + 12); });
      LA.tex(eq, `\\text{mix}[t] = ${M.fmt(a)}\\,s_1[t] + ${M.fmt(b)}\\,s_2[t], \\quad s_i \\in \\mathbb{R}^{${n}} \\;(\\text{1 s at } ${sr}\\text{ Hz; plot shows first 50 ms})`);
    }
    new ResizeObserver(draw).observe(cv); draw();
  };

  // ---- WHY: pixel grid as a vector ----
  W.pixelVector = (host) => {
    const n = 8; const v = new Array(n * n).fill(0);
    [[1, 2], [1, 5], [3, 1], [3, 6], [4, 2], [4, 5], [5, 3], [5, 4]].forEach(([i, j]) => (v[i * n + j] = 1));
    const grid = el('div', { class: 'pixgrid' }); host.appendChild(grid);
    const vec = el('div', { class: 'vecstrip mono' }); host.appendChild(vec);
    const cells = v.map((_, k) => { const d = el('div', { class: 'px' }); d.addEventListener('pointerdown', () => { v[k] = v[k] >= 1 ? 0 : +(v[k] + 0.5).toFixed(1); render(); }); grid.appendChild(d); return d; });
    LA.buttons(host, [['Invert (𝟏 − x)', () => { v.forEach((x, k) => (v[k] = 1 - x)); render(); }], ['Scale ×0.5', () => { v.forEach((x, k) => (v[k] = x * 0.5)); render(); }], ['Clear', () => { v.fill(0); render(); }]]);
    function render() { cells.forEach((d, k) => (d.style.background = `rgba(var(--ink-rgb), ${v[k]})`)); vec.textContent = 'x = [' + v.map((x) => M.fmt(x, 1)).join(', ') + ']  ∈ ℝ⁶⁴  (64 numbers, read row by row)'; }
    render();
  };

  // ---- WHY: toy word vectors ----
  W.wordVectors = (host) => {
    // Hand-made 4-d "embeddings": [royalty, masculinity, age(adult), is-person]. Toy data, for intuition only.
    const E = { king: [0.95, 0.9, 0.8, 1], queen: [0.95, -0.9, 0.8, 1], man: [0.05, 0.9, 0.8, 1], woman: [0.05, -0.9, 0.8, 1], prince: [0.85, 0.9, 0.1, 1], princess: [0.85, -0.9, 0.1, 1], boy: [0.0, 0.9, 0.1, 1], girl: [0.0, -0.9, 0.1, 1], crown: [0.9, 0, 0, 0], apple: [0, 0, 0, 0.0] };
    const words = Object.keys(E);
    const row = el('div', { class: 'controls' }); host.appendChild(row);
    const sel = (def) => { const s = el('select'); words.forEach((w) => s.appendChild(el('option', { value: w }, w))); s.value = def; s.addEventListener('change', run); return s; };
    const s1 = sel('king'), s2 = sel('man'), s3 = sel('woman');
    row.append(s1, el('span', { class: 'op' }, '−'), s2, el('span', { class: 'op' }, '+'), s3);
    const out = LA.readout(host);
    function run() {
      const r = M.add(M.sub(E[s1.value], E[s2.value]), E[s3.value]);
      const cos = (a, b) => M.dot(a, b) / (M.norm(a) * M.norm(b) || 1);
      const ranked = words.filter((w) => ![s1.value, s2.value, s3.value].includes(w)).map((w) => [w, cos(r, E[w])]).sort((p, q) => q[1] - p[1]);
      out.innerHTML = `<div class="mono">result = [${r.map((x) => M.fmt(x)).join(', ')}]</div><div>Nearest words by similarity score — 1 means “points the same way” (excluding inputs):</div><ol class="rank">${ranked.slice(0, 4).map(([w, c]) => `<li><b>${w}</b> <span class="bar" style="--w:${Math.max(0, c) * 100}%"></span> ${c.toFixed(3)}</li>`).join('')}</ol><div class="note">Toy 4-d vectors (royalty, masculine/feminine, adult, person) built by hand for intuition; real word vectors (e.g. word2vec) are learned from text and have hundreds of entries.</div>`;
    }
    run();
    const row2 = el('div', { class: 'controls' }, el('span', {}, 'Similarity explorer: ')); host.appendChild(row2);
    const t1 = sel('cat' in E ? 'king' : 'king'), t2 = sel('queen'); t1.removeEventListener('change', run); t2.removeEventListener('change', run);
    const cosOut = el('b', { class: 'mono' }); row2.append(t1, el('span', { class: 'op' }, 'vs'), t2, cosOut);
    const upd = () => { const a = E[t1.value], b = E[t2.value]; const na = M.norm(a), nb = M.norm(b); cosOut.textContent = na && nb ? ` similarity = ${(M.dot(a, b) / (na * nb)).toFixed(3)}` : ' similarity undefined (all-zero vector)'; };
    t1.addEventListener('change', upd); t2.addEventListener('change', upd); upd();
  };

  // ---- AXIOMS checker ----
  W.axiomChecker = (host) => {
    const r = M.rng(11), rn = () => Math.round((r() * 8 - 4) * 10) / 10, rc = () => Math.round((r() * 6 - 3) * 10) / 10;
    const vecEq = (u, v) => u.every((x, i) => Math.abs(x - v[i]) < 1e-9);
    const clip = (x) => Math.max(0, Math.min(255, x));
    const spaces = {
      r2: { name: 'ℝ² with usual + and scaling', sample: () => [rn(), rn()], add: M.add, scale: M.scale, zero: [0, 0], neg: (u) => M.scale(-1, u), inSet: () => true, note: 'The standard example. Every axiom holds.' },
      poly: { name: 'Polynomials of degree ≤ 2 (as coefficient triples)', sample: () => [rn(), rn(), rn()], add: M.add, scale: M.scale, zero: [0, 0, 0], neg: (u) => M.scale(-1, u), inSet: () => true, note: 'Functions can be vectors too: p(t)=a+bt+ct² ↔ (a,b,c).' },
      line1: { name: 'Points on the line y = x + 1', sample: () => { const x = rn(); return [x, x + 1]; }, add: M.add, scale: M.scale, zero: [0, 0], neg: (u) => M.scale(-1, u), inSet: (u) => Math.abs(u[1] - u[0] - 1) < 1e-9, note: 'A line that misses the origin is not a subspace: it has no zero vector and is not closed.' },
      pos: { name: 'Positive reals ℝ₊ with usual + and ×', sample: () => [Math.round((r() * 5 + 0.1) * 10) / 10], add: M.add, scale: M.scale, zero: [0], neg: (u) => M.scale(-1, u), inSet: (u) => u[0] > 0, note: 'Fails closure under scaling by negatives and has no zero / inverses.' },
      pix: { name: '8-bit pixels: values clipped to [0,255]', sample: () => [Math.floor(r() * 256), Math.floor(r() * 256)], add: (u, v) => u.map((x, i) => clip(x + v[i])), scale: (c, u) => u.map((x) => clip(Math.round(c * x))), zero: [0, 0], neg: (u) => u.map(() => 0), inSet: (u) => u.every((x) => x >= 0 && x <= 255 && Number.isInteger(x)), note: 'Raw 8-bit images are NOT a vector space (clipping & rounding). That is why ML code converts images to float arrays first.' },
      weird: { name: 'ℝ² with c·(x,y) = (c·x, y)', sample: () => [rn(), rn()], add: M.add, scale: (c, u) => [c * u[0], u[1]], zero: [0, 0], neg: (u) => M.scale(-1, u), inSet: () => true, note: 'Strange scalar multiplication breaks distributivity (a+b)v = av + bv.' },
    };
    const axioms = [
      ['Closure under +', 'u+v \\in V', (S, u, v) => S.inSet(S.add(u, v))],
      ['Closure under scaling', 'c\\,u \\in V', (S, u, v, a) => S.inSet(S.scale(a, u))],
      ['Commutativity', 'u+v=v+u', (S, u, v) => vecEq(S.add(u, v), S.add(v, u))],
      ['Associativity of +', '(u+v)+w=u+(v+w)', (S, u, v, a, b, w) => vecEq(S.add(S.add(u, v), w), S.add(u, S.add(v, w)))],
      ['Zero vector', '\\exists\\,0\\in V:\\; u+0=u', (S, u) => S.inSet(S.zero) && vecEq(S.add(u, S.zero), u)],
      ['Additive inverse', '\\exists\\,(-u)\\in V:\\; u+(-u)=0', (S, u) => S.inSet(S.neg(u)) && vecEq(S.add(u, S.neg(u)), S.zero)],
      ['Scalar associativity', '(ab)u=a(bu)', (S, u, v, a, b) => vecEq(S.scale(a * b, u), S.scale(a, S.scale(b, u)))],
      ['Scalar identity', '1u=u', (S, u) => vecEq(S.scale(1, u), u)],
      ['Distributivity over vectors', 'a(u+v)=au+av', (S, u, v, a) => vecEq(S.scale(a, S.add(u, v)), S.add(S.scale(a, u), S.scale(a, v)))],
      ['Distributivity over scalars', '(a+b)u=au+bu', (S, u, v, a, b) => vecEq(S.scale(a + b, u), S.add(S.scale(a, u), S.scale(b, u)))],
    ];
    const s = el('select'); Object.entries(spaces).forEach(([k, S]) => s.appendChild(el('option', { value: k }, S.name)));
    host.appendChild(el('div', { class: 'controls' }, el('span', {}, 'Candidate space: '), s, el('button', { class: 'btn', onclick: () => run() }, 'Re-run 300 random tests')));
    const note = el('p', { class: 'note' }); host.appendChild(note);
    const tbl = el('table', { class: 'axioms' }); host.appendChild(tbl);
    s.addEventListener('change', () => run());
    function run() {
      const S = spaces[s.value]; note.textContent = S.note; tbl.innerHTML = '<tr><th>#</th><th>Axiom</th><th>Statement</th><th>Result</th><th>Counterexample</th></tr>';
      axioms.forEach(([name, stmt, test], i) => {
        let fail = null;
        for (let t = 0; t < 300 && !fail; t++) { const u = S.sample(), v = S.sample(), w = S.sample(), a = rc(), b = rc(); if (!test(S, u, v, a, b, w)) fail = { u, v, a, b }; }
        const tr = el('tr', { class: fail ? 'fail' : 'pass' }); const st = el('td'); LA.tex(st, stmt);
        tr.append(el('td', {}, String(i + 1)), el('td', {}, name), st, el('td', {}, fail ? '✗ fails' : '✓ holds (300 tests)'), el('td', { class: 'mono' }, fail ? `u=(${fail.u.join(', ')}), v=(${fail.v.join(', ')}), a=${fail.a}, b=${fail.b}` : ''));
        tbl.appendChild(tr);
      });
    }
    run();
    return { select: s, run };
  };

  // ---- Vectors: add & scale ----
  W.vectorPlay = (host) => {
    const P = new LA.Plane2D(host, { range: 5 }); const u = [2, 1], v = [-1, 2]; let c = 1.5;
    P.addHandle({ get: () => u, set: (x, y) => { u[0] = x; u[1] = y; }, color: C('c1') });
    P.addHandle({ get: () => v, set: (x, y) => { v[0] = x; v[1] = y; }, color: C('c2') });
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl);
    LA.slider(ctl, 'scalar c', -2, 2, 0.1, c, (x) => { c = x; P.draw(); });
    const out = LA.readout(host);
    P.onDraw = (p) => {
      const s = M.add(u, v), cu = M.scale(c, u);
      p.seg(u, s, C('c2'), 1.5, [5, 4]); p.seg(v, s, C('c1'), 1.5, [5, 4]);
      p.arrow([0, 0], cu, C('c4'), 'c·u', 6); p.arrow([0, 0], u, C('c1'), 'u'); p.arrow([0, 0], v, C('c2'), 'v'); p.arrow([0, 0], s, C('c3'), 'u+v');
      LA.tex(out, `u=${M.vecTex(u, 1)},\\; v=${M.vecTex(v, 1)},\\; u+v=${M.vecTex(s, 1)},\\; ${M.fmt(c)}u=${M.vecTex(cu)},\\; \\|u\\|=${M.fmt(M.norm(u))}`);
    };
    P.draw();
  };

  // ---- Span: a*v + b*w (2D), with 3D view ----
  W.spanPlay = (host) => {
    const P = new LA.Plane2D(host, { range: 5 }); const v = [1, 0.5], w = [0.5, 1.5]; let a = 1, b = 1, trail = [];
    P.addHandle({ get: () => v, set: (x, y) => { v[0] = x; v[1] = y; trail = []; }, color: C('c1') });
    P.addHandle({ get: () => w, set: (x, y) => { w[0] = x; w[1] = y; trail = []; }, color: C('c2') });
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl);
    const sa = LA.slider(ctl, 'a', -3, 3, 0.05, a, (x) => { a = x; P.draw(); });
    const sb = LA.slider(ctl, 'b', -3, 3, 0.05, b, (x) => { b = x; P.draw(); });
    LA.buttons(ctl, [['Random walk the span', () => { let k = 0; const id = setInterval(() => { a = Math.sin(k * 0.13) * 2.6; b = Math.cos(k * 0.071) * 2.6; sa.set(a.toFixed(2)); sb.set(b.toFixed(2)); P.draw(); if (++k > 300) clearInterval(id); }, 20); }], ['Make dependent (w = 2v)', () => { w[0] = 2 * v[0]; w[1] = 2 * v[1]; trail = []; P.draw(); }]]);
    const out = LA.readout(host);
    P.onDraw = (p) => {
      const t = M.add(M.scale(a, v), M.scale(b, w)); trail.push(t); if (trail.length > 600) trail.shift();
      const det = v[0] * w[1] - v[1] * w[0];
      if (Math.abs(det) < 1e-9) p.lineThrough(Math.hypot(...v) > 1e-9 ? v : w, C('c5'), 6); 
      trail.forEach((q) => p.dot(q, C('c3') + '66', 2));
      p.arrow([0, 0], M.scale(a, v), C('c1'), null, 2); p.arrow(M.scale(a, v), t, C('c2'), null, 2);
      p.arrow([0, 0], v, C('c1'), 'v'); p.arrow([0, 0], w, C('c2'), 'w'); p.arrow([0, 0], t, C('c3'), 'av+bw');
      out.innerHTML = ''; const span = el('span'); LA.tex(span, `${M.fmt(a)}\\,v + ${M.fmt(b)}\\,w = ${M.vecTex(t)}`); out.append(span, el('div', { class: Math.abs(det) < 1e-9 ? 'warn' : 'ok' }, Math.abs(det) < 1e-9 ? 'v and w are dependent (one is a multiple of the other): their span is only a line (highlighted).' : 'v and w are independent: their span is the whole plane ℝ².'));
    };
    P.draw();
    // 3D: span of two vectors in R^3 is a plane
    host.appendChild(el('h4', {}, 'In 3D: the span of two vectors is a plane through the origin (drag to rotate)'));
    const V = new LA.View3D(host, { range: 3, height: 340 }); const p = [2, 0.5, 0.5], q = [0.3, 1.8, 1.2], third = [1, 1, 2.5]; let show3 = false;
    const ctl3 = el('div', { class: 'controls' }); host.appendChild(ctl3);
    LA.buttons(ctl3, [['Toggle a 3rd vector', () => { show3 = !show3; V.draw(); }]]);
    const out3 = LA.readout(host);
    V.onDraw = (G) => {
      const corners = [[-1.4, -1.4], [1.4, -1.4], [1.4, 1.4], [-1.4, 1.4]].map(([s, t]) => M.add(M.scale(s, p), M.scale(t, q)));
      G.quad(corners, C('c3') + '33');
      for (let k = -2; k <= 2; k++) { G.seg(M.add(M.scale(k * 0.7, p), M.scale(-1.4, q)), M.add(M.scale(k * 0.7, p), M.scale(1.4, q)), C('c3') + '66', 0.8); G.seg(M.add(M.scale(-1.4, p), M.scale(k * 0.7, q)), M.add(M.scale(1.4, p), M.scale(k * 0.7, q)), C('c3') + '66', 0.8); }
      G.arrow([0, 0, 0], p, C('c1'), 'v'); G.arrow([0, 0, 0], q, C('c2'), 'w'); if (show3) G.arrow([0, 0, 0], third, C('c4'), 'u');
      const cross = [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]];
      LA.tex(out3, show3 ? (Math.abs(M.dot(cross, third)) > 1e-9 ? `u \\notin \\text{span}(v,w)\\ (u \\text{ sticks out of the plane}) \\Rightarrow \\{v,w,u\\} \\text{ spans all of } \\mathbb{R}^3` : `u \\in \\text{span}(v,w):\\ \\text{still only a plane}`) : `\\text{span}(v,w) = \\{a v + b w\\} \\text{ is a 2-D plane through } 0 \\text{ in } \\mathbb{R}^3`);
    };
    V.draw();
  };

  // ---- Basis & coordinates ----
  W.basisPlay = (host) => {
    const P = new LA.Plane2D(host, { range: 5 }); const b1 = [1, 0.5], b2 = [-0.5, 1], x = [2, 2];
    P.addHandle({ get: () => b1, set: (a, b) => { b1[0] = a; b1[1] = b; }, color: C('c1') });
    P.addHandle({ get: () => b2, set: (a, b) => { b2[0] = a; b2[1] = b; }, color: C('c2') });
    P.addHandle({ get: () => x, set: (a, b) => { x[0] = a; x[1] = b; }, color: C('c3') });
    const out = LA.readout(host);
    P.onDraw = (p) => {
      const B = [[b1[0], b2[0]], [b1[1], b2[1]]]; p.gridLines(B, C('c5') + '55', 1);
      const Bi = M.inv2(B);
      p.arrow([0, 0], b1, C('c1'), 'b₁'); p.arrow([0, 0], b2, C('c2'), 'b₂');
      if (Bi) { const c = M.apply2(Bi, x); p.seg([0, 0], M.scale(c[0], b1), C('c1'), 2, [4, 4]); p.seg(M.scale(c[0], b1), x, C('c2'), 2, [4, 4]); p.arrow([0, 0], x, C('c3'), 'x');
        LA.tex(out, `x = ${M.vecTex(x, 1)}_{\\text{std}} = ${M.fmt(c[0])}\\,b_1 + ${M.fmt(c[1])}\\,b_2 \\;\\Rightarrow\\; [x]_B = ${M.vecTex(c)}`);
      } else { p.arrow([0, 0], x, C('c3'), 'x'); out.innerHTML = '<span class="warn">b₁ and b₂ are parallel — not a basis of ℝ², so coordinates are not unique / may not exist.</span>'; }
    };
    P.draw();
  };

  // ---- Transformation playground ----
  W.transformPlay = (host, opts = {}) => {
    const A = opts.A || [[1, 1], [0, 1]]; let t = 1, showEig = true; const x = [1, 2];
    const P = new LA.Plane2D(host, { range: 4.5 });
    const cur = () => [[1 + (A[0][0] - 1) * t, A[0][1] * t], [A[1][0] * t, 1 + (A[1][1] - 1) * t]];
    P.addHandle({ get: () => [A[0][0] * t + (1 - t), A[1][0] * t], set: (a, b) => { t = 1; ts.set(1); A[0][0] = a; A[1][0] = b; mi.refresh(); }, color: C('c1') });
    P.addHandle({ get: () => [A[0][1] * t, A[1][1] * t + (1 - t)], set: (a, b) => { t = 1; ts.set(1); A[0][1] = a; A[1][1] = b; mi.refresh(); }, color: C('c2') });
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl);
    const mi = LA.matrixInput(ctl, A, () => P.draw(), 'A =');
    const ts = LA.slider(ctl, 'morph t (I → A)', 0, 1, 0.01, t, (v) => { t = v; P.draw(); });
    const presets = { 'Shear': [[1, 1], [0, 1]], 'Rotate 90°': [[0, -1], [1, 0]], 'Rotate 30°': [[0.87, -0.5], [0.5, 0.87]], 'Scale': [[2, 0], [0, 0.5]], 'Reflect': [[1, 0], [0, -1]], 'Project onto x': [[1, 0], [0, 0]], 'Squash': [[1, 2], [0.5, 1]] };
    LA.buttons(ctl, [...Object.entries(presets).map(([k, B]) => [k, () => { A[0][0] = B[0][0]; A[0][1] = B[0][1]; A[1][0] = B[1][0]; A[1][1] = B[1][1]; mi.refresh(); animate(); }]), ['▶ Animate', () => animate(), 'primary'], ['Kept lines on/off', () => { showEig = !showEig; P.draw(); }]]);
    const out = LA.readout(host);
    function animate() { let k = 0; const id = setInterval(() => { t = Math.min(1, k / 40); ts.set(t); P.draw(); if (k++ >= 40) clearInterval(id); }, 20); }
    P.onDraw = (p) => {
      const T = cur(); p.gridLines(T, C('c5') + '88', 1.2);
      const dT = M.det2(T); p.poly([[0, 0], M.apply2(T, [1, 0]), M.apply2(T, [1, 1]), M.apply2(T, [0, 1])], (dT >= 0 ? C('c3') : C('c4')) + '44', dT >= 0 ? C('c3') : C('c4'));
      if (showEig && t > 0.99) { const e = M.eig2(A); if (e.real) e.vectors.forEach((v, i) => p.lineThrough(v, C('c6'), 2, [6, 4])); }
      const ax = M.apply2(T, x);
      p.arrow([0, 0], M.apply2(T, [1, 0]), C('c1'), 'Aî'); p.arrow([0, 0], M.apply2(T, [0, 1]), C('c2'), 'Aĵ'); p.arrow([0, 0], ax, C('c4'), 'Ax', 2.5);
      LA.tex(out, `A=${M.matTex(A)},\\quad A${M.vecTex(x, 0)} = 1\\cdot${M.vecTex([A[0][0], A[1][0]])} + 2\\cdot${M.vecTex([A[0][1], A[1][1]])} = ${M.vecTex(M.apply2(A, x))},\\quad \\text{shaded square: area} \\times ${M.fmt(Math.abs(M.det2(A)))}${M.det2(A) < 0 ? '\\text{, flipped over (orange)}' : ''}${(() => { const e = M.eig2(A); return e.real ? `,\\ \\text{dashed purple: lines } A \\text{ keeps in place}` : `,\\ \\text{no line is kept in place (a rotation)}`; })()}`);
    };
    P.draw();
    return { A, P };
  };

  // ---- Linearity tester ----
  W.linearityTest = (host) => {
    const fns = {
      'Rotation by 40°': (v) => { const c = Math.cos(0.7), s = Math.sin(0.7); return [c * v[0] - s * v[1], s * v[0] + c * v[1]]; },
      'Shear (x+y, y)': (v) => [v[0] + v[1], v[1]],
      'Translation (x+1, y)': (v) => [v[0] + 1, v[1]],
      'Add 1 to every entry (x+1, y+1)': (v) => [v[0] + 1, v[1] + 1],
      'Square (x², y)': (v) => [v[0] * v[0], v[1]],
      'ReLU (max(0,x), max(0,y))': (v) => v.map((z) => Math.max(0, z)),
      'Projection onto y=x': (v) => { const m = (v[0] + v[1]) / 2; return [m, m]; },
    };
    const s = el('select'); Object.keys(fns).forEach((k) => s.appendChild(el('option', { value: k }, k)));
    host.appendChild(el('div', { class: 'controls' }, el('span', {}, 'f = '), s));
    const out = LA.readout(host); s.addEventListener('change', run);
    function run() {
      const f = fns[s.value], r = M.rng(5); let addFail = null, scFail = null;
      for (let i = 0; i < 200; i++) { const u = [r() * 6 - 3, r() * 6 - 3].map((z) => +z.toFixed(1)), v = [r() * 6 - 3, r() * 6 - 3].map((z) => +z.toFixed(1)), c = +(r() * 6 - 3).toFixed(1);
        const e1 = M.norm(M.sub(f(M.add(u, v)), M.add(f(u), f(v)))), e2 = M.norm(M.sub(f(M.scale(c, u)), M.scale(c, f(u))));
        if (e1 > 1e-9 && !addFail) addFail = { u, v }; if (e2 > 1e-9 && !scFail) scFail = { u, c }; }
      const lin = !addFail && !scFail;
      out.innerHTML = `<div>Additivity f(u+v)=f(u)+f(v): <b class="${addFail ? 'bad' : 'good'}">${addFail ? '✗ fails, e.g. u=(' + addFail.u + '), v=(' + addFail.v + ')' : '✓ holds on 200 random pairs'}</b></div><div>Homogeneity f(cu)=c·f(u): <b class="${scFail ? 'bad' : 'good'}">${scFail ? '✗ fails, e.g. u=(' + scFail.u + '), c=' + scFail.c : '✓ holds on 200 random pairs'}</b></div><div class="${lin ? 'ok' : 'warn'}">${lin ? 'Linear ⇒ representable by a 2×2 matrix (its columns are f(î), f(ĵ)).' : 'Not linear ⇒ no matrix can represent it' + (s.value.startsWith('Translation') || s.value.startsWith('Add 1') ? ' (it is affine: fix with homogeneous coordinates).' : s.value.startsWith('ReLU') ? ' — this non-linearity is exactly what gives neural nets their power.' : '.')}</div>`;
    }
    run();
  };

  // ---- Composition ----
  W.composePlay = (host) => {
    const A = [[0, -1], [1, 0]], B = [[1, 1], [0, 1]]; let order = 'AB';
    const P = new LA.Plane2D(host, { range: 4 });
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl);
    LA.matrixInput(ctl, A, () => P.draw(), 'A ='); LA.matrixInput(ctl, B, () => P.draw(), 'B =');
    const btn = LA.buttons(ctl, [['Toggle order: AB ↔ BA', () => { order = order === 'AB' ? 'BA' : 'AB'; P.draw(); }, 'primary']]);
    const out = LA.readout(host);
    P.onDraw = (p) => {
      const Cm = order === 'AB' ? M.matmul(A, B) : M.matmul(B, A); p.gridLines(Cm, C('c5') + '88', 1.2);
      const F = [[0, 0], [1, 0], [1, 0.3], [0.3, 0.3], [0.3, 1], [0, 1]].map((q) => M.apply2(Cm, q)); p.poly(F, C('c3') + '55', C('c3'));
      p.arrow([0, 0], [Cm[0][0], Cm[1][0]], C('c1'), 'col 1'); p.arrow([0, 0], [Cm[0][1], Cm[1][1]], C('c2'), 'col 2');
      const AB = M.matmul(A, B), BA = M.matmul(B, A); const same = AB.flat().every((v, i) => Math.abs(v - BA.flat()[i]) < 1e-9);
      LA.tex(out, `${order} = ${order === 'AB' ? 'A\\,(B\\,x)\\text{: first } B \\text{ then } A' : 'B\\,(A\\,x)\\text{: first } A \\text{ then } B'} = ${M.matTex(Cm)} \\qquad AB ${same ? '=' : '\\neq'} BA`);
    };
    P.draw();
  };
})(window.LA);
