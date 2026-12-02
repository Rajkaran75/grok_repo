/* Widgets part 3 (added after review): change of basis, conditioning, four subspaces, 3D least squares, PageRank, covariance, shapes. */
(function (LA) {
  const W = LA.W; const M = LA.M, el = LA.el, C = LA.color;

  // ---- Change of basis: [A]_B = B^-1 A B ----
  W.changeBasis = (host) => {
    const A = [[2, 1], [1, 2]]; const b1 = [1, 0], b2 = [0, 1];
    const P = new LA.Plane2D(host, { range: 4 });
    P.addHandle({ get: () => b1, set: (x, y) => { b1[0] = x; b1[1] = y; }, color: C('c1') });
    P.addHandle({ get: () => b2, set: (x, y) => { b2[0] = x; b2[1] = y; }, color: C('c2') });
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl); LA.matrixInput(ctl, A, () => P.draw(), 'A =');
    const btnRow = LA.buttons(ctl, [['Standard basis', () => { b1.splice(0, 2, 1, 0); b2.splice(0, 2, 0, 1); P.draw(); }], ['Find stretch-only basis', () => { const e = M.eig2(A); if (!e.real || e.defective) return; b1.splice(0, 2, ...e.vectors[0].map((v) => +(v * 1.5).toFixed(3))); b2.splice(0, 2, ...e.vectors[1].map((v) => +(v * 1.5).toFixed(3))); P.draw(); }, 'primary']]);
    // A defective A has only one eigendirection, so no basis of eigenvectors
    // exists: grey the button out (re-checked on every draw, since A is editable).
    const stretchBtn = [...btnRow.querySelectorAll('button')].find((b) => /stretch-only/.test(b.textContent));
    const DEFECTIVE_NOTE = 'Defective matrix: only one eigendirection, so no basis of eigenvectors exists.';
    const out = LA.readout(host);
    P.onDraw = (p) => {
      const e = M.eig2(A);
      if (stretchBtn) { stretchBtn.disabled = !!e.defective; stretchBtn.title = e.defective ? DEFECTIVE_NOTE : ''; }
      const B = [[b1[0], b2[0]], [b1[1], b2[1]]]; p.gridLines(B, C('c5') + '55', 1);
      p.arrow([0, 0], b1, C('c1'), 'b₁'); p.arrow([0, 0], b2, C('c2'), 'b₂');
      p.arrow([0, 0], M.apply2(A, b1), C('c1') + '88', 'Ab₁', 2); p.arrow([0, 0], M.apply2(A, b2), C('c2') + '88', 'Ab₂', 2);
      const Bi = M.inv2(B); if (!Bi) { out.innerHTML = '<span class="warn">b₁, b₂ are parallel: not a basis.</span>'; return; }
      const AB = M.matmul(Bi, M.matmul(A, B)); const diag = Math.abs(AB[0][1]) < 1e-6 && Math.abs(AB[1][0]) < 1e-6;
      LA.tex(out, `[A]_B = B^{-1}AB = ${M.matTex(B)}^{-1}${M.matTex(A)}${M.matTex(B)} = ${M.matTex(AB, 3)}\\quad ${diag ? '\\text{diagonal: in this basis } A \\text{ just scales each axis}' : ''}${e.defective ? `\\ \\text{(defective: only one eigendirection, no basis of eigenvectors)}` : ''}`);
    };
    P.draw();
  };

  // ---- Conditioning: how errors in b get amplified ----
  W.conditionPlay = (host) => {
    let eps = 0.05, noise = 0.05; const P = new LA.Plane2D(host, { range: 4 });
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl);
    LA.slider(ctl, 'angle gap ε between rows', 0.002, 1, 0.001, eps, (v) => { eps = v; P.draw(); }, (v) => (+v).toFixed(3));
    LA.slider(ctl, 'noise in b', 0, 0.2, 0.005, noise, (v) => { noise = v; P.draw(); });
    const out = LA.readout(host);
    P.onDraw = (p) => {
      const A = [[1, 1], [1, 1 + eps]], xt = [1, 1], b = M.apply2(A, xt);
      const r = M.rng(4); const sols = [];
      for (let k = 0; k < 60; k++) { const bb = [b[0] + (r() * 2 - 1) * noise, b[1] + (r() * 2 - 1) * noise]; const x = M.solve(A, bb); if (x) sols.push(x); }
      // the two lines x + y = b0 and x + (1+eps) y = b1
      p.lineThrough([1, -1], C('c1'), 2, null, [b[0], 0]); p.lineThrough([1 + eps, -1], C('c2'), 2, null, [b[1], 0]);
      sols.forEach((s) => p.dot(s, C('c4') + 'aa', 2.5)); p.dot(xt, C('c3'), 6);
      const s = M.svd(A).S, kappa = s[0] / s[1]; const spread = Math.max(...sols.map((x) => M.norm(M.sub(x, xt))));
      LA.tex(out, `A=${M.matTex(A, 3)},\\ \\kappa(A)=\\|A\\|\\,\\|A^{-1}\\|=${M.fmt(kappa, 1)}.\\ \\ \\text{Noise } \\pm${M.fmt(noise, 3)} \\text{ in } b \\Rightarrow \\text{solutions scatter up to } ${M.fmt(spread, 2)} \\text{ from the truth } (1,1).\\ \\ \\text{Rule of thumb: you lose } \\log_{10}\\kappa \\approx ${M.fmt(Math.log10(kappa), 1)} \\text{ digits.}`);
    };
    P.draw();
  };

  // ---- The four fundamental subspaces of a 2x3 matrix in one picture ----
  W.bigPicture = (host) => {
    host.classList.add('wide');
    const A = [[1, 2, 1], [2, 4, 2]];
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl); const mi = LA.matrixInput(ctl, A, () => draw(), 'A (2×3) =');
    LA.buttons(ctl, [['Rank 1', () => set([[1, 2, 1], [2, 4, 2]])], ['Rank 2', () => set([[1, 0, 1], [0, 1, 1]])], ['Rank 0', () => set([[0, 0, 0], [0, 0, 0]])]]);
    function set(B) { B.forEach((r, i) => r.forEach((v, j) => (A[i][j] = v))); mi.refresh(); draw(); }
    const row = el('div', { class: 'twocol' }); host.appendChild(row);
    const left = el('div', {}, el('h4', { html: 'Input space ℝ³ (drag to rotate): <span style="color:var(--c1)">row space C(Aᵀ)</span> ⟂ <span style="color:var(--c4)">null space N(A)</span>' }));
    const right = el('div', {}, el('h4', { html: 'Output space ℝ²: <span style="color:var(--c3)">column space C(A)</span> ⟂ <span style="color:var(--c2)">left null space N(Aᵀ)</span>' }));
    row.append(left, right);
    const V = new LA.View3D(left, { range: 2.2, height: 320 }); const P = new LA.Plane2D(right, { range: 3, height: 320 });
    const out = LA.readout(host); let sub;
    function compute() {
      const AtA = M.matmul(M.T(A), A), AAt = M.matmul(A, M.T(A)); const tol = 1e-9;
      const e3 = M.symEig(AtA), e2 = M.symEig(AAt); const r = e3.values.filter((v) => v > tol).length;
      const col = (E, k) => E.vectors.map((row) => row[k]);
      return { r, row: [...Array(r).keys()].map((k) => col(e3, k)), nul: [...Array(3 - r).keys()].map((k) => col(e3, r + k)), cs: [...Array(r).keys()].map((k) => col(e2, k)), lnul: [...Array(2 - r).keys()].map((k) => col(e2, r + k)) };
    }
    const span3 = (G, vs, color) => {
      if (vs.length === 1) { G.seg(M.scale(-2.2, vs[0]), M.scale(2.2, vs[0]), color, 3.5); }
      else if (vs.length === 2) { const [p, q] = vs; G.quad([[-1.8, -1.8], [1.8, -1.8], [1.8, 1.8], [-1.8, 1.8]].map(([s, t]) => M.add(M.scale(s, p), M.scale(t, q))), color + '40'); }
      else if (vs.length === 3) G.quad([[-2, -2, 0], [2, -2, 0], [2, 2, 0], [-2, 2, 0]], color + '22');
    };
    V.onDraw = (G) => { if (!sub) return; span3(G, sub.row, C('c1')); span3(G, sub.nul, C('c4')); A.forEach((rw, i) => G.arrow([0, 0, 0], rw.map((v) => v * 0.6), C('c1'), 'row' + (i + 1) + '×0.6', 2)); };
    P.onDraw = (p) => { if (!sub) return; if (sub.r === 2) p.poly([[-9, -9], [9, -9], [9, 9], [-9, 9]], C('c3') + '22'); if (sub.r === 1) p.lineThrough(sub.cs[0], C('c3'), 4); if (sub.lnul.length === 1) p.lineThrough(sub.lnul[0], C('c2'), 3, [8, 5]); if (sub.r === 0) p.dot([0, 0], C('c3'), 6); [0, 1, 2].forEach((j) => p.arrow([0, 0], [A[0][j], A[1][j]], C('c3') + 'aa', 'a' + (j + 1), 2)); };
    function draw() {
      sub = compute(); V.draw(); P.draw();
      LA.tex(out, `m=2,\\ n=3,\\ r=${sub.r}:\\quad \\dim C(A^T)=${sub.r},\\ \\dim N(A)=${3 - sub.r}\\ (\\text{sum}=n=3);\\quad \\dim C(A)=${sub.r},\\ \\dim N(A^T)=${2 - sub.r}\\ (\\text{sum}=m=2).${sub.nul.length ? `\\ \\ A\\,n_1 = ${M.vecTex(M.matvec(A, sub.nul[0]), 6)}` : ''}`);
      host.dataset.rank = sub.r;
    }
    draw();
  };

  // ---- Least squares in 3D: residual perpendicular to the column space ----
  W.lsq3d = (host) => {
    const a1 = [1, 1, 1], a2 = [0, 1, 2]; const b = [6, 0, 0];
    const V = new LA.View3D(host, { range: 6, height: 360 });
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl);
    const sl = (lab, i) => LA.slider(ctl, lab, -6, 8, 0.1, b[i], (v) => { b[i] = v; V.draw(); });
    sl('b₁', 0); sl('b₂', 1); sl('b₃', 2);
    const out = LA.readout(host);
    V.onDraw = (G) => {
      const A = M.T([a1, a2]); const xh = M.lstsq(A, b); const p = M.matvec(A, xh), e = M.sub(b, p);
      G.quad([[-3, -2], [5, -2], [5, 4], [-3, 4]].map(([s, t]) => M.add(M.scale(s, a1), M.scale(t, a2))), C('c3') + '30');
      G.arrow([0, 0, 0], a1, C('c1'), 'a₁', 2); G.arrow([0, 0, 0], a2, C('c2'), 'a₂', 2);
      G.arrow([0, 0, 0], b, C('fg'), 'b'); G.arrow([0, 0, 0], p, C('c3'), 'p = Ax̂'); G.arrow(p, b, C('c4'), 'e', 2.5);
      LA.tex(out, `A=[a_1\\ a_2],\\ \\hat x = ${M.vecTex(xh, 3)},\\ p=${M.vecTex(p, 3)},\\ e=b-p=${M.vecTex(e, 3)},\\ A^Te = ${M.vecTex(M.matvec(M.T(A), e), 6)}\\ (e \\perp C(A))`);
    };
    V.draw();
  };

  // ---- PageRank by power iteration on a 4-page web ----
  W.pagerank = (host) => {
    const names = ['A', 'B', 'C', 'D']; const pos = [[-2, 1.5], [2, 1.5], [2, -1.5], [-2, -1.5]];
    const links = { '0-1': 1, '0-2': 1, '1-2': 1, '2-0': 1, '3-2': 1, '3-0': 1 }; let damp = 0.85, iters = 0, r = [0.25, 0.25, 0.25, 0.25];
    const P = new LA.Plane2D(host, { range: 3.2, height: 300, grid: false });
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl);
    LA.buttons(ctl, [['Step r ← G r', () => { step(); P.draw(); }, 'primary'], ['Run 50 steps', () => { for (let i = 0; i < 50; i++) step(); P.draw(); }], ['Reset', () => { r = [0.25, 0.25, 0.25, 0.25]; iters = 0; P.draw(); }]]);
    LA.slider(ctl, 'damping d', 0.5, 0.99, 0.01, damp, (v) => { damp = v; P.draw(); });
    ctl.appendChild(el('span', { class: 'note' }, 'Click a page, then another, to toggle a link.'));
    const out = LA.readout(host); let pick = null;
    const G = () => { const n = 4, Mx = M.zeros(n, n); for (let j = 0; j < n; j++) { const outs = [0, 1, 2, 3].filter((i) => links[j + '-' + i]); for (let i = 0; i < n; i++) Mx[i][j] = outs.length ? (outs.includes(i) ? 1 / outs.length : 0) : 1 / n; } return Mx.map((row) => row.map((v) => damp * v + (1 - damp) / n)); };
    const step = () => { r = M.matvec(G(), r); iters++; };
    P.onClick = (x, y) => { const k = pos.findIndex((q) => Math.hypot(q[0] - x, q[1] - y) < 0.6); if (k < 0) return; if (pick === null) pick = k; else { if (pick !== k) { const key = pick + '-' + k; links[key] ? delete links[key] : (links[key] = 1); } pick = null; } P.draw(); };
    P.onDraw = (p) => {
      Object.keys(links).forEach((k) => { const [i, j] = k.split('-').map(Number); const a = pos[i], b = pos[j], d = M.sub(b, a), u = M.scale(1 / M.norm(d), d), nrm = [-u[1] * 0.12, u[0] * 0.12]; p.arrow(M.add(M.add(a, M.scale(0.5, u)), nrm), M.add(M.sub(b, M.scale(0.55, u)), nrm), C('muted'), null, 1.8); });
      pos.forEach((q, i) => { p.dot(q, i === pick ? C('c4') : C('c1'), 10 + 60 * r[i]); p.text(names[i] + ' ' + r[i].toFixed(3), q[0], q[1], C('fg'), -22, -18 - 60 * r[i]); });
      const Gm = G(); const E = (() => { let v = [0.25, 0.25, 0.25, 0.25]; for (let k = 0; k < 500; k++) v = M.matvec(Gm, v); return v; })();
      LA.tex(out, `G = d\\,M + \\tfrac{1-d}{n}\\mathbf{1}\\mathbf{1}^T\\ (\\text{columns sum to }1),\\ \\ r_{${iters}} = ${M.matTex([r], 3)},\\ \\ \\text{eigenvector for } \\lambda=1:\\ ${M.matTex([E], 3)}`);
      host.dataset.rank = E.map((v) => v.toFixed(6)).join(',');
    };
    P.draw();
  };

  // ---- Covariance & centering with draggable points ----
  W.covPlay = (host) => {
    const r = M.rng(12); const pts = []; for (let i = 0; i < 24; i++) { const u = M.gauss(r), v = M.gauss(r) * 0.4; pts.push([+(2 + 0.9 * u - 0.3 * v).toFixed(1), +(1.2 + 0.6 * u + 0.6 * v).toFixed(1)]); }
    let centred = false; const P = new LA.Plane2D(host, { range: 4 });
    pts.forEach((q) => P.addHandle({ get: () => (centred ? M.sub(q, mean()) : q), set: (x, y) => { const m = centred ? mean() : [0, 0]; q[0] = x + m[0]; q[1] = y + m[1]; }, color: C('c5') }));
    const mean = () => [0, 1].map((j) => pts.reduce((a, q) => a + q[j], 0) / pts.length);
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl); LA.buttons(ctl, [['Toggle centring X − μ', () => { centred = !centred; P.draw(); }, 'primary']]);
    const out = LA.readout(host);
    P.onDraw = (p) => {
      const mu = mean(), Xc = pts.map((q) => M.sub(q, mu)), n = pts.length; const S = M.matmul(M.T(Xc), Xc).map((row) => row.map((v) => v / (n - 1)));
      const c0 = centred ? [0, 0] : mu; const E = M.symEig(S);
      const ell = []; for (let i = 0; i <= 60; i++) { const t = i / 60 * 2 * Math.PI; const a = Math.sqrt(Math.max(E.values[0], 0)) * Math.cos(t), b = Math.sqrt(Math.max(E.values[1], 0)) * Math.sin(t); ell.push(M.add(c0, [E.vectors[0][0] * a + E.vectors[0][1] * b, E.vectors[1][0] * a + E.vectors[1][1] * b])); }
      p.poly(ell, C('c3') + '22', C('c3')); p.dot(c0, C('c4'), 6); p.text('μ', c0[0], c0[1], C('c4'), 8, -8);
      const corr = S[0][1] / Math.sqrt(S[0][0] * S[1][1]);
      LA.tex(out, `\\mu = ${M.vecTex(mu)},\\ \\ \\Sigma = \\tfrac{1}{n-1}(X-\\mathbf 1\\mu^T)^T(X-\\mathbf 1\\mu^T) = ${M.matTex(S, 3)},\\ \\ \\rho = ${M.fmt(corr, 3)}.\\ \\ \\text{Ellipse} = \\{\\mu + \\Sigma^{1/2}u : \\|u\\|=1\\}`);
    };
    P.draw();
  };

  // ---- Shapes of Jacobians through a chain ----
  W.shapePlay = (host) => {
    let n = 3, h = 4, m = 2;
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl);
    LA.slider(ctl, 'n = dim x', 1, 6, 1, n, (v) => { n = v; draw(); }, String); LA.slider(ctl, 'h = dim hidden', 1, 6, 1, h, (v) => { h = v; draw(); }, String); LA.slider(ctl, 'm = dim output', 1, 6, 1, m, (v) => { m = v; draw(); }, String);
    const box = el('div', { class: 'shapes' }); host.appendChild(box); const out = LA.readout(host);
    const blk = (r, c, lab, col) => { const d = el('div', { class: 'blk', style: `--r:${r};--c:${c};--col:var(--${col})` }); d.appendChild(el('span', {}, `${lab}  ${r}×${c}`)); return d; };
    function draw() {
      box.innerHTML = ''; box.append(blk(m, n, 'J_{g∘f}', 'c3'), el('span', { class: 'op' }, '='), blk(m, h, 'J_g', 'c1'), el('span', { class: 'op' }, '·'), blk(h, n, 'J_f', 'c2'));
      LA.tex(out, `x\\in\\mathbb{R}^{${n}} \\xrightarrow{f} \\mathbb{R}^{${h}} \\xrightarrow{g} \\mathbb{R}^{${m}}:\\quad \\underbrace{J_{g\\circ f}}_{${m}\\times${n}} = \\underbrace{J_g}_{${m}\\times${h}}\\,\\underbrace{J_f}_{${h}\\times${n}}.\\ \\ ${m === 1 ? '\\text{Scalar loss: } \\nabla_x L = J_f^T\\,\\nabla_h L \\in \\mathbb{R}^{' + n + '} \\text{ (backprop multiplies by transposes, right to left).}' : '\\text{Inner dimensions must match: the chain rule is matrix multiplication.}'}`);
    }
    draw();
  };

  // ---- Broadcasting X @ W + b ----
  W.broadcastPlay = (host) => {
    let n = 4, d = 3, k = 2;
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl);
    LA.slider(ctl, 'batch n', 1, 6, 1, n, (v) => { n = v; draw(); }, String); LA.slider(ctl, 'features d', 1, 5, 1, d, (v) => { d = v; draw(); }, String); LA.slider(ctl, 'units k', 1, 5, 1, k, (v) => { k = v; draw(); }, String);
    const box = el('div', { class: 'shapes' }); host.appendChild(box); const out = LA.readout(host);
    const blk = (r, c, lab, col, ghost) => { const dd = el('div', { class: 'blk' + (ghost ? ' ghost' : ''), style: `--r:${r};--c:${c};--col:var(--${col})` }); dd.appendChild(el('span', {}, `${lab}  ${r}×${c}`)); return dd; };
    function draw() {
      box.innerHTML = ''; box.append(blk(n, d, 'X', 'c5'), el('span', { class: 'op' }, '@'), blk(d, k, 'W', 'c1'), el('span', { class: 'op' }, '+'), blk(1, k, 'b', 'c2'), el('span', { class: 'op' }, '→ (b stretched) '), blk(n, k, 'b', 'c2', true), el('span', { class: 'op' }, '='), blk(n, k, 'H', 'c3'));
      LA.tex(out, `(${n}\\times${d})(${d}\\times${k}) = ${n}\\times${k};\\ \\ b \\text{ has shape } (${k},) \\text{ and is broadcast across the } ${n} \\text{ rows: } H_{ij} = \\textstyle\\sum_l X_{il}W_{lj} + b_j.`);
    }
    draw();
  };
})(window.LA);
