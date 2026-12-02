/* Lessons added after review + final ordering and cross-lesson edits. */
LA.PARTS[3].title = 'Orthogonality & least squares';
LA.LESSONS.push(
{
  id: 'numerics', part: 'p2', title: 'Numerical reality: conditioning & floating point', minutes: 20, prereqs: ['inverse'], ml: ['Stable training (mixed precision)', 'Why libraries use solve/lstsq', 'Regularisation as conditioning'],
  summary: 'Computers do not do exact arithmetic. The condition number κ(A) tells you how many digits a linear solve can lose; solve() beats inv().',
  body: String.raw`
<p>Everything so far assumed exact real numbers. Real code uses 64-bit (or 32/16-bit) floating point, where <code>0.1 + 0.2 != 0.3</code> and every operation rounds with relative error about $\varepsilon_{mach}\approx 2.2\times10^{-16}$ (float64) or $\approx 1.2\times10^{-7}$ (float32). Note that machine epsilon $\varepsilon$ is the gap between 1 and the next representable number, while the unit roundoff $u=\varepsilon/2$ bounds the relative error of a single rounding — so $u\approx1.1\times10^{-16}$ for float64 and $u\approx6\times10^{-8}$ for float32. The fast.ai <i>Computational Linear Algebra</i> course is built around this question: acceptable speed <i>and</i> acceptable accuracy.</p>
<h3>Condition number</h3>
<p>For a square system, the <b>condition number</b> $\kappa(A)=\|A\|\,\|A^{-1}\|$ bounds how relative errors in $b$ are amplified in $x$:
$$\frac{\|\delta x\|}{\|x\|}\le\kappa(A)\,\frac{\|\delta b\|}{\|b\|}.$$
Below, two nearly parallel lines meet at the true solution $(1,1)$. Add a little noise to $b$ and shrink the gap $\varepsilon$: the computed intersections scatter wildly — not because the algorithm is bad, but because the <i>problem</i> is ill-conditioned.</p>
<div data-widget="conditionPlay"></div>
<h3>Rules that follow</h3>
<ul><li><b>Solve, don’t invert:</b> <code>np.linalg.solve(A, b)</code> (LU with pivoting) is faster and more accurate than <code>inv(A) @ b</code>.</li>
<li><b>Compare with tolerances</b> (<code>np.allclose</code>), never <code>==</code> on floats.</li>
<li><b>Precision matters in ML</b>: float16/bfloat16 training needs loss scaling and careful normalisation for exactly these reasons.</li></ul>
<div class="callout ahead"><b>Looking ahead.</b> Least squares should be solved with QR/SVD-based routines (<code>lstsq</code>), not by forming $A^TA$, which squares $\kappa$. Ridge regularisation (adding $\lambda I$) lifts the smallest eigenvalues and lowers $\kappa$.</div>`,
  cells: [
    { title: 'Floating point is not real arithmetic', predict: 'Will 0.1 + 0.2 == 0.3 print True or False? What will float32 machine epsilon be roughly?', code: String.raw`import numpy as np
print("0.1 + 0.2 == 0.3 ?", 0.1 + 0.2 == 0.3, "  difference:", 0.1 + 0.2 - 0.3)
print("np.isclose:", np.isclose(0.1 + 0.2, 0.3))
print("eps float64:", np.finfo(np.float64).eps, " eps float32:", np.finfo(np.float32).eps)
print("1e16 + 1 - 1e16 =", 1e16 + 1 - 1e16, "(the +1 was lost)")` },
    { title: 'Condition number in action', code: String.raw`import numpy as np
for eps in [1e-1, 1e-4, 1e-8]:
    A = np.array([[1., 1.], [1., 1. + eps]]); x_true = np.array([1., 1.]); b = A @ x_true
    x = np.linalg.solve(A, b + np.array([0., 1e-10]))   # tiny perturbation of b
    print(f"eps={eps:g}  cond={np.linalg.cond(A):.2e}  error={np.linalg.norm(x - x_true):.2e}")` },
    { id: 'num-ex', title: 'Relative error', prompt: String.raw`Write <code>rel_err(x, x_true)</code> returning $\|x-x_{true}\|/\|x_{true}\|$. Then use it: the check computes errors for a well- and an ill-conditioned system and verifies the ill-conditioned one is worse.`, code: String.raw`import numpy as np
def rel_err(x, x_true):
    # your code here
    pass
`, solution: String.raw`import numpy as np
def rel_err(x, x_true):
    return np.linalg.norm(x - x_true) / np.linalg.norm(x_true)
`, check: String.raw`import numpy as np
assert np.isclose(rel_err(np.array([1.1, 2.0]), np.array([1.0, 2.0])), 0.1 / np.sqrt(5))
H = np.array([[1 / (i + j + 1) for j in range(10)] for i in range(10)]); I = np.eye(10); xt = np.ones(10)
e_bad = rel_err(np.linalg.solve(H, H @ xt), xt); e_good = rel_err(np.linalg.solve(I + H, (I + H) @ xt), xt)
assert e_bad > 1000 * e_good
print(f"Hilbert error {e_bad:.1e} vs well-conditioned {e_good:.1e}")` },
  ],
  quiz: [
    { q: 'κ(A) = 10⁸ and your data has 16 significant digits. Roughly how many digits can you trust in x?', options: ['16', '8', '0', '24'], answer: 1, why: 'You lose about log₁₀ κ digits.' },
    { q: 'Which is preferred for computing A⁻¹b?', options: ['np.linalg.inv(A) @ b', 'np.linalg.solve(A, b)', 'A.T @ b', 'b / A'], answer: 1, why: 'LU solve is faster and more stable.' },
  ],
},
{
  id: 'change-basis', part: 'p4', title: 'Change of basis', minutes: 20, prereqs: ['basis', 'matmul', 'inverse'], ml: ['PCA coordinates', 'Fourier / wavelet features', 'Whitening'],
  summary: 'The same linear map has different matrices in different bases: [A]_B = B⁻¹AB. A good basis makes the matrix simple — finding such a basis is the goal of the next lesson.',
  body: String.raw`
<p>If the columns of $B$ are a new basis, coordinates convert by $x = B\,[x]_B$ and $[x]_B=B^{-1}x$. To apply $A$ to a vector given in $B$-coordinates: convert to standard ($B$), apply $A$, convert back ($B^{-1}$):
$$[A]_B = B^{-1}AB.$$
Matrices related like this are <b>similar</b>; they describe the same transformation, so they share determinant, rank and <b>trace</b> (the sum of the diagonal entries, $\operatorname{tr}A=\sum_iA_{ii}$).</p>
<p>Drag the basis vectors. The faint arrows show where $A$ sends them. Press <b>Find stretch-only basis</b>: when each basis vector is only stretched (not turned) by $A$, $B^{-1}AB$ becomes <b>diagonal</b>. Finding such directions in general is the next lesson.</p>
<div data-widget="changeBasis"></div>
<div class="callout ahead"><b>ML:</b> PCA rotates data into the eigenbasis of its covariance, where features are uncorrelated (diagonal covariance). Fourier features, JPEG’s DCT and wavelets are changes of basis chosen so that signals become sparse.</div>`,
  cells: [
    { title: 'Similar matrices share invariants', code: String.raw`import numpy as np
A = np.array([[2., 1.], [1., 2.]])
B = np.array([[1., 0.5], [0.2, 1.]])
AB = np.linalg.inv(B) @ A @ B
print("B^-1 A B =\n", AB)
print("trace:", np.trace(A), np.trace(AB), "  det:", np.linalg.det(A), np.linalg.det(AB))
S = np.array([[1., 1.], [1., -1.]])        # columns (1,1) and (1,-1): A only stretches them
print("in the basis (1,1), (1,-1):\n", np.round(np.linalg.inv(S) @ A @ S, 10))` },
    { id: 'cb-ex', title: 'Matrix in a new basis', prompt: String.raw`Write <code>in_basis(A, B)</code> returning $B^{-1}AB$ (use <code>solve</code>, not <code>inv</code>).`, code: String.raw`import numpy as np
def in_basis(A, B):
    # your code here
    pass
`, solution: String.raw`import numpy as np
def in_basis(A, B):
    return np.linalg.solve(B, A @ B)
`, check: String.raw`import numpy as np
A = np.array([[3., 1.], [0., 2.]]); B = np.array([[1., 1.], [0., -1.]])
D = in_basis(A, B); assert np.allclose(D, np.linalg.inv(B) @ A @ B)
assert np.allclose(D, np.diag([3., 2.]))
print("diagonal in this basis:", np.diag(D))` },
  ],
  quiz: [
    { q: 'Similar matrices A and B⁻¹AB always share…', options: ['all entries', 'eigenvalues, trace and determinant', 'eigenvectors', 'nothing'], answer: 1, why: 'They are the same map in different coordinates (eigenvectors change coordinates).' },
    { q: 'In which basis is a diagonalisable A diagonal?', options: ['the standard basis', 'its eigenvector basis', 'any orthonormal basis', 'the basis of its rows'], answer: 1, why: 'Each basis vector is only scaled.' },
  ],
},
{
  id: 'covariance', part: 'p4', title: 'Centering and covariance', minutes: 15, prereqs: ['spd', 'dot'], ml: ['Feature standardisation', 'Gaussian models', 'Batch/Layer normalisation'],
  summary: 'Subtract the mean, then XᵀX/(n−1) is the covariance matrix: variances on the diagonal, covariances off it. It is symmetric PSD.',
  body: String.raw`
<p>With data $X\in\mathbb{R}^{n\times d}$ (rows = samples), the mean is $\mu=\tfrac1n X^T\mathbf{1}$ and the <b>centred</b> data is $X_c=X-\mathbf{1}\mu^T$. Then
$$\Sigma=\frac{1}{n-1}X_c^TX_c,\qquad \Sigma_{jj}=\operatorname{Var}(x_j),\quad \Sigma_{jk}=\operatorname{Cov}(x_j,x_k),\quad \rho_{jk}=\frac{\Sigma_{jk}}{\sqrt{\Sigma_{jj}\Sigma_{kk}}}.$$
$\Sigma$ is symmetric and positive semidefinite ($w^T\Sigma w=\tfrac{1}{n-1}\|X_cw\|^2\ge0$): $w^T\Sigma w$ is the variance of the data projected on $w$. Drag points to see the covariance ellipse respond; toggle centring to move the cloud to the origin.</p>
<div data-widget="covPlay"></div>
<div class="callout"><b>Why centre?</b> Without centring, $X^TX/(n-1)$ mixes the mean into the “spread”, and its top eigenvector points toward the mean rather than along the cloud. Standardising (also dividing each column by its std) puts features on equal footing — the same idea as BatchNorm inside networks (which normalises each feature across the batch; LayerNorm instead normalises across the features of a single example).</div>`,
  cells: [
    { title: 'Covariance by hand vs np.cov', predict: 'Will the covariance computed with X_c.T @ X_c / (n-1) equal np.cov(X, rowvar=False)? Will its eigenvalues be ≥ 0?', code: String.raw`import numpy as np
r = np.random.default_rng(0)
X = r.normal(size=(200, 3)) @ np.array([[1., 0.5, 0.], [0., 1., 0.3], [0., 0., 0.2]]) + [5., -2., 1.]
Xc = X - X.mean(axis=0)            # broadcasting subtracts the mean row from every row
S = Xc.T @ Xc / (len(X) - 1)
print(np.round(S, 4)); print("matches np.cov:", np.allclose(S, np.cov(X, rowvar=False)))
print("eigenvalues:", np.round(np.linalg.eigvalsh(S), 4))` },
    { id: 'cov-ex', title: 'Standardise features', prompt: String.raw`Write <code>standardise(X)</code> that returns $(X-\mu)/\sigma$ column-wise (use <code>ddof=0</code> std). Every column of the result must have mean 0 and std 1.`, code: String.raw`import numpy as np
def standardise(X):
    # your code here
    pass
`, solution: String.raw`import numpy as np
def standardise(X):
    return (X - X.mean(axis=0)) / X.std(axis=0)
`, check: String.raw`import numpy as np
X = np.random.default_rng(1).normal(loc=[3, -1, 10], scale=[2, 0.1, 5], size=(100, 3)); Z = standardise(X)
assert Z.shape == X.shape and np.allclose(Z.mean(0), 0) and np.allclose(Z.std(0), 1)
print("column means", np.round(Z.mean(0), 12), "stds", Z.std(0))` },
  ],
  quiz: [
    { q: 'The diagonal of a covariance matrix holds…', options: ['means', 'variances', 'correlations', 'eigenvalues'], answer: 1, why: 'Σⱼⱼ = Var(xⱼ).' },
    { q: 'For any w, wᵀΣw equals…', options: ['the mean of Xw', 'the variance of the projections Xw', 'zero', 'the trace'], answer: 1, why: 'Hence Σ is PSD.' },
  ],
},
{
  id: 'gradients', part: 'p5', title: 'Gradients, Jacobians & the chain rule (in shapes)', minutes: 20, prereqs: ['matmul', 'dot'], ml: ['Backpropagation', 'Autodiff (PyTorch/JAX)'],
  summary: 'Derivatives of vector functions are matrices. Track shapes and the chain rule becomes matrix multiplication.',
  body: String.raw`
<p>Three objects, distinguished by shape:</p>
<table class="tbl"><tr><th>function</th><th>derivative</th><th>shape</th></tr>
<tr><td>$f:\mathbb{R}^n\to\mathbb{R}$</td><td>gradient $\nabla f$</td><td>$n$ (same shape as $x$)</td></tr>
<tr><td>$g:\mathbb{R}^n\to\mathbb{R}^m$</td><td>Jacobian $J_g$, $(J_g)_{ij}=\partial g_i/\partial x_j$</td><td>$m\times n$</td></tr>
<tr><td>$f:\mathbb{R}^n\to\mathbb{R}$</td><td>Hessian $\nabla^2 f$</td><td>$n\times n$ (symmetric)</td></tr></table>
<p>The Jacobian is the <b>best linear approximation</b>: $g(x+\delta)\approx g(x)+J_g\,\delta$. For a linear map $g(x)=Wx$, $J_g=W$ exactly.</p>
<p><b>Chain rule = matrix product.</b> For $x\xrightarrow{f}h\xrightarrow{g}y$: $J_{g\circ f}=J_g\,J_f$. The inner dimension ($h$) must match — use the sliders to see the shapes line up.</p>
<div data-widget="shapePlay"></div>
<p>With a scalar loss at the end ($m=1$) the gradient flows backwards as $\nabla_x L=J_f^T\,\nabla_hL$. Computing right-to-left like this — vector times Jacobian, never forming big Jacobians — is <b>reverse-mode automatic differentiation</b>.</p>
<div class="callout"><b>Shape sanity check:</b> the gradient of a scalar with respect to a matrix $W\in\mathbb{R}^{m\times n}$ is also $m\times n$. For $L(Wx)$: $\nabla_W L = (\nabla_z L)\,x^T$ — an outer product, $m\times1$ times $1\times n$.</div>`,
  cells: [
    { title: 'Jacobians numerically, and the chain rule', code: String.raw`import numpy as np
r = np.random.default_rng(0)
W1 = r.normal(size=(4, 3)); W2 = r.normal(size=(2, 4))
f = lambda x: np.sin(W1 @ x); g = lambda h: W2 @ h
def jac(F, x, eps=1e-6):
    return np.column_stack([(F(x + eps * e) - F(x - eps * e)) / (2 * eps) for e in np.eye(len(x))])
x = r.normal(size=3)
Jf = jac(f, x); Jg = jac(g, f(x)); Jgf = jac(lambda x: g(f(x)), x)
print("shapes: J_f", Jf.shape, " J_g", Jg.shape, " J_gf", Jgf.shape)
print("chain rule J_g @ J_f == J_(g∘f):", np.allclose(Jg @ Jf, Jgf, atol=1e-6))
print("J_g equals W2 (linear map):", np.allclose(Jg, W2, atol=1e-6))` },
    { id: 'grad-ex', title: 'Gradient with respect to a matrix', prompt: String.raw`For $L(W)=\tfrac12\|Wx-y\|^2$, the gradient is $(Wx-y)\,x^T$. Implement <code>grad_W(W, x, y)</code>; it must have the same shape as W.`, code: String.raw`import numpy as np
def grad_W(W, x, y):
    # your code here (hint: np.outer)
    pass
`, solution: String.raw`import numpy as np
def grad_W(W, x, y):
    return np.outer(W @ x - y, x)
`, check: String.raw`import numpy as np
r = np.random.default_rng(2); W = r.normal(size=(3, 4)); x = r.normal(size=4); y = r.normal(size=3)
G = grad_W(W, x, y); assert G.shape == W.shape
L = lambda W: 0.5 * np.sum((W @ x - y) ** 2); eps = 1e-6
num = np.zeros_like(W)
for i in range(3):
    for j in range(4):
        E = np.zeros_like(W); E[i, j] = eps; num[i, j] = (L(W + E) - L(W - E)) / (2 * eps)
assert np.allclose(G, num, atol=1e-6)
print("matches finite differences")` },
  ],
  quiz: [
    { q: 'g: ℝ⁵ → ℝ³. Its Jacobian has shape…', options: ['5×3', '3×5', '3×3', '5'], answer: 1, why: 'Rows = outputs, columns = inputs.' },
    { q: 'For g(x) = Wx, the Jacobian is…', options: ['x', 'W', 'Wᵀ', 'I'], answer: 1, why: 'A linear map is its own best linear approximation.' },
  ],
},
{
  id: 'batches', part: 'p6', title: 'Batches, shapes & broadcasting', minutes: 15, prereqs: ['matmul', 'gradients'], ml: ['Every training loop', 'Debugging shape errors'],
  summary: 'Real ML code processes many examples at once: H = X @ W + b with broadcasting. Most bugs are shape bugs.',
  body: String.raw`
<p>Instead of one vector at a time, stack $n$ examples as rows of $X\in\mathbb{R}^{n\times d}$. A dense layer with $k$ units is then
$$H = XW + \mathbf{1}b^T,\qquad X:(n\times d),\ W:(d\times k),\ b:(k),\ H:(n\times k).$$
In NumPy/PyTorch you write <code>X @ W + b</code>; <b>broadcasting</b> stretches the length-$k$ vector $b$ across all $n$ rows without copying. (PyTorch’s <code>nn.Linear</code> stores $W$ as $k\times d$ and computes <code>X @ W.T + b</code> — same thing.)</p>
<div data-widget="broadcastPlay"></div>
<h3>Broadcasting rules (NumPy)</h3>
<ul><li>Align shapes from the right; two dimensions are compatible if equal or one of them is 1.</li>
<li><code>(n,k) + (k,)</code> ✓ adds $b$ to each row. <code>(n,k) + (n,)</code> ✗ error (or worse, silently wrong if $n=k$!). Use <code>(n,1)</code> to add per-row values.</li>
<li><code>X - X.mean(axis=0)</code> centres columns; <code>X / X.sum(axis=1, keepdims=True)</code> normalises rows.</li></ul>`,
  cells: [
    { title: 'Broadcasting in action', predict: 'What shape will X @ W + b have? What happens when we add a length-n vector instead?', code: String.raw`import numpy as np
n, d, k = 4, 3, 2
X = np.arange(n * d, dtype=float).reshape(n, d); W = np.ones((d, k)); b = np.array([100., 200.])
H = X @ W + b
print("H shape:", H.shape); print(H)
try:
    X @ W + np.ones(n)
except ValueError as e:
    print("shape error caught:", e)` },
    { id: 'bc-ex', title: 'Fix the shape bug', prompt: String.raw`This function should return per-row softmax probabilities for logits <code>Z</code> of shape (n, k), but it subtracts and divides along the wrong axis. Fix it so every row sums to 1 (and it is numerically stable).`, code: String.raw`import numpy as np
def softmax_rows(Z):
    Z = Z - Z.max(axis=0)                 # BUG?
    E = np.exp(Z)
    return E / E.sum(axis=0)              # BUG?
`, solution: String.raw`import numpy as np
def softmax_rows(Z):
    Z = Z - Z.max(axis=1, keepdims=True)
    E = np.exp(Z)
    return E / E.sum(axis=1, keepdims=True)
`, check: String.raw`import numpy as np
Z = np.random.default_rng(0).normal(size=(5, 3)) * 50
P = softmax_rows(Z); assert P.shape == (5, 3) and np.all(np.isfinite(P))
assert np.allclose(P.sum(axis=1), 1)
assert np.allclose(P[2], np.exp(Z[2] - Z[2].max()) / np.exp(Z[2] - Z[2].max()).sum())
print("rows sum to 1:", P.sum(axis=1))`, variants: [{ code: String.raw`import numpy as np
def softmax_rows(Z):
    Z = Z - Z.max(axis=0)
    E = np.exp(Z)
    return E / E.sum(axis=0)
`, pass: false }] },
  ],
  quiz: [
    { q: 'X is (32, 784), W is (784, 128), b is (128,). X @ W + b has shape…', options: ['(32, 128)', '(784, 128)', '(128,)', 'error'], answer: 0, why: 'b broadcasts across the 32 rows.' },
    { q: 'A (5, 3) array plus a (5,) array…', options: ['adds per row', 'adds per column', 'raises a broadcasting error', 'returns (5, 5)'], answer: 2, why: 'Trailing dims 3 and 5 are incompatible; use shape (5, 1).' },
  ],
}
);

