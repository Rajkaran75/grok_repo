/* Linear Algebra Lab — small numeric helpers (no dependencies). */
window.LA = window.LA || {};
(function (LA) {
  const M = {};
  M.fmt = (x, d = 2) => {
    if (!isFinite(x)) return String(x);
    const r = Math.abs(x) < 0.5 * Math.pow(10, -d) ? 0 : x;
    return r.toFixed(d).replace(/\.?0+$/, '') || '0';
  };
  M.dot = (a, b) => a.reduce((s, v, i) => s + v * b[i], 0);
  M.norm = (a) => Math.sqrt(M.dot(a, a));
  M.add = (a, b) => a.map((v, i) => v + b[i]);
  M.sub = (a, b) => a.map((v, i) => v - b[i]);
  M.scale = (c, a) => a.map((v) => c * v);
  M.zeros = (m, n) => Array.from({ length: m }, () => new Array(n).fill(0));
  M.eye = (n) => { const I = M.zeros(n, n); for (let i = 0; i < n; i++) I[i][i] = 1; return I; };
  M.T = (A) => A[0].map((_, j) => A.map((r) => r[j]));
  M.matmul = (A, B) => {
    const m = A.length, n = B[0].length, k = B.length, C = M.zeros(m, n);
    for (let i = 0; i < m; i++) for (let p = 0; p < k; p++) { const a = A[i][p]; if (a === 0) continue; for (let j = 0; j < n; j++) C[i][j] += a * B[p][j]; }
    return C;
  };
  M.matvec = (A, x) => A.map((r) => M.dot(r, x));
  // 2x2 matrices stored as [[a,b],[c,d]]
  M.det2 = (A) => A[0][0] * A[1][1] - A[0][1] * A[1][0];
  M.inv2 = (A) => { const d = M.det2(A); if (Math.abs(d) < 1e-12) return null; return [[A[1][1] / d, -A[0][1] / d], [-A[1][0] / d, A[0][0] / d]]; };
  M.apply2 = (A, v) => [A[0][0] * v[0] + A[0][1] * v[1], A[1][0] * v[0] + A[1][1] * v[1]];
  M.mul2 = (A, B) => M.matmul(A, B);
  // eigen for 2x2: returns {real:true, values:[l1,l2], vectors:[[..],[..]]} or complex parts
  M.eig2 = (A) => {
    const a = A[0][0], b = A[0][1], c = A[1][0], d = A[1][1];
    const tr = a + d, det = a * d - b * c, disc = tr * tr / 4 - det;
    if (disc < -1e-12) return { real: false, re: tr / 2, im: Math.sqrt(-disc) };
    const s = Math.sqrt(Math.max(disc, 0));
    const l1 = tr / 2 + s, l2 = tr / 2 - s;
    const vec = (l) => {
      let v;
      if (Math.abs(b) > 1e-12) v = [b, l - a];
      else if (Math.abs(c) > 1e-12) v = [l - d, c];
      else v = Math.abs(l - a) < 1e-12 ? [1, 0] : [0, 1];
      const n = Math.hypot(v[0], v[1]); return [v[0] / n, v[1] / n];
    };
    let v1 = vec(l1), v2 = vec(l2);
    if (Math.abs(b) < 1e-12 && Math.abs(c) < 1e-12) { v1 = a >= d ? [1, 0] : [0, 1]; v2 = a >= d ? [0, 1] : [1, 0]; }
    // Defective: a repeated eigenvalue with only one eigendirection (e.g. the
    // shear [[1,1],[0,1]]). The two candidate vectors then coincide, so
    // returning both would draw two identical eigen-lines and claim a basis
    // of eigenvectors that does not exist. Return the single eigendirection
    // plus defective:true; callers must not invent a second vector.
    // (A repeated eigenvalue with two independent eigendirections, e.g. the
    // scalar matrix [[2,0],[0,2]], has non-parallel vectors and is NOT
    // defective, so it keeps the normal two-vector return.)
    const repeated = Math.abs(disc) <= 1e-12 * (1 + Math.abs(tr * tr / 4) + Math.abs(det));
    const parallel = Math.abs(v1[0] * v2[1] - v1[1] * v2[0]) < 1e-9;
    if (repeated && parallel) return { real: true, values: [l1, l2], vectors: [v1], defective: true };
    return { real: true, values: [l1, l2], vectors: [v1, v2] };
  };
  // Symmetric eigen-decomposition by cyclic Jacobi. Returns {values, vectors(columns)} sorted desc.
  M.symEig = (S) => {
    const n = S.length, A = S.map((r) => r.slice()), V = M.eye(n);
    for (let sweep = 0; sweep < 60; sweep++) {
      let off = 0; for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) off += A[i][j] * A[i][j];
      if (off < 1e-22) break;
      for (let p = 0; p < n; p++) for (let q = p + 1; q < n; q++) {
        if (Math.abs(A[p][q]) < 1e-300) continue;
        const theta = (A[q][q] - A[p][p]) / (2 * A[p][q]);
        const t = Math.sign(theta || 1) / (Math.abs(theta) + Math.sqrt(theta * theta + 1));
        const c = 1 / Math.sqrt(t * t + 1), s = t * c;
        for (let k = 0; k < n; k++) { const akp = A[k][p], akq = A[k][q]; A[k][p] = c * akp - s * akq; A[k][q] = s * akp + c * akq; }
        for (let k = 0; k < n; k++) { const apk = A[p][k], aqk = A[q][k]; A[p][k] = c * apk - s * aqk; A[q][k] = s * apk + c * aqk; }
        for (let k = 0; k < n; k++) { const vkp = V[k][p], vkq = V[k][q]; V[k][p] = c * vkp - s * vkq; V[k][q] = s * vkp + c * vkq; }
      }
    }
    const idx = [...Array(n).keys()].sort((i, j) => A[j][j] - A[i][i]);
    return { values: idx.map((i) => A[i][i]), vectors: V.map((r) => idx.map((i) => r[i])) };
  };
  // Thin SVD by one-sided Jacobi (Hestenes). A is m x n (m >= n works best). Returns {U (m x n), S (n), V (n x n)} sorted desc.
  M.svd = (A) => {
    const m = A.length, n = A[0].length;
    const U = A.map((r) => Float64Array.from(r)); // work on columns via row-major access
    const V = M.eye(n).map((r) => Float64Array.from(r));
    for (let sweep = 0; sweep < 40; sweep++) {
      let rotated = 0;
      for (let p = 0; p < n - 1; p++) for (let q = p + 1; q < n; q++) {
        let alpha = 0, beta = 0, gamma = 0;
        for (let i = 0; i < m; i++) { const up = U[i][p], uq = U[i][q]; alpha += up * up; beta += uq * uq; gamma += up * uq; }
        if (Math.abs(gamma) <= 1e-12 * Math.sqrt(alpha * beta) || gamma === 0) continue;
        rotated++;
        const zeta = (beta - alpha) / (2 * gamma);
        const t = Math.sign(zeta || 1) / (Math.abs(zeta) + Math.sqrt(1 + zeta * zeta));
        const c = 1 / Math.sqrt(1 + t * t), s = c * t;
        for (let i = 0; i < m; i++) { const up = U[i][p], uq = U[i][q]; U[i][p] = c * up - s * uq; U[i][q] = s * up + c * uq; }
        for (let i = 0; i < n; i++) { const vp = V[i][p], vq = V[i][q]; V[i][p] = c * vp - s * vq; V[i][q] = s * vp + c * vq; }
      }
      if (!rotated) break;
    }
    const S = new Array(n).fill(0);
    for (let j = 0; j < n; j++) { let s = 0; for (let i = 0; i < m; i++) s += U[i][j] * U[i][j]; S[j] = Math.sqrt(s); }
    const idx = [...Array(n).keys()].sort((i, j) => S[j] - S[i]);
    const Uo = U.map((r) => idx.map((j) => (S[j] > 1e-12 ? r[j] / S[j] : 0)));
    const Vo = V.map((r) => idx.map((j) => r[j]));
    return { U: Uo, S: idx.map((j) => S[j]), V: Vo };
  };
  // Solve square system with partial pivoting; returns null if singular
  M.solve = (A, b) => {
    const n = A.length, M2 = A.map((r, i) => [...r, b[i]]);
    for (let k = 0; k < n; k++) {
      let p = k; for (let i = k + 1; i < n; i++) if (Math.abs(M2[i][k]) > Math.abs(M2[p][k])) p = i;
      if (Math.abs(M2[p][k]) < 1e-12) return null;
      [M2[k], M2[p]] = [M2[p], M2[k]];
      for (let i = k + 1; i < n; i++) { const f = M2[i][k] / M2[k][k]; for (let j = k; j <= n; j++) M2[i][j] -= f * M2[k][j]; }
    }
    const x = new Array(n).fill(0);
    for (let i = n - 1; i >= 0; i--) { let s = M2[i][n]; for (let j = i + 1; j < n; j++) s -= M2[i][j] * x[j]; x[i] = s / M2[i][i]; }
    return x;
  };
  M.lstsq = (X, y) => { const Xt = M.T(X); return M.solve(M.matmul(Xt, X), M.matvec(Xt, y)); };
  M.softmax = (row) => { const mx = Math.max(...row); const e = row.map((v) => Math.exp(v - mx)); const s = e.reduce((a, b) => a + b, 0); return e.map((v) => v / s); };
  // seeded RNG for reproducible demos
  M.rng = (seed = 1) => () => { seed |= 0; seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  M.gauss = (r) => { let u = 0, v = 0; while (u === 0) u = r(); while (v === 0) v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
  M.matTex = (A, d = 2) => '\\begin{bmatrix}' + A.map((r) => r.map((v) => M.fmt(v, d)).join(' & ')).join(' \\\\ ') + '\\end{bmatrix}';
  M.vecTex = (v, d = 2) => M.matTex(v.map((x) => [x]), d);
  LA.M = M;
})(window.LA);
