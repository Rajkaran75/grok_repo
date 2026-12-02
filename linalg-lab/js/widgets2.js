/* Widgets part 2: elimination, determinants, inverses, subspaces, geometry, eigen, SVD, PCA, optimisation, ML capstones. */
(function (LA) {
  const W = LA.W; const M = LA.M, el = LA.el, C = LA.color;
  const frac = (x) => M.fmt(x, 3);

  // ---- Gaussian elimination stepper (accumulates P, L, U) ----
  W.elimination = (host) => {
    const A0 = [[2, 1, -1, 8], [-3, -1, 2, -11], [-2, 1, 2, -3]]; // classic: x=2,y=3,z=-1
    let A, L, perm, steps, k;
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl);
    LA.matrixInput(ctl, A0, () => reset(), '[A | b] =');
    LA.buttons(ctl, [['Next step ▶', () => step(), 'primary'], ['Run all', () => { while (step()); }], ['Reset', () => reset()]]);
    const view = el('div', { class: 'elim' }); host.appendChild(view);
    const lu = el('div', { class: 'elim' }); host.appendChild(lu);
    const log = el('ol', { class: 'elimlog' }); host.appendChild(log);
    function plan() {
      const ops = []; const n = 3; const T = A0.map((r) => r.slice());
      for (let c = 0; c < n; c++) {
        let p = c; for (let i = c + 1; i < n; i++) if (Math.abs(T[i][c]) > Math.abs(T[p][c])) p = i;
        if (Math.abs(T[p][c]) < 1e-12) { ops.push({ type: 'singular', c }); return ops; }
        if (p !== c) { ops.push({ type: 'swap', i: c, j: p }); [T[c], T[p]] = [T[p], T[c]]; }
        for (let i = c + 1; i < n; i++) { const f = T[i][c] / T[c][c]; ops.push({ type: 'elim', i, c, f }); for (let j = 0; j <= n; j++) T[i][j] -= f * T[c][j]; }
      }
      ops.push({ type: 'back' }); return ops;
    }
    function reset() { A = A0.map((r) => r.slice()); L = M.eye(3); perm = [0, 1, 2]; steps = plan(); k = 0; log.innerHTML = ''; render(); }
    function step() {
      if (k >= steps.length) return false; const s = steps[k++]; let msg;
      if (s.type === 'swap') { [A[s.i], A[s.j]] = [A[s.j], A[s.i]]; [perm[s.i], perm[s.j]] = [perm[s.j], perm[s.i]]; for (let c = 0; c < s.i; c++) [L[s.i][c], L[s.j][c]] = [L[s.j][c], L[s.i][c]]; msg = `Swap R${s.i + 1} ↔ R${s.j + 1} (partial pivoting: use the largest pivot for stability; recorded in P)`; }
      else if (s.type === 'elim') { for (let j = 0; j < 4; j++) A[s.i][j] -= s.f * A[s.c][j]; L[s.i][s.c] = s.f; msg = `R${s.i + 1} ← R${s.i + 1} − (${frac(s.f)})·R${s.c + 1}; store multiplier ℓ${s.i + 1}${s.c + 1} = ${frac(s.f)} in L`; }
      else if (s.type === 'singular') { msg = `No non-zero pivot in column ${s.c + 1}: A is singular, so there is no unique solution.`; }
      else { const Am = A0.map((r) => r.slice(0, 3)); const x = M.solve(Am, A0.map((r) => r[3])); const U = A.map((r) => r.slice(0, 3)); const PA = perm.map((i) => Am[i]); const err = Math.max(...M.matmul(L, U).flat().map((v, q) => Math.abs(v - PA.flat()[q])));
        msg = x ? `Back-substitution on U: x = ${frac(x[0])}, y = ${frac(x[1])}, z = ${frac(x[2])}. Check A·x − b = [${M.sub(M.matvec(Am, x), A0.map((r) => r[3])).map((v) => frac(v)).join(', ')}], max|LU − PA| = ${err.toExponential(1)}` : 'Singular.'; host.dataset.luerr = err; }
      log.appendChild(el('li', {}, msg)); render(); return k < steps.length;
    }
    function render() {
      LA.tex(view, `\\left[\\begin{array}{ccc|c}${A.map((r) => r.map((v) => frac(v)).join(' & ')).join(' \\\\ ')}\\end{array}\\right]`, true);
      const P = perm.map((i) => [0, 1, 2].map((j) => (j === i ? 1 : 0)));
      LA.tex(lu, `P=${M.matTex(P, 0)},\\quad L=${M.matTex(L, 3)},\\quad U=${M.matTex(A.map((r) => r.slice(0, 3)), 3)}\\quad (PA = LU \\text{ when finished})`, true);
    }
    reset();
  };

  // ---- Determinant as signed area ----
  W.determinantPlay = (host) => {
    const A = [[2, 0.5], [0.5, 1.5]]; const P = new LA.Plane2D(host, { range: 4 });
    P.addHandle({ get: () => [A[0][0], A[1][0]], set: (x, y) => { A[0][0] = x; A[1][0] = y; mi.refresh(); }, color: C('c1') });
    P.addHandle({ get: () => [A[0][1], A[1][1]], set: (x, y) => { A[0][1] = x; A[1][1] = y; mi.refresh(); }, color: C('c2') });
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl); const mi = LA.matrixInput(ctl, A, () => P.draw(), 'A =');
    const out = LA.readout(host);
    P.onDraw = (p) => {
      const d = M.det2(A), c1 = [A[0][0], A[1][0]], c2 = [A[0][1], A[1][1]];
      p.poly([[0, 0], [1, 0], [1, 1], [0, 1]], C('grid'), C('muted'));
      p.poly([[0, 0], c1, M.add(c1, c2), c2], (d >= 0 ? C('c3') : C('c4')) + '55', d >= 0 ? C('c3') : C('c4'));
      p.arrow([0, 0], c1, C('c1'), 'a₁'); p.arrow([0, 0], c2, C('c2'), 'a₂');
      const ctr = M.scale(0.5, M.add(c1, c2)); p.text('area ×' + M.fmt(Math.abs(d)), ctr[0], ctr[1], C('fg'), -30, 0);
      LA.tex(out, `\\det A = a_{11}a_{22}-a_{12}a_{21} = ${M.fmt(A[0][0])}\\cdot${M.fmt(A[1][1])} - ${M.fmt(A[0][1])}\\cdot${M.fmt(A[1][0])} = ${M.fmt(d, 3)}\\quad ${Math.abs(d) < 1e-9 ? '\\Rightarrow\\text{ squashed flat: not invertible}' : d < 0 ? '\\Rightarrow\\text{ orientation flipped}' : '\\Rightarrow\\text{ orientation preserved}'}`);
    };
    P.draw();
  };

  // ---- Inverse: do & undo ----
  W.inversePlay = (host) => {
    const A = [[1, 1], [-0.5, 1]]; let t = 0; const P = new LA.Plane2D(host, { range: 4 });
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl); LA.matrixInput(ctl, A, () => P.draw(), 'A =');
    const ts = LA.slider(ctl, '0: x, 1: Ax, 2: A⁻¹Ax', 0, 2, 0.01, t, (v) => { t = v; P.draw(); });
    LA.buttons(ctl, [['▶ Play', () => { let k = 0; const id = setInterval(() => { t = k / 40; ts.set(t); P.draw(); if (k++ >= 80) clearInterval(id); }, 20); }, 'primary'], ['Make singular', () => { A[0][0] = 1; A[0][1] = 2; A[1][0] = 0.5; A[1][1] = 1; host.querySelectorAll('.matin input').forEach((inp, i) => (inp.value = [1, 2, 0.5, 1][i])); P.draw(); }]]);
    const out = LA.readout(host);
    const lerp = (X, Y, u) => X.map((r, i) => r.map((v, j) => v + (Y[i][j] - v) * u));
    P.onDraw = (p) => {
      const I = M.eye(2), Ai = M.inv2(A); let T;
      if (t <= 1) T = lerp(I, A, t); else T = Ai ? lerp(A, I, t - 1) : A;
      p.gridLines(T, C('c5') + '88', 1.2);
      const F = [[0, 0], [1, 0], [1, 0.3], [0.3, 0.3], [0.3, 1], [0, 1]].map((q) => M.apply2(T, q)); p.poly(F, C('c3') + '55', C('c3'));
      LA.tex(out, Ai ? `A^{-1} = \\frac{1}{\\det A}\\begin{bmatrix} d & -b \\\\ -c & a\\end{bmatrix} = ${M.matTex(Ai, 3)},\\qquad A^{-1}A = ${M.matTex(M.matmul(Ai, A))}` : `\\det A = 0:\\ \\text{the plane collapses onto a line. Many inputs map to the same output, so no inverse exists.}`);
    };
    P.draw();
  };

  // ---- Column space & null space (2x2 and rank) ----
  W.subspacePlay = (host) => {
    const A = [[1, 2], [0.5, 1]]; const P = new LA.Plane2D(host, { range: 4 });
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl); const mi = LA.matrixInput(ctl, A, () => P.draw(), 'A =');
    LA.buttons(ctl, [['Rank 2 example', () => set([[2, 1], [1, 2]])], ['Rank 1 example', () => set([[1, 2], [0.5, 1]])], ['Rank 0 (zero)', () => set([[0, 0], [0, 0]])]]);
    function set(B) { B.forEach((r, i) => r.forEach((v, j) => (A[i][j] = v))); mi.refresh(); P.draw(); }
    const out = LA.readout(host); const pts = []; const r = M.rng(3); for (let i = 0; i < 120; i++) pts.push([r() * 6 - 3, r() * 6 - 3]);
    P.onDraw = (p) => {
      const d = M.det2(A), c1 = [A[0][0], A[1][0]], c2 = [A[0][1], A[1][1]]; const nz = (v) => Math.hypot(...v) > 1e-9;
      const rank = Math.abs(d) > 1e-9 ? 2 : nz(c1) || nz(c2) ? 1 : 0;
      pts.forEach((q) => p.dot(M.apply2(A, q), C('c3') + '99', 2.5));
      let ns = '';
      if (rank === 1) { p.lineThrough(nz(c1) ? c1 : c2, C('c1'), 3); const r1 = nz(A[0]) ? A[0] : A[1]; const n = [-r1[1], r1[0]]; p.lineThrough(n, C('c4'), 3, [8, 5]); p.lineThrough(r1, C('c2'), 2, [2, 5]); ns = `N(A) = \\text{span}${M.vecTex(n)}\\ (\\text{dashed}),\\ C(A^T)=\\text{row space} \\perp N(A)`; }
      LA.tex(out, `\\operatorname{rank} A = ${rank}:\\quad \\dim C(A) = ${rank},\\ \\dim N(A) = 2 - ${rank} = ${2 - rank}. \\quad ${rank === 2 ? 'C(A)=\\mathbb{R}^2,\\ N(A)=\\{0\\}' : rank === 0 ? 'C(A)=\\{0\\},\\ N(A)=\\mathbb{R}^2' : ns}`);
    };
    P.draw();
  };

  // ---- Dot product, angle, cosine similarity ----
  W.dotPlay = (host) => {
    const a = [3, 1], b = [1, 2.5]; const P = new LA.Plane2D(host, { range: 4.5 });
    P.addHandle({ get: () => a, set: (x, y) => { a[0] = x; a[1] = y; }, color: C('c1') });
    P.addHandle({ get: () => b, set: (x, y) => { b[0] = x; b[1] = y; }, color: C('c2') });
    const out = LA.readout(host);
    P.onDraw = (p) => {
      const d = M.dot(a, b), na = M.norm(a), nb = M.norm(b), cos = d / (na * nb || 1), proj = M.scale(d / (na * na || 1), a);
      p.lineThrough(a, C('grid'), 1); p.seg(b, proj, C('muted'), 1.5, [4, 4]); p.arrow([0, 0], proj, C('c3'), 'proj', 5);
      p.arrow([0, 0], a, C('c1'), 'a'); p.arrow([0, 0], b, C('c2'), 'b');
      LA.tex(out, `a\\cdot b = ${M.fmt(a[0], 1)}\\cdot${M.fmt(b[0], 1)} + ${M.fmt(a[1], 1)}\\cdot${M.fmt(b[1], 1)} = ${M.fmt(d)},\\ \\ \\|a\\|=${M.fmt(na)},\\ \\|b\\|=${M.fmt(nb)},\\ \\ \\cos\\theta = ${M.fmt(cos, 3)},\\ \\theta = ${M.fmt(Math.acos(Math.max(-1, Math.min(1, cos))) * 180 / Math.PI, 1)}^\\circ ${Math.abs(d) < 0.05 ? '\\ (\\perp)' : ''}`);
    };
    P.draw();
  };

  // ---- Projection onto a line ----
  W.projectionPlay = (host) => {
    const a = [3, 1], b = [1, 3]; const P = new LA.Plane2D(host, { range: 4.5 });
    P.addHandle({ get: () => a, set: (x, y) => { a[0] = x; a[1] = y; }, color: C('c1') });
    P.addHandle({ get: () => b, set: (x, y) => { b[0] = x; b[1] = y; }, color: C('c2') });
    const out = LA.readout(host);
    P.onDraw = (p) => {
      const aa = M.dot(a, a) || 1, xhat = M.dot(a, b) / aa, pr = M.scale(xhat, a), e = M.sub(b, pr);
      const Pm = [[a[0] * a[0] / aa, a[0] * a[1] / aa], [a[1] * a[0] / aa, a[1] * a[1] / aa]];
      p.lineThrough(a, C('c1') + '66', 2); p.arrow(pr, b, C('c4'), 'e = b − p', 2.5); p.arrow([0, 0], pr, C('c3'), 'p'); p.arrow([0, 0], a, C('c1'), 'a'); p.arrow([0, 0], b, C('c2'), 'b');
      const u = M.scale(0.35 / Math.hypot(...a), a), v = M.scale(0.35 / (Math.hypot(...e) || 1), e); p.poly([pr, M.add(pr, u), M.add(M.add(pr, u), v), M.add(pr, v)], null, C('muted'));
      LA.tex(out, `\\hat x = \\frac{a^Tb}{a^Ta} = ${M.fmt(xhat, 3)},\\ p = \\hat x a = ${M.vecTex(pr)},\\ P = \\frac{aa^T}{a^Ta} = ${M.matTex(Pm, 3)},\\ a^T e = ${M.fmt(M.dot(a, e), 6)}`);
    };
    P.draw();
  };

  // ---- Least squares line fit ----
  W.leastSquares = (host) => {
    const pts = [[-3, -1.6], [-2, -1.4], [-1, 0.2], [0, 0.4], [1, 1.6], [2, 1.5], [3, 3.1]];
    const P = new LA.Plane2D(host, { range: 4.5 });
    pts.forEach((q) => P.addHandle({ get: () => q, set: (x, y) => { q[0] = x; q[1] = y; }, color: C('c2') }));
    P.onClick = (x, y) => { const q = [Math.round(x * 10) / 10, Math.round(y * 10) / 10]; pts.push(q); P.addHandle({ get: () => q, set: (a, b) => { q[0] = a; q[1] = b; }, color: C('c2') }); P.draw(); };
    let showSq = true; const ctl = el('div', { class: 'controls' }); host.appendChild(ctl);
    LA.buttons(ctl, [['Toggle squared errors', () => { showSq = !showSq; P.draw(); }]]); ctl.appendChild(el('span', { class: 'note' }, 'Click empty space to add a point; drag points to move them.'));
    const out = LA.readout(host);
    P.onDraw = (p) => {
      const X = pts.map((q) => [1, q[0]]), y = pts.map((q) => q[1]); const th = M.lstsq(X, y);
      if (!th) { out.textContent = 'Need at least two distinct x values.'; return; }
      const [c, m] = th; p.seg([-10, c - 10 * m], [10, c + 10 * m], C('c1'), 2.5);
      let sse = 0; pts.forEach(([x, yy]) => { const yh = c + m * x, r = yy - yh; sse += r * r; if (showSq) { const s = Math.abs(r); p.poly([[x, yh], [x + (r > 0 ? -s : s) * 0, yy], [x - s, yy], [x - s, yh]], C('c4') + '22', C('c4') + '88'); } p.seg([x, yh], [x, yy], C('c4'), 1.5); });
      LA.tex(out, `X^TX\\hat\\theta = X^Ty \\Rightarrow \\hat\\theta = ${M.vecTex(th, 3)}:\\ \\ y \\approx ${M.fmt(c, 3)} + ${M.fmt(m, 3)}x,\\ \\ \\text{SSE} = \\|y - X\\hat\\theta\\|^2 = ${M.fmt(sse, 3)},\\ \\ n=${pts.length}`);
    };
    P.draw();
  };

  // ---- Gram-Schmidt in 3D ----
  W.gramSchmidt = (host) => {
    const Vs = [[2, 0.5, 0.3], [1, 1.5, 0.2], [0.5, 0.8, 1.6]]; let stage = 0;
    const V = new LA.View3D(host, { range: 2.5 });
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl); const mi = LA.matrixInput(ctl, Vs, () => V.draw(), 'rows = v₁, v₂, v₃');
    LA.buttons(ctl, [['Next step ▶', () => { stage = (stage + 1) % 4; V.draw(); }, 'primary'], ['Reset', () => { stage = 0; V.draw(); }]]);
    const out = LA.readout(host);
    V.onDraw = (G) => {
      const q = []; const steps = [];
      for (let i = 0; i < 3; i++) { let w = Vs[i].slice(); for (let j = 0; j < q.length; j++) { const r = M.dot(q[j], Vs[i]); w = M.sub(w, M.scale(r, q[j])); } const n = M.norm(w); q.push(n > 1e-9 ? M.scale(1 / n, w) : [0, 0, 0]); steps.push(w); }
      const cols = [C('c1'), C('c2'), C('c4')];
      Vs.forEach((v, i) => G.arrow([0, 0, 0], v, cols[i] + (i < stage ? '55' : ''), 'v' + (i + 1), 2));
      for (let i = 0; i < stage; i++) G.arrow([0, 0, 0], q[i], C('c3'), 'q' + (i + 1), 4);
      if (stage > 0 && stage <= 3) { const i = stage - 1; G.seg(Vs[i], steps[i], C('muted'), 1, [4, 3]); }
      const Q = M.T(q), R = M.matmul(M.T(Q), M.T(Vs));
      const msgs = ['Start: three independent vectors (drag to rotate).', 'q_1 = v_1/\\|v_1\\|', 'w_2 = v_2 - (q_1^Tv_2)q_1,\\ q_2 = w_2/\\|w_2\\|', 'w_3 = v_3 - (q_1^Tv_3)q_1 - (q_2^Tv_3)q_2,\\ q_3 = w_3/\\|w_3\\|'];
      LA.tex(out, `${msgs[stage]} \\qquad ${stage === 3 ? `A=[v_1\\,v_2\\,v_3]=QR,\\ R=${M.matTex(R)},\\ Q^TQ=${M.matTex(M.matmul(M.T(Q), Q))}` : ''}`);
    };
    V.draw();
  };

  // ---- Eigenvectors: sweep a unit vector ----
  W.eigenPlay = (host) => {
    const A = [[2, 1], [1, 2]]; let ang = 0.3, run = false; const P = new LA.Plane2D(host, { range: 4 });
    const xv = () => [Math.cos(ang), Math.sin(ang)];
    P.addHandle({ get: xv, set: (x, y) => { ang = Math.atan2(y, x); }, color: C('c1'), snap: false });
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl); const mi = LA.matrixInput(ctl, A, () => P.draw(), 'A =');
    LA.buttons(ctl, [['▶ Sweep x around the circle', () => { if (run) return; run = true; let k = 0; const id = setInterval(() => { ang += 0.02; P.draw(); if (++k > 315) { clearInterval(id); run = false; } }, 16); }, 'primary'], ['Symmetric', () => set([[2, 1], [1, 2]])], ['Shear', () => set([[1, 1], [0, 1]])], ['Rotation (complex λ)', () => set([[0, -1], [1, 0]])], ['Stretch', () => set([[3, 0], [0, 0.5]])]]);
    function set(B) { B.forEach((r, i) => r.forEach((v, j) => (A[i][j] = v))); mi.refresh(); P.draw(); }
    const out = LA.readout(host);
    P.onDraw = (p) => {
      const c = p.ctx; c.strokeStyle = C('muted'); c.setLineDash([3, 4]); c.beginPath(); c.arc(...p.toPx(0, 0), p.s, 0, 7); c.stroke(); c.setLineDash([]);
      const e = M.eig2(A); if (e.real) e.vectors.forEach((v, i) => p.lineThrough(v, (i ? C('c2') : C('c3')) + '88', 2));
      const x = xv(), Ax = M.apply2(A, x), cross = x[0] * Ax[1] - x[1] * Ax[0]; const aligned = Math.abs(cross) < 0.06 * Math.max(1, M.norm(Ax));
      p.arrow([0, 0], Ax, aligned ? C('c4') : C('c2'), 'Ax', aligned ? 5 : 3); p.arrow([0, 0], x, C('c1'), 'x');
      const cp = 'p(\\lambda)=\\lambda^2-(\\operatorname{tr}A)\\lambda+\\det A';
      LA.tex(out, `${cp}=\\lambda^2-${M.fmt(A[0][0] + A[1][1])}\\lambda+${M.fmt(M.det2(A))}\\ \\Rightarrow\\ ${e.real ? `\\lambda_1=${M.fmt(e.values[0], 3)},\\ \\lambda_2=${M.fmt(e.values[1], 3)}${e.defective ? `\\ \\text{— only one eigendirection (defective matrix: no basis of eigenvectors)}` : ''}` : `\\lambda = ${M.fmt(e.re)} \\pm ${M.fmt(e.im)}i\\ (\\text{no real eigenvector: every direction turns})`} ${aligned ? `\\quad \\textbf{Ax}\\parallel\\textbf{x}:\\ Ax = ${M.fmt(M.dot(Ax, x), 3)}\\,x` : ''}`);
    };
    P.draw();
  };

  // ---- Powers of A / power iteration ----
  W.powerPlay = (host) => {
    const A = [[0.9, 0.3], [0.1, 0.7]]; let x0 = [-2.5, 3]; const P = new LA.Plane2D(host, { range: 4 });
    P.addHandle({ get: () => x0, set: (a, b) => { x0 = [a, b]; }, color: C('c1') });
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl); LA.matrixInput(ctl, A, () => P.draw(), 'A =');
    let K = 12; LA.slider(ctl, 'steps k', 1, 40, 1, K, (v) => { K = v; P.draw(); }, (v) => String(v));
    const out = LA.readout(host);
    P.onDraw = (p) => {
      const e = M.eig2(A); if (e.real) e.vectors.forEach((v, i) => p.lineThrough(v, (i ? C('c2') : C('c3')) + '99', 2));
      let x = x0.slice(); const path = [x];
      for (let k = 0; k < K; k++) { x = M.apply2(A, x); path.push(x); }
      for (let k = 1; k < path.length; k++) p.seg(path[k - 1], path[k], C('c4'), 1.5);
      path.forEach((q, i) => p.dot(q, i === 0 ? C('c1') : C('c4'), i === path.length - 1 ? 5 : 3));
      const dir = M.scale(1 / (M.norm(x) || 1), x);
      LA.tex(out, e.real ? `A = S\\Lambda S^{-1},\\ A^k = S\\Lambda^kS^{-1},\\ \\lambda = ${M.fmt(e.values[0], 3)}, ${M.fmt(e.values[1], 3)}.\\ \\ A^{${K}}x_0/\\|A^{${K}}x_0\\| = ${M.vecTex(dir, 3)}\\ \\to\\ \\pm${M.vecTex(e.vectors[0], 3)}\\ (\\text{dominant eigenvector})` : '\\text{Complex eigenvalues: the iterates spiral.}');
    };
    P.draw();
  };

  // ---- Quadratic forms / positive definiteness ----
  W.quadForm = (host) => {
    const S = [[2, 0.8], [0.8, 1]]; const P = new LA.Plane2D(host, { range: 3, grid: false });
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl);
    const sl = (lab, i, j, mn, mx) => LA.slider(ctl, lab, mn, mx, 0.05, S[i][j], (v) => { S[i][j] = v; if (i !== j) S[j][i] = v; P.draw(); });
    sl('a = s₁₁', 0, 0, -3, 3); sl('b = s₁₂ = s₂₁', 0, 1, -3, 3); sl('c = s₂₂', 1, 1, -3, 3);
    const out = LA.readout(host);
    P.onDraw = (p) => {
      const c = p.ctx, step = 6; const f = (x, y) => S[0][0] * x * x + 2 * S[0][1] * x * y + S[1][1] * y * y;
      let lo = Infinity, hi = -Infinity; const vals = [];
      for (let py = 0; py < p.h; py += step) for (let px = 0; px < p.w; px += step) { const [x, y] = p.fromPx(px, py); const v = f(x, y); vals.push([px, py, v]); lo = Math.min(lo, v); hi = Math.max(hi, v); }
      const m = Math.max(Math.abs(lo), Math.abs(hi)); vals.forEach(([px, py, v]) => { c.fillStyle = LA.heat(v, -m, m); c.fillRect(px, py, step, step); });
      p.gridLines(undefined, C('grid'), 0.5); p.axes();
      const E = M.symEig(S); const l0 = E.values[0], l1 = E.values[1], eps = 1e-9;
      const cl2 = l1 > eps ? 'positive definite (bowl: unique minimum)' : l1 > -eps ? (l0 > eps ? 'positive semidefinite (flat valley)' : 'zero form') : l0 < -eps ? 'negative definite (dome)' : l0 <= eps ? 'negative semidefinite' : 'indefinite (saddle)';
      [0, 1].forEach((k) => { const v = [E.vectors[0][k], E.vectors[1][k]]; p.arrow([0, 0], M.scale(1.5, v), k ? C('c2') : C('c1'), 'q' + (k + 1) + ' (λ=' + M.fmt(E.values[k]) + ')'); });
      LA.tex(out, `f(x)=x^TSx = ${M.fmt(S[0][0])}x_1^2 + ${M.fmt(2 * S[0][1])}x_1x_2 + ${M.fmt(S[1][1])}x_2^2,\\ \\ \\lambda(S) = ${M.fmt(E.values[0], 3)}, ${M.fmt(E.values[1], 3)},\\ \\det S = ${M.fmt(M.det2(S), 3)}\\ \\Rightarrow\\ \\text{${cl2}}`);
    };
    P.draw();
  };

  // ---- SVD geometry: circle -> ellipse ----
  W.svdGeometry = (host) => {
    const A = [[1.5, 1], [0.3, 1.2]]; let stage = 3; const P = new LA.Plane2D(host, { range: 3.5 });
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl); LA.matrixInput(ctl, A, () => P.draw(), 'A =');
    const st = LA.slider(ctl, 'stage: x → Vᵀx → ΣVᵀx → UΣVᵀx', 0, 3, 1, stage, (v) => { stage = v; P.draw(); }, (v) => ['x', 'Vᵀx', 'ΣVᵀx', 'UΣVᵀx = Ax'][v]);
    const out = LA.readout(host);
    P.onDraw = (p) => {
      const { U, S, V } = M.svd(A); const Vt = M.T(V), Sg = [[S[0], 0], [0, S[1]]];
      const mats = [M.eye(2), Vt, M.matmul(Sg, Vt), M.matmul(U, M.matmul(Sg, Vt))]; const T = mats[stage];
      const circ = []; for (let i = 0; i <= 80; i++) { const a = i / 80 * 2 * Math.PI; circ.push(M.apply2(T, [Math.cos(a), Math.sin(a)])); }
      p.poly(circ, C('c3') + '33', C('c3'));
      p.arrow([0, 0], M.apply2(T, [V[0][0], V[1][0]]), C('c1'), stage === 3 ? 'σ₁u₁' : 'v₁'); p.arrow([0, 0], M.apply2(T, [V[0][1], V[1][1]]), C('c2'), stage === 3 ? 'σ₂u₂' : 'v₂');
      LA.tex(out, `A = U\\Sigma V^T,\\ \\ U=${M.matTex(U, 3)},\\ \\Sigma=${M.matTex(Sg, 3)},\\ V^T=${M.matTex(Vt, 3)}`);
    };
    P.draw();
  };

  // ---- SVD image compression ----
  W.svdImage = async (host) => {
    host.classList.add('wide');
    const N = 128; let img = await LA.imagePixels('assets/img_a.png', N), svd, k = 10;
    const row = el('div', { class: 'imgrow' }); host.appendChild(row);
    const mk = (cap) => { const c = el('canvas', { width: N, height: N, class: 'pix' }); row.appendChild(el('figure', {}, c, el('figcaption', { html: cap }))); return c; };
    const c0 = mk('original (rank ≤ 128)'), c1 = mk('<b>rank-k approximation</b>'), c2 = el('canvas', { class: 'spectrum' }); row.appendChild(el('figure', {}, c2, el('figcaption', {}, 'singular values σᵢ (log scale)')));
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl);
    const ks = LA.slider(ctl, 'rank k', 1, N, 1, k, (v) => { k = v; render(); }, (v) => String(v));
    const btns = el('div', { class: 'btnrow' }); ctl.appendChild(btns);
    const fileIn = el('input', { type: 'file', accept: 'image/*', style: 'display:none' });
    fileIn.addEventListener('change', async () => { const f = fileIn.files[0]; if (!f) return; const im = new Image(); im.onload = async () => { img = await LA.imagePixels(im, N); prep(); }; im.src = URL.createObjectURL(f); });
    btns.append(el('label', { class: 'btn ghost' }, 'Use my image…', fileIn), el('button', { class: 'btn', onclick: async () => { img = await LA.imagePixels('assets/img_b.png', N); prep(); } }, 'Try image 2'));
    const out = LA.readout(host);
    let G;
    function prep() {
      G = []; for (let i = 0; i < N; i++) { const r = []; for (let j = 0; j < N; j++) { const q = (i * N + j) * 4; r.push((0.299 * img.data[q] + 0.587 * img.data[q + 1] + 0.114 * img.data[q + 2]) / 255); } G.push(r); }
      const t0 = performance.now(); svd = M.svd(G); svd.ms = performance.now() - t0; render();
    }
    function render() {
      const id0 = new ImageData(N, N), id1 = new ImageData(N, N); let err = 0, tot = 0;
      for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
        let s = 0; for (let r = 0; r < k; r++) s += svd.U[i][r] * svd.S[r] * svd.V[j][r];
        const q = (i * N + j) * 4, g = G[i][j]; err += (g - s) ** 2; tot += g * g;
        id0.data[q] = id0.data[q + 1] = id0.data[q + 2] = g * 255; id0.data[q + 3] = 255;
        id1.data[q] = id1.data[q + 1] = id1.data[q + 2] = Math.max(0, Math.min(255, s * 255)); id1.data[q + 3] = 255;
      }
      c0.getContext('2d').putImageData(id0, 0, 0); c1.getContext('2d').putImageData(id1, 0, 0);
      const dpr = window.devicePixelRatio || 1, w = 220, h = 128; c2.width = w * dpr; c2.height = h * dpr; c2.style.width = w + 'px'; c2.style.height = h + 'px'; const x = c2.getContext('2d'); x.setTransform(dpr, 0, 0, dpr, 0, 0); x.clearRect(0, 0, w, h);
      const lmax = Math.log10(svd.S[0]), lmin = Math.log10(Math.max(svd.S[N - 1], 1e-6));
      svd.S.forEach((s, i) => { const y = h - (Math.log10(Math.max(s, 1e-6)) - lmin) / (lmax - lmin || 1) * (h - 6); x.fillStyle = i < k ? C('c1') : C('muted'); x.fillRect(i / N * w, y, Math.max(1, w / N - 0.3), h - y); });
      const tailE = svd.S.slice(k).reduce((a, s) => a + s * s, 0), allE = svd.S.reduce((a, s) => a + s * s, 0);
      LA.tex(out, `A_k=\\sum_{i=1}^{${k}}\\sigma_i u_i v_i^T:\\ \\text{storage } ${k}(128+128+1)=${k * 257}\\ \\text{vs } 128^2=16384\\ (${(100 * k * 257 / 16384).toFixed(1)}\\%),\\ \\ \\frac{\\|A-A_k\\|_F}{\\|A\\|_F}=${Math.sqrt(err / tot).toFixed(4)} \\ \\big(=\\sqrt{\\textstyle\\sum_{i>k}\\sigma_i^2/\\sum\\sigma_i^2}=${Math.sqrt(tailE / allE).toFixed(4)}\\big)`);
      host.dataset.relerr = Math.sqrt(err / tot).toFixed(6); host.dataset.tailerr = Math.sqrt(tailE / allE).toFixed(6); host.dataset.svdms = svd.ms.toFixed(0);
    }
    prep();
  };

  // ---- PCA on a draggable point cloud ----
  W.pcaPlay = (host) => {
    let corr = 0.8, rot = 0.5, n = 60, seed = 4; const P = new LA.Plane2D(host, { range: 4 }); let X = [];
    function gen() { const r = M.rng(seed), c = Math.cos(rot), s = Math.sin(rot), sy = 1 - corr; X = []; for (let i = 0; i < n; i++) { const u = M.gauss(r) * 1.4, v = M.gauss(r) * 1.4 * sy; X.push([+(c * u - s * v + 0.5).toFixed(2), +(s * u + c * v + 0.3).toFixed(2)]); } P.handles = X.map((q) => ({ get: () => q, set: (a, b) => { q[0] = a; q[1] = b; }, color: C('c5'), visible: false })); }
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl);
    LA.slider(ctl, 'spread ratio', 0.05, 1, 0.01, 1 - corr, (v) => { corr = 1 - v; gen(); P.draw(); });
    LA.slider(ctl, 'angle', -1.5, 1.5, 0.01, rot, (v) => { rot = v; gen(); P.draw(); });
    let proj = false; LA.buttons(ctl, [['Toggle projection onto PC1', () => { proj = !proj; P.draw(); }, 'primary'], ['New sample', () => { seed++; gen(); P.draw(); }]]);
    ctl.appendChild(el('span', { class: 'note' }, 'Drag any point (e.g. make an outlier) and watch the components move.'));
    const out = LA.readout(host);
    P.onDraw = (p) => {
      const mu = [0, 1].map((j) => X.reduce((a, q) => a + q[j], 0) / n); const Xc = X.map((q) => M.sub(q, mu));
      const Cm = M.matmul(M.T(Xc), Xc).map((row) => row.map((v) => v / (n - 1)));
      const E = M.symEig(Cm); const pc1 = [E.vectors[0][0], E.vectors[1][0]], pc2 = [E.vectors[0][1], E.vectors[1][1]];
      X.forEach((q, i) => { if (proj) { const t = M.dot(Xc[i], pc1); const pq = M.add(mu, M.scale(t, pc1)); p.seg(q, pq, C('grid'), 1); p.dot(pq, C('c3'), 3); } p.dot(q, C('c5') + (proj ? '66' : 'dd'), 4); });
      p.arrow(mu, M.add(mu, M.scale(2 * Math.sqrt(E.values[0]), pc1)), C('c1'), 'PC1'); p.arrow(mu, M.add(mu, M.scale(2 * Math.sqrt(Math.max(E.values[1], 0)), pc2)), C('c2'), 'PC2');
      const ev = E.values[0] / (E.values[0] + E.values[1]);
      LA.tex(out, `\\Sigma = \\tfrac{1}{n-1}X_c^TX_c = ${M.matTex(Cm, 3)},\\ \\lambda = ${M.fmt(E.values[0], 3)}, ${M.fmt(E.values[1], 3)},\\ \\text{PC1 explains } ${(100 * ev).toFixed(1)}\\%\\ \\text{of variance}`);
    };
    gen(); P.draw();
  };

  // ---- Gradient descent on a quadratic ----
  W.gradDescent = (host) => {
    const A = [[3, 0.8], [0.8, 1]], b = [1, 1]; let lr = 0.25, start = [-3, 2.5], K = 30;
    const P = new LA.Plane2D(host, { range: 3.6, grid: false });
    P.addHandle({ get: () => start, set: (x, y) => { start = [x, y]; }, color: C('c1') });
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl);
    LA.slider(ctl, 'learning rate η', 0.01, 0.7, 0.01, lr, (v) => { lr = v; P.draw(); });
    LA.slider(ctl, 'A₁₁ (curvature)', 0.5, 8, 0.1, A[0][0], (v) => { A[0][0] = v; P.draw(); });
    LA.slider(ctl, 'iterations', 1, 100, 1, K, (v) => { K = v; P.draw(); }, (v) => String(v));
    const out = LA.readout(host);
    P.onDraw = (p) => {
      const f = (x) => 0.5 * M.dot(x, M.apply2(A, x)) - M.dot(b, x); const xs = M.solve(A, b);
      const c = p.ctx, step = 6; let lo = Infinity, hi = -Infinity; const vals = [];
      for (let py = 0; py < p.h; py += step) for (let px = 0; px < p.w; px += step) { const v = f(p.fromPx(px, py)); vals.push([px, py, v]); lo = Math.min(lo, v); hi = Math.max(hi, v); }
      vals.forEach(([px, py, v]) => { const t = Math.sqrt((v - lo) / (hi - lo)); c.fillStyle = LA.heat(t, 0, 1); c.globalAlpha = 0.55; c.fillRect(px, py, step, step); }); c.globalAlpha = 1; p.axes();
      let x = start.slice(); const path = [x];
      for (let k = 0; k < K; k++) { const g = M.sub(M.apply2(A, x), b); x = M.sub(x, M.scale(lr, g)); path.push(x); if (M.norm(x) > 1e6) break; }
      for (let k = 1; k < path.length; k++) p.seg(path[k - 1], path[k], C('fg'), 1.8);
      path.forEach((q) => p.dot(q, C('c4'), 2.5)); if (xs) p.dot(xs, C('c3'), 6);
      const E = M.symEig(A), lmax = E.values[0], lmin = E.values[1];
      LA.tex(out, `f(x)=\\tfrac12x^TAx-b^Tx,\\ \\nabla f = Ax-b,\\ x_{k+1}=x_k-\\eta(Ax_k-b).\\ \\ x^*=A^{-1}b=${M.vecTex(xs || [NaN, NaN], 3)},\\ \\|x_{${path.length - 1}}-x^*\\|=${M.fmt(M.norm(M.sub(x, xs)), 4)}.\\ \\ \\text{Converges iff } \\eta < 2/\\lambda_{max} = ${M.fmt(2 / lmax, 3)};\\ \\kappa = ${M.fmt(lmax / lmin, 2)}`);
    };
    P.draw();
  };

  // ---- Regression with polynomial features ----
  W.regressionPlay = (host) => {
    let deg = 1, lam = 0, seed = 2; const P = new LA.Plane2D(host, { range: 3.2 });
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl);
    LA.slider(ctl, 'polynomial degree', 0, 12, 1, deg, (v) => { deg = v; P.draw(); }, (v) => String(v));
    LA.slider(ctl, 'ridge λ (log₁₀)', -6, 2, 0.1, -6, (v) => { lam = v <= -6 ? 0 : Math.pow(10, v); P.draw(); }, (v) => (v <= -6 ? '0' : '1e' + (+v).toFixed(1)));
    LA.buttons(ctl, [['New noisy data', () => { seed++; P.draw(); }]]);
    const out = LA.readout(host);
    P.onDraw = (p) => {
      const r = M.rng(seed), pts = []; for (let i = 0; i < 18; i++) { const x = -2.8 + 5.6 * i / 17; pts.push([x, Math.sin(x * 1.1) * 1.6 + M.gauss(r) * 0.3]); }
      const feat = (x) => Array.from({ length: deg + 1 }, (_, k) => Math.pow(x / 3, k));
      const X = pts.map((q) => feat(q[0])), y = pts.map((q) => q[1]);
      const XtX = M.matmul(M.T(X), X); for (let i = 0; i < XtX.length; i++) XtX[i][i] += lam;
      const th = M.solve(XtX, M.matvec(M.T(X), y));
      pts.forEach((q) => p.dot(q, C('c2'), 4));
      if (th) { let prev = null; for (let i = 0; i <= 200; i++) { const x = -3.2 + 6.4 * i / 200, yy = M.dot(feat(x), th); const cur = [x, Math.max(-9, Math.min(9, yy))]; if (prev) p.seg(prev, cur, C('c1'), 2.5); prev = cur; } }
      const mse = th ? pts.reduce((a, q) => a + (q[1] - M.dot(feat(q[0]), th)) ** 2, 0) / pts.length : NaN;
      LA.tex(out, `X \\in \\mathbb{R}^{18\\times${deg + 1}}\\ (\\text{columns } 1, x, \\dots, x^{${deg}}),\\ \\ \\hat\\theta = (X^TX + \\lambda I)^{-1}X^Ty,\\ \\ \\text{train MSE} = ${M.fmt(mse, 4)}`);
    };
    P.draw();
  };

  // ---- Neural net layer: warp the plane ----
  W.nnLayer = (host) => {
    const Wm = [[1.2, -0.8], [0.6, 1.1]], bb = [0.3, -0.2]; let act = 'relu', t = 1;
    const P = new LA.Plane2D(host, { range: 3.5 });
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl); LA.matrixInput(ctl, Wm, () => P.draw(), 'W ='); LA.matrixInput(ctl, [bb], () => P.draw(), 'bᵀ =');
    const s = el('select'); [['relu', 'ReLU'], ['tanh', 'tanh'], ['none', 'identity (one linear layer)'], ['stack', 'two stacked linear layers W₂(W₁x+b)']].forEach(([a, t]) => s.appendChild(el('option', { value: a }, t))); s.addEventListener('change', () => { act = s.value; P.draw(); }); ctl.append(el('span', {}, 'σ = '), s);
    LA.slider(ctl, 'morph', 0, 1, 0.01, t, (v) => { t = v; P.draw(); });
    const out = LA.readout(host);
    const r = M.rng(9); const pts = []; for (let i = 0; i < 260; i++) { const a = r() * 2 * Math.PI, rad = i % 2 ? 0.6 + r() * 0.5 : 1.6 + r() * 0.6; pts.push([[rad * Math.cos(a), rad * Math.sin(a)], i % 2]); }
    const W2 = [[0.7, 0.6], [-0.5, 0.9]];
    const f = (x) => { const z = M.add(M.apply2(Wm, x), bb); if (act === 'stack') return M.apply2(W2, z); return act === 'relu' ? z.map((v) => Math.max(0, v)) : act === 'tanh' ? z.map(Math.tanh) : z; };
    const lerp = (x) => { const y = f(x); return [x[0] + (y[0] - x[0]) * t, x[1] + (y[1] - x[1]) * t]; };
    P.onDraw = (p) => {
      for (let k = -3; k <= 3; k += 0.5) { let prevA = null, prevB = null; for (let i = 0; i <= 60; i++) { const u = -3 + 6 * i / 60; const qa = lerp([k, u]), qb = lerp([u, k]); if (prevA) { p.seg(prevA, qa, C('c5') + '77', 1); p.seg(prevB, qb, C('c5') + '77', 1); } prevA = qa; prevB = qb; } }
      pts.forEach(([q, cls]) => p.dot(lerp(q), cls ? C('c1') : C('c2'), 2.6));
      LA.tex(out, `h = \\sigma(Wx + b)\\ \\text{applied to every point. A batch } X\\in\\mathbb{R}^{${pts.length}\\times 2}\\ \\text{is one matrix product: } H = \\sigma(XW^T + \\mathbf{1}b^T).\\ \\ ${act === 'stack' ? `\\text{Two linear layers collapse into one: } W_2W_1 = ${M.matTex(M.matmul(W2, Wm))},\\ W_2b=${M.vecTex(M.apply2(W2, bb))}\\ \\text{(grid stays straight)}` : act === 'none' ? '\\text{Linear: grid lines stay straight \\& parallel.}' : '\\text{Non-linear: the grid folds/bends, which a matrix alone can never do.}'}`);
    };
    P.draw();
  };

  // ---- Embeddings + attention heatmaps ----
  W.attentionPlay = (host) => {
    const toks = ['the', 'cat', 'sat', 'on', 'the', 'mat'];
    const E = { the: [0.1, 0.0, 0.9, 0.1], cat: [0.9, 0.1, 0.0, 0.3], sat: [0.1, 0.9, 0.1, 0.2], on: [0.0, 0.3, 0.8, 0.6], mat: [0.8, 0.0, 0.1, 0.7] };
    const X = toks.map((w) => E[w].slice()); let temp = 1;
    const r = M.rng(21); const rand = () => Array.from({ length: 4 }, () => Array.from({ length: 4 }, () => +(M.gauss(r) * 0.8).toFixed(2)));
    let Wq = rand(), Wk = rand(), Wv = M.eye(4);
    const ctl = el('div', { class: 'controls' }); host.appendChild(ctl);
    LA.slider(ctl, 'temperature (scales √d)', 0.2, 4, 0.05, temp, (v) => { temp = v; render(); });
    LA.buttons(ctl, [['Re-sample W_Q, W_K', () => { Wq = rand(); Wk = rand(); render(); }], ['W_Q = W_K = I (similarity attention)', () => { Wq = M.eye(4); Wk = M.eye(4); render(); }]]);
    const xin = el('details', { class: 'xedit' }, el('summary', {}, 'Edit the embeddings X (rows: the, cat, sat, on, the, mat)')); host.appendChild(xin); LA.matrixInput(xin, X, () => render(), 'X =');
    const grid = el('div', { class: 'heatwrap' }); host.appendChild(grid); const out = LA.readout(host);
    const heat = (title, Mx, lo, hi, d = 2) => { const t = el('table', { class: 'heat' }); t.appendChild(el('caption', { html: title })); const hr = el('tr', {}, el('th')); toks.forEach((w) => hr.appendChild(el('th', {}, w))); t.appendChild(hr); Mx.forEach((row, i) => { const tr = el('tr', {}, el('th', {}, toks[i])); row.forEach((v) => { const td = el('td', {}, M.fmt(v, d)); td.style.background = LA.heat(v, lo, hi); td.style.color = '#111'; tr.appendChild(td); }); t.appendChild(tr); }); return t; };
    function render() {
      const cos = X.map((a) => X.map((b) => M.dot(a, b) / (M.norm(a) * M.norm(b))));
      const Q = M.matmul(X, Wq), K = M.matmul(X, Wk), V = M.matmul(X, Wv); const d = 4;
      const S = M.matmul(Q, M.T(K)).map((row) => row.map((v) => v / (Math.sqrt(d) * temp)));
      const Aw = S.map(M.softmax); const O = M.matmul(Aw, V);
      // The scores above are divided by sqrt(d) * temp, so the formula on
      // screen must say so too: at tau = 1 it is the formal definition
      // softmax(QK^T/sqrt(d)); at any other tau it is softmax(QK^T/(sqrt(d)*tau))
      // with the live tau value shown.
      const tau1 = Math.abs(temp - 1) < 1e-9;
      const attTitle = tau1 ? 'Attention weights softmax(QKᵀ/√d) — each row sums to 1' : `Attention weights softmax(QKᵀ/(√d·τ)), τ = ${M.fmt(temp)} — each row sums to 1`;
      const attTex = tau1 ? `\\operatorname{softmax}\\!\\Big(\\frac{QK^T}{\\sqrt{d}}\\Big)V` : `\\operatorname{softmax}\\!\\Big(\\frac{QK^T}{\\sqrt{d}\\cdot\\tau}\\Big)V,\\ \\tau=${M.fmt(temp)}`;
      grid.innerHTML = ''; grid.append(heat('Cosine similarity of embeddings', cos, -1, 1), heat(attTitle, Aw, 0, 1));
      host.dataset.rowsums = Aw.map((r) => r.reduce((a, b) => a + b, 0).toFixed(6)).join(',');
      LA.tex(out, `Q=XW_Q,\\ K=XW_K,\\ V=XW_V,\\ \\ \\text{Attention}(Q,K,V)=${attTex},\\ \\ X\\in\\mathbb{R}^{6\\times4}.\\ \\ \\text{Output row for “cat”: } ${M.matTex([O[1]], 2)}`);
    }
    render();
  };
})(window.LA);