// ---------- edits to earlier lessons (review items) ----------
(function () {
  const L = Object.fromEntries(LA.LESSONS.map((l) => [l.id, l]));
  // dot product moves right after vectors
  L.dot.part = 'p1'; L.dot.prereqs = ['vectors'];
  L.axioms.prereqs = ['vectors'];
  L.span.prereqs = ['axioms', 'vectors'];
  L.projection.prereqs = ['dot', 'subspaces'];
  L.eigen.prereqs = ['change-basis', 'determinant'];
  L.pca.prereqs = ['svd', 'covariance', 'projection'];
  L.calculus.prereqs = ['gradients', 'spd', 'least-squares'];
  L['ml-nn'].prereqs = ['batches', 'linear-maps', 'calculus'];
  L['ml-attention'].prereqs = ['dot', 'ml-nn'];

  L['linear-maps'].body = L['linear-maps'].body.replace('or press a preset and <b>Animate</b>.</p>', 'or press a preset and <b>Animate</b>. The shaded unit square shows how much $A$ scales area and turns orange if $A$ flips the plane over (a later lesson turns this into one number). The dashed purple lines are directions that $A$ keeps on their own line — they become important later.</p>');
  L.linearityNote = true;

  L.systems.body = L.systems.body.replace('<h3>Three possible outcomes</h3>', `<h3>LU: elimination, saved</h3>
<p>The stepper records every multiplier $\\ell_{ij}$ in a lower-triangular $L$ (ones on the diagonal) and every row swap in a permutation $P$; what remains is $U$. Then $PA=LU$. Why bother? Factoring costs about $\\tfrac23n^3$ flops once; afterwards each new right-hand side $b$ costs only two triangular solves ($Lc=Pb$, then $Ux=c$), about $2n^2$ flops. This is what <code>np.linalg.solve</code> and <code>scipy.linalg.lu_factor</code> do.</p>
<h3>Three possible outcomes</h3>`);
  L.systems.cells.splice(1, 0, { title: 'PA = LU with SciPy, and reusing the factorisation', predict: 'Will P @ L @ U reproduce A exactly, or only to many decimal places?', code: String.raw`import numpy as np
from scipy.linalg import lu, lu_factor, lu_solve
A = np.array([[2., 1., -1.], [-3., -1., 2.], [-2., 1., 2.]])
P, L, U = lu(A)                      # SciPy convention: A = P @ L @ U
print("L =\n", np.round(L, 4)); print("U =\n", np.round(U, 4))
print("P L U == A:", np.allclose(P @ L @ U, A))
fac = lu_factor(A)                   # factor once ...
for b in [np.array([8., -11., -3.]), np.array([1., 0., 0.])]:
    print("solve for b =", b, "->", lu_solve(fac, b))   # ... solve many times` });

  L.determinant.body = L.determinant.body.replace('<div class="callout ahead"><b>Where it shows up', '<p class="note">We deliberately keep determinants geometric. The cofactor (Laplace) expansion is fine for 2×2 and 3×3 by hand, but it costs $O(n!)$ operations; for anything larger, software computes $\\det$ from the LU pivots in $O(n^3)$.</p>\n<div class="callout ahead"><b>Where it shows up');

  L.subspaces.body = L.subspaces.body.replace('<p>Below, 120 random points', `<h3>All four in one picture</h3>
<p>For a $2\\times3$ matrix the input space is $\\mathbb{R}^3$ and the output space is $\\mathbb{R}^2$. Left: the row space and the null space are perpendicular and together fill $\\mathbb{R}^3$. Right: the column space and the left null space are perpendicular and fill $\\mathbb{R}^2$. Change the entries or pick a rank.</p>
<div data-widget="bigPicture"></div>
<h3>Null space next to rank</h3>
<p>Below, 120 random points`);
  // null-space exercise: accept ANY valid basis
  const subEx = L.subspaces.cells[1];
  subEx.prompt = String.raw`Write <code>null_space(A, tol=1e-10)</code> returning a matrix whose columns form a basis of $N(A)$. Any valid basis is accepted (the grader checks $AN\approx0$ and that the columns are independent and the right number). Hint: reduce $A$ by elimination to reduced row-echelon form; each free variable gives one basis vector (set it to 1, the other free variables to 0, and solve for the pivot variables).`;
  subEx.check = String.raw`import numpy as np
A = np.array([[1., 2., 3.], [2., 4., 6.]])
N = np.asarray(null_space(A), dtype=float)
assert N.ndim == 2 and N.shape[0] == 3, f"expected 3 rows, got shape {N.shape}"
assert N.shape[1] == 3 - np.linalg.matrix_rank(A), "wrong number of basis vectors"
assert np.linalg.matrix_rank(N) == N.shape[1], "columns are not independent"
assert np.allclose(A @ N, 0, atol=1e-8), "A @ N is not zero"
print("valid basis of N(A); dim =", N.shape[1])`;
  subEx.variants = [
    { code: String.raw`import numpy as np
def null_space(A, tol=1e-10):
    return np.array([[-2., -3.], [1., 0.], [0., 1.]])   # hand-derived, non-orthonormal basis
`, pass: true },
    { code: String.raw`import numpy as np
def null_space(A, tol=1e-10):
    return np.array([[-2., -3.], [1., 0.], [0., 1.001]])  # near miss
`, pass: false },
    { code: String.raw`import numpy as np
def null_space(A, tol=1e-10):
    return np.array([[-2., -4.], [1., 2.], [0., 0.]])     # dependent columns
`, pass: false },
  ];

  L['least-squares'].body = L['least-squares'].body.replace('<ul><li>Geometrically:', `<h3>The residual is perpendicular to the column space</h3>
<p>In $\\mathbb{R}^3$ with two columns, $C(A)$ is a plane. Move $b$ with the sliders: $p=A\\hat x$ is the foot of the perpendicular and $e=b-p$ satisfies $A^Te=0$.</p>
<div data-widget="lsq3d"></div>
<ul><li>Geometrically:`).replace('(<code>np.linalg.lstsq</code>) to forming $A^TA$, which squares the condition number.</li></ul>', `(<code>np.linalg.lstsq</code>) to forming $A^TA$, which squares the condition number.</li></ul>
<div class="callout ahead"><b>Calculus view.</b> Setting the gradient $\\nabla_x\\|Ax-b\\|^2=2A^T(Ax-b)$ to zero gives the same normal equations (CS229 §4.4).</div>
<h3>Ridge and the pseudoinverse</h3>
<p>When the columns of $A$ are dependent, $A^TA$ is singular and the normal equations have infinitely many solutions. The <b>pseudoinverse</b> $A^+$ picks the one of smallest length $\\|\\hat x\\|$: $\\hat x=A^+b$ (<code>np.linalg.pinv</code>; <code>np.linalg.lstsq</code> returns the same). <b>Ridge regression</b> minimises $\\|Ax-b\\|^2+\\lambda\\|x\\|^2$, giving
$$(A^TA+\\lambda I)\\hat x_\\lambda=A^Tb,$$
which has exactly one solution for every $\\lambda&gt;0$ and shrinks $\\hat x$ toward 0 as $\\lambda$ grows.</p>
<div class="callout ahead"><b>Looking ahead.</b> The SVD lesson derives one formula that explains least squares, the pseudoinverse and ridge together: $\\hat x=\\sum_i\\frac{u_i^Tb}{\\sigma_i}v_i$ and $\\hat x_\\lambda=\\sum_i\\frac{\\sigma_i}{\\sigma_i^2+\\lambda}(u_i^Tb)v_i$.</div>`);
  L['least-squares'].cells.splice(1, 0, { title: 'Pseudoinverse and ridge', predict: 'With two identical columns, how many least-squares solutions are there? Which one does pinv return?', code: String.raw`import numpy as np
r = np.random.default_rng(0)
a = r.normal(size=20); A = np.column_stack([a, a]); b = r.normal(size=20)   # dependent columns
x_pinv = np.linalg.pinv(A) @ b
x_lstsq = np.linalg.lstsq(A, b, rcond=None)[0]
print("pinv solution:", np.round(x_pinv, 4), " lstsq:", np.round(x_lstsq, 4), " equal:", np.allclose(x_pinv, x_lstsq))
x_other = x_pinv + np.array([1., -1.])            # also fits equally well (A @ [1,-1] = 0) ...
print("same fit:", np.allclose(A @ x_other, A @ x_pinv), " but longer:", np.linalg.norm(x_other) > np.linalg.norm(x_pinv))
for lam in [0.01, 1.0, 100.0]:
    x_ridge = np.linalg.solve(A.T @ A + lam * np.eye(2), A.T @ b)
    print(f"ridge lambda={lam:<6} x = {np.round(x_ridge, 4)}  length {np.linalg.norm(x_ridge):.4f}")` });

  L.svd.body = L.svd.body.replace('<h3>Image compression with a rank slider</h3>', `<div class="callout"><b>Eckart–Young–Mirsky theorem.</b> Let $A_k=\\sum_{i\\le k}\\sigma_iu_iv_i^T$. For every matrix $B$ with $\\operatorname{rank}B\\le k$:
$$\\|A-A_k\\|_2=\\sigma_{k+1}\\le\\|A-B\\|_2,\\qquad \\|A-A_k\\|_F=\\sqrt{\\textstyle\\sum_{i>k}\\sigma_i^2}\\le\\|A-B\\|_F .$$
Truncated SVD is the optimal low-rank approximation — the reason it underlies compression, denoising and low-rank adapters.</div>
<h3>Least squares, the pseudoinverse and ridge — through the SVD</h3>
<p>Back to the least-squares lesson with the SVD in hand. Write $A=U\\Sigma V^T$ (thin form, $\\sigma_i&gt;0$). The normal equations $A^TA\\hat x=A^Tb$ become $V\\Sigma^2V^T\\hat x=V\\Sigma U^Tb$, so
$$\\hat x=V\\Sigma^{-1}U^Tb=A^+b=\\sum_{i}\\frac{u_i^Tb}{\\sigma_i}v_i .$$
With dependent columns, summing only over $\\sigma_i&gt;0$ gives the minimum-norm solution — that is the pseudoinverse. Small $\\sigma_i$ blow up noise in $u_i^Tb$ (ill-conditioning: $\\kappa=\\sigma_1/\\sigma_r$). Ridge damps each term instead:
$$\\hat x_\\lambda=\\sum_i\\frac{\\sigma_i}{\\sigma_i^2+\\lambda}\\,(u_i^Tb)\\,v_i .$$</p>
<h3>Image compression with a rank slider</h3>`);
  L.svd.cells.splice(1, 0, { title: 'Least squares, pseudoinverse and ridge via the SVD', code: String.raw`import numpy as np
r = np.random.default_rng(0); A = r.normal(size=(20, 3)); b = r.normal(size=20)
U, s, Vt = np.linalg.svd(A, full_matrices=False)
x_svd = Vt.T @ ((U.T @ b) / s)
print("SVD formula == lstsq:", np.allclose(x_svd, np.linalg.lstsq(A, b, rcond=None)[0]))
print("V S^-1 U^T == np.linalg.pinv:", np.allclose(Vt.T @ np.diag(1 / s) @ U.T, np.linalg.pinv(A)))
lam = 2.0
x_ridge_svd = Vt.T @ (s / (s ** 2 + lam) * (U.T @ b))
x_ridge = np.linalg.solve(A.T @ A + lam * np.eye(3), A.T @ b)
print("ridge via SVD == ridge via normal equations:", np.allclose(x_ridge_svd, x_ridge))
print("condition number sigma1/sigma3 =", s[0] / s[-1], " np.linalg.cond:", np.linalg.cond(A))` });

  L.eigen.body = L.eigen.body.replace('<div class="callout ahead"><b>PageRank</b>', `<h3>Complex eigenvalues = rotation</h3>
<p>A rotation by $\\theta$ has eigenvalues $\\cos\\theta\\pm i\\sin\\theta=e^{\\pm i\\theta}$. More generally, a real $2\\times2$ matrix with eigenvalues $a\\pm bi$ acts like “rotate by $\\arg(a+bi)$ and scale by $|a+bi|=\\sqrt{a^2+b^2}$” in a suitable basis. Iterating it spirals outward if $|\\lambda|&gt;1$ and inward if $|\\lambda|&lt;1$.</p>
<p class="note"><b>Aside — trace.</b> $\\operatorname{tr}A=\\sum_iA_{ii}$ is the sum of the eigenvalues, is invariant under change of basis, and satisfies $\\operatorname{tr}(AB)=\\operatorname{tr}(BA)$. It reappears in matrix-calculus identities.</p>
<div class="callout ahead"><b>PageRank</b>`);
  L.eigen.cells.push({ id: 'eigvec-ex', title: 'Find an eigenvector (any scaling accepted)', prompt: String.raw`Write <code>eigvec(A, lam)</code> returning a non-zero eigenvector of <code>A</code> for eigenvalue <code>lam</code>. Any sign or scaling is accepted; a vector that is merely close is not.`, code: String.raw`import numpy as np
def eigvec(A, lam):
    # hint: solve (A - lam*I) x = 0 for a non-zero x, e.g. with scipy.linalg.null_space
    pass
`, solution: String.raw`import numpy as np
def eigvec(A, lam):
    from scipy.linalg import null_space
    return null_space(A - lam * np.eye(len(A)))[:, 0]
`, check: String.raw`import numpy as np
A = np.array([[2., 1.], [1., 2.]])
for lam in [3., 1.]:
    v = np.asarray(eigvec(A, lam), dtype=float)
    assert np.linalg.norm(v) > 1e-8, "zero vector is not an eigenvector"
    assert np.allclose(A @ v, lam * v, atol=1e-8 * max(1, np.linalg.norm(v))), f"A v != {lam} v"
print("eigenvectors accepted up to sign/scale")`, variants: [
    { code: String.raw`import numpy as np
def eigvec(A, lam):
    return np.array([-5., -5.]) if lam == 3 else np.array([2., -2.])
`, pass: true },
    { code: String.raw`import numpy as np
def eigvec(A, lam):
    return np.array([1., 1.001]) if lam == 3 else np.array([1., -1.])
`, pass: false },
    { code: String.raw`import numpy as np
def eigvec(A, lam):
    return np.zeros(2)
`, pass: false }] });

  L.diagonalization.body = L.diagonalization.body.replace('(the principle behind PageRank).</p>', `(the principle behind PageRank).</p>
<h3>A tiny PageRank</h3>
<p>Four web pages link to each other. $M_{ij}=1/\\text{outdeg}(j)$ if page $j$ links to $i$; with damping $d$ the Google matrix is $G=dM+\\tfrac{1-d}{n}\\mathbf{1}\\mathbf{1}^T$. Ranks are the eigenvector of $G$ for $\\lambda=1$, found by power iteration. Click two pages to toggle a link.</p>
<div data-widget="pagerank"></div>`);
  L.diagonalization.cells.splice(1, 0, { title: 'PageRank by power iteration vs eig', code: String.raw`import numpy as np
links = {0: [1, 2], 1: [2], 2: [0], 3: [0, 2]}          # page j -> pages it links to
n, d = 4, 0.85
M = np.zeros((n, n))
for j, outs in links.items():
    for i in outs: M[i, j] = 1 / len(outs)
G = d * M + (1 - d) / n
r = np.full(n, 1 / n)
for _ in range(100): r = G @ r
lam, V = np.linalg.eig(G); v = np.real(V[:, np.argmax(np.real(lam))]); v = v / v.sum()
print("power iteration:", np.round(r, 4)); print("eigenvector    :", np.round(v, 4)); print("columns sum to 1:", G.sum(0))` });

  L.pca.cells.splice(1, 0, { title: 'PCA on real handwritten digits (scikit-learn in Pyodide)', predict: 'How many of the 64 principal components do you think are needed to keep 90% of the variance of 8×8 digit images?', code: String.raw`import numpy as np
from sklearn.datasets import load_digits
X, y = load_digits(return_X_y=True)            # 1797 images, 8x8 = 64 pixels each
Xc = X - X.mean(0)
U, s, Vt = np.linalg.svd(Xc, full_matrices=False)
ratio = s ** 2 / (s ** 2).sum()
print("data shape:", X.shape)
print("variance explained by first 2 PCs:", ratio[:2].round(3), "total", ratio[:2].sum().round(3))
print("PCs needed for 90% variance:", int(np.searchsorted(np.cumsum(ratio), 0.90) + 1))
from sklearn.decomposition import PCA
Z = PCA(n_components=2).fit_transform(X)
print("matches sklearn PCA (up to sign):", np.allclose(np.abs(Z), np.abs(Xc @ Vt[:2].T)))
import matplotlib.pyplot as plt
plt.figure(figsize=(4.5, 4)); sc = plt.scatter(Z[:, 0], Z[:, 1], c=y, s=6, cmap="tab10"); plt.colorbar(sc, label="digit"); plt.title("Digits projected on PC1, PC2")` });

  L['ml-nn'].body = L['ml-nn'].body.replace('<h3>Backprop is linear algebra</h3>', `<p>Choose <b>two stacked linear layers</b> in the menu: $W_2(W_1x+b)=(W_2W_1)x+W_2b$ is still one affine map, so the grid stays straight no matter how many layers you stack. Switch to ReLU and the grid folds.</p>
<h3>Backprop is linear algebra</h3>`);
  L['ml-nn'].cells.splice(1, 0, { title: 'Stacked linear layers collapse', predict: 'If we stack three linear layers without activations, can a single matrix reproduce the output exactly?', code: String.raw`import numpy as np
r = np.random.default_rng(0); X = r.normal(size=(5, 4))
W1, W2, W3 = r.normal(size=(4, 8)), r.normal(size=(8, 8)), r.normal(size=(8, 3))
deep = ((X @ W1) @ W2) @ W3
W = W1 @ W2 @ W3
print("three linear layers == one matrix:", np.allclose(deep, X @ W), " combined shape:", W.shape)
relu = lambda z: np.maximum(0, z)
deep_relu = relu(relu(X @ W1) @ W2) @ W3
best = np.linalg.lstsq(X, deep_relu, rcond=None)[0]
print("with ReLU, best single linear fit error:", np.linalg.norm(X @ best - deep_relu).round(3))` });
  L['ml-attention'].body = L['ml-attention'].body.replace('<div data-widget="attentionPlay"></div>', '<p>Open “Edit the embeddings X” to change any entry and watch both heatmaps update.</p>\n<div data-widget="attentionPlay"></div>');

  // predict-before-you-run prompts on existing cells
  const pred = { vectors: [0, 'What will 1.5 * u be for u = (2, 1)? What is ||u||?'], matmul: [0, 'Will AB and BA be equal for a rotation and a shear?'], determinant: [0, 'Will det(AB) equal det(A)·det(B) exactly, or only to many decimal places?'], eigen: [0, 'Before running: what are the eigenvalues of [[2,1],[1,2]]? (Hint: trace 4, det 3.)'], svd: [0, 'How many singular values do you need for the error to drop below 10%?'] };
  Object.entries(pred).forEach(([id, [k, t]]) => { L[id].cells[k].predict = t; });

  // final teaching order
  const ORDER = ['why', 'vectors', 'dot', 'axioms', 'span', 'basis', 'linear-maps', 'matmul', 'systems', 'determinant', 'inverse', 'numerics', 'subspaces', 'projection', 'least-squares', 'gram-schmidt', 'change-basis', 'eigen', 'diagonalization', 'spd', 'svd', 'covariance', 'pca', 'gradients', 'calculus', 'ml-regression', 'batches', 'ml-nn', 'ml-attention'];
  // Predict-before-run prompts for the first demo cell of lessons that did not have one yet.
  const PREDICT = {
    why: 'Before running: will the blended first pixel be closer to img1, closer to img2, or exactly halfway between them?',
    dot: 'Before running: which word will score highest against the query, and will an unrelated word score near 1, near 0, or below 0?',
    axioms: 'Before running: which checks will print True for ordinary float vectors, and what will 200 + 100 give for 8-bit pixels?',
    basis: 'Before running: v2 was built out of v1 and v3. Will the three vectors be independent?',
    'linear-maps': 'Before running: will R @ e1 equal the first column of R, and will rotating x change its length?',
    inverse: 'Before running: on the nearly singular Hilbert matrix, which will be more accurate, multiplying by inv(H) or calling solve?',
    subspaces: 'Before running: guess the rank and the nullity (columns minus rank). Will A times the null-space vector be exactly zero, or just tiny?',
    projection: 'Before running: will projecting twice change anything (is P @ P equal to P)? What should A^T e be?',
    'gram-schmidt': 'Before running: what should Q^T Q be, and will R be upper or lower triangular?',
    'change-basis': 'Before running: will the trace and the determinant change when we switch from A to B^-1 A B?',
    diagonalization: 'Before running: will A^10 computed through the eigenvalues agree with multiplying A by itself ten times?',
    spd: 'Before running: will the eigenvectors of this symmetric matrix come out orthogonal (Q^T Q = I)? Will the Cholesky factorisation succeed?',
    gradients: 'Before running: what shapes do you expect for J_f, J_g and the product J_g @ J_f?',
    calculus: 'Before running: will the analytic gradient match the finite-difference estimate exactly, or only to about six decimal places?',
    'ml-regression': 'Before running: as the polynomial degree grows with lambda = 0, will the test error keep going down?',
    'ml-attention': 'Before running: what must each row of the attention weights sum to, and what shape will the output have?',
  };
  Object.entries(PREDICT).forEach(([id, text]) => { const l = LA.LESSONS.find((x) => x.id === id); const c = l && l.cells.find((x) => !x.check && !x.predict); if (c) c.predict = text; });
  LA.LESSONS.sort((a, b) => ORDER.indexOf(a.id) - ORDER.indexOf(b.id));
  if (LA.LESSONS.some((l) => ORDER.indexOf(l.id) < 0)) console.error('lesson missing from ORDER');
})();
