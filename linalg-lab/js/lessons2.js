/* Lesson content, part 2: geometry, decompositions, calculus, ML capstones. */
LA.LESSONS.push(
{
  id: 'dot', part: 'p3', title: 'Dot products, norms & orthogonality', minutes: 20, prereqs: ['vectors'], ml: ['Cosine similarity / retrieval', 'Linear classifiers wᵀx + b', 'Attention scores', 'Regularisation norms (L1, L2)'],
  summary: 'a·b = Σaᵢbᵢ = ‖a‖‖b‖cos θ measures alignment. Zero means perpendicular. Norms measure size.',
  body: String.raw`
$$a\cdot b=a^Tb=\sum_i a_ib_i=\|a\|\,\|b\|\cos\theta,\qquad \|a\|=\sqrt{a^Ta},\qquad \cos\theta=\frac{a^Tb}{\|a\|\|b\|}.$$
<p>Drag $a$ and $b$. The green arrow is the projection (the “shadow”) of $b$ onto $a$’s direction; its signed length is $a^Tb/\|a\|$. Make them perpendicular and the dot product is 0.</p>
<div data-widget="dotPlay"></div>
<ul><li><b>Orthogonal</b>: $a^Tb=0$ (perpendicular). <b>Orthonormal</b> set: vectors that are mutually orthogonal and each of length 1, like $(1,0)$ and $(0,1)$.</li>
<li><b>Cauchy–Schwarz</b>: $|a^Tb|\le\|a\|\|b\|$, so cosine similarity always lies in $[-1,1]$. <b>Triangle inequality</b>: $\|a+b\|\le\|a\|+\|b\|$.</li>
<li><b>Other ways to measure size</b>: $\|x\|_1=\sum|x_i|$ (“taxicab” length) and $\|x\|_\infty=\max|x_i|$ (largest entry). The usual length $\|x\|$ is also written $\|x\|_2$.</li></ul>
<p>Search engines compare a query vector with every document vector and show the documents with the highest cosine similarity first; recommenders do the same with user and item vectors.</p>
<div class="callout ahead"><b>Looking ahead.</b> A linear classifier predicts $\text{sign}(w^Tx+b)$ — which side of the hyperplane $w^Tx+b=0$ you are on. Attention scores in transformers are dot products $q^Tk$. Matrices whose columns are orthonormal ($Q^TQ=I$) appear in Gram–Schmidt.</div>`,
  cells: [
    { title: 'Similarity search with cosine', code: String.raw`import numpy as np
docs = {"cats": [0.9, 0.1, 0.0], "dogs": [0.8, 0.3, 0.1], "stocks": [0.0, 0.2, 0.95], "pets": [0.85, 0.2, 0.05]}
q = np.array([0.88, 0.15, 0.02])
def cos(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
for name, v in sorted(docs.items(), key=lambda kv: -cos(q, np.array(kv[1]))):
    print(f"{name:7s} {cos(q, np.array(v)):.4f}")
a, b = np.array([3., 1.]), np.array([1., 2.5])
print("angle (deg):", np.degrees(np.arccos(cos(a, b))))` },
    { id: 'dot-ex', title: 'Cosine similarity and the best match', prompt: String.raw`Write <code>cosine(a, b)</code> returning $\frac{a^Tb}{\|a\|\|b\|}$, and <code>best_match(q, docs)</code> returning the <i>key</i> of the dictionary entry most similar to <code>q</code>. Predict first: is the best match for $q=(1,0)$ among $(2,0.1)$ and $(10,5)$ the longer vector?`, code: String.raw`import numpy as np
def cosine(a, b):
    # your code here
    pass

def best_match(q, docs):
    # docs: dict name -> vector
    pass
`, solution: String.raw`import numpy as np
def cosine(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def best_match(q, docs):
    return max(docs, key=lambda k: cosine(q, docs[k]))
`, check: String.raw`import numpy as np
assert np.isclose(cosine([1, 0], [0, 3]), 0), "perpendicular vectors must give 0"
assert np.isclose(cosine([1, 2], [-2, -4]), -1), "opposite directions must give -1"
assert np.isclose(cosine([1, 2], [10, 20]), 1), "cosine must ignore length (did you forget to divide by both norms?)"
assert best_match(np.array([1., 0.]), {"short": [2, 0.1], "long": [10, 5]}) == "short", "length must not matter: the short vector points closer to q"
print("cosine ignores length; best_match picks the closest direction")` },
  ],
  quiz: [
    { q: '(1, 2, 3)·(4, −5, 6) = ?', options: ['12', '32', '0', '−12'], answer: 0, why: '4 − 10 + 18 = 12.' },
    { q: 'If Q has orthonormal columns and is square, Q⁻¹ = ?', options: ['Q', 'Qᵀ', '−Q', 'It may not exist'], answer: 1, why: 'QᵀQ = I.' },
  ],
},
{
  id: 'projection', part: 'p3', title: 'Projections', minutes: 15, prereqs: ['dot', 'subspaces'], ml: ['Least squares predictions ŷ = Py', 'PCA reconstruction', 'Removing a bias direction from embeddings'],
  summary: 'The closest point to b on a line or subspace is the orthogonal projection: the error is perpendicular to the subspace.',
  body: String.raw`
<p>To project $b$ onto the line through $a$, require the error $e=b-\hat x a$ to be perpendicular to $a$: $a^T(b-\hat x a)=0$, so
$$\hat x=\frac{a^Tb}{a^Ta},\qquad p=\hat x\,a,\qquad P=\frac{aa^T}{a^Ta}.$$
Drag $a$ and $b$; the readout confirms $a^Te=0$.</p>
<div data-widget="projectionPlay"></div>
<p>Onto the column space of a matrix $A$ (independent columns): the same “error ⟂ subspace” condition $A^T(b-A\hat x)=0$ gives
$$A^TA\hat x=A^Tb,\qquad P=A(A^TA)^{-1}A^T,\qquad P^2=P,\ P^T=P.$$
With orthonormal columns $Q$ this simplifies to $P=QQ^T$.</p>
<div class="callout"><b>ML:</b> a linear regression’s fitted values are a projection $\hat y = Py$ of the targets onto the span of the features. “Debiasing” word embeddings removes the component along a bias direction $u$: $x - (u^Tx)u$.</div>`,
  cells: [
    { title: 'Projection matrices', code: String.raw`import numpy as np
A = np.array([[1., 0.], [1., 1.], [1., 2.]])
P = A @ np.linalg.inv(A.T @ A) @ A.T
b = np.array([6., 0., 0.])
p = P @ b; e = b - p
print("p =", p, " e =", e)
print("P^2 == P:", np.allclose(P @ P, P), "  P symmetric:", np.allclose(P, P.T))
print("A^T e =", np.round(A.T @ e, 12))` },
    { id: 'proj-ex', title: 'Project onto a line', prompt: String.raw`Write <code>project(b, a)</code> returning the projection of b onto the line spanned by a.`, code: String.raw`import numpy as np
def project(b, a):
    # your code here
    pass
`, solution: String.raw`import numpy as np
def project(b, a):
    return (a @ b) / (a @ a) * a
`, check: String.raw`import numpy as np
a = np.array([3., 1.]); b = np.array([1., 3.]); p = project(b, a)
assert np.isclose(a @ (b - p), 0) and np.allclose(p, [1.8, 0.6])
print("p =", p)` },
  ],
  quiz: [
    { q: 'Projecting b = (1, 3) onto a = (3, 1) gives…', options: ['(1.8, 0.6)', '(3, 1)', '(0.6, 1.8)', '(1, 3)'], answer: 0, why: 'aᵀb/aᵀa = 6/10 = 0.6; 0.6·(3,1).' },
    { q: 'A projection matrix P always satisfies…', options: ['P² = P', 'P = I', 'det P = 1', 'P⁻¹ = P'], answer: 0, why: 'Projecting twice changes nothing.' },
  ],
},
{
  id: 'least-squares', part: 'p3', title: 'Least squares', minutes: 20, prereqs: ['projection', 'systems', 'numerics'], ml: ['Linear regression', 'Calibration', 'Polynomial / feature regression'],
  summary: 'When Ax = b has no solution, minimise ‖Ax − b‖². The answer solves the normal equations AᵀAx̂ = Aᵀb — a projection.',
  body: String.raw`
<p>More equations than unknowns (data points vs. parameters) almost never have an exact solution. Least squares chooses the $\hat x$ that minimises the sum of squared residuals:
$$\hat x=\arg\min_x\|Ax-b\|^2\quad\Longrightarrow\quad A^TA\hat x=A^Tb.$$
For a line $y\approx c+mx$, the rows of $A$ are $[1,\ x_i]$. Drag points, click to add more, toggle the squares being minimised:</p>
<div data-widget="leastSquares"></div>
<ul><li>Geometrically: $A\hat x$ is the projection of $b$ onto $C(A)$ (previous lesson).</li>
<li>Numerically: prefer a library routine (<code>np.linalg.lstsq</code>) to forming $A^TA$, which squares the condition number.</li></ul>`,
  cells: [
    { title: 'Three ways to the same fit', code: String.raw`import numpy as np
x = np.array([-3, -2, -1, 0, 1, 2, 3.]); y = np.array([-1.6, -1.4, 0.2, 0.4, 1.6, 1.5, 3.1])
A = np.column_stack([np.ones_like(x), x])
th_normal = np.linalg.solve(A.T @ A, A.T @ y)
th_lstsq = np.linalg.lstsq(A, y, rcond=None)[0]
print("normal eq:", th_normal); print("lstsq    :", th_lstsq)
print("SSE =", np.sum((A @ th_normal - y) ** 2))` },
    { id: 'ls-ex', title: 'Fit a parabola', prompt: String.raw`Fit $y\approx \theta_0+\theta_1x+\theta_2x^2$ by least squares. Return <code>theta</code> (length 3) using the normal equations.`, code: String.raw`import numpy as np
def fit_parabola(x, y):
    # build the design matrix A with columns 1, x, x^2, then solve A^T A theta = A^T y
    pass
`, solution: String.raw`import numpy as np
def fit_parabola(x, y):
    A = np.column_stack([np.ones_like(x), x, x ** 2])
    return np.linalg.solve(A.T @ A, A.T @ y)
`, check: String.raw`import numpy as np
x = np.linspace(-2, 2, 30); y = 1 - 2 * x + 0.5 * x ** 2
assert np.allclose(fit_parabola(x, y), [1, -2, 0.5])
y2 = y + np.random.default_rng(0).normal(scale=0.1, size=30)
assert np.allclose(fit_parabola(x, y2), np.polyfit(x, y2, 2)[::-1])
print("theta =", np.round(fit_parabola(x, y2), 3))` },
  ],
  quiz: [
    { q: 'At the least-squares solution, the residual b − Ax̂ is…', options: ['zero', 'orthogonal to every column of A', 'parallel to b', 'an eigenvector of A'], answer: 1, why: 'Aᵀ(b − Ax̂) = 0.' },
    { q: 'Why avoid forming AᵀA in ill-conditioned problems?', options: ['It is not symmetric', 'It squares the condition number', 'It is always singular', 'It changes the solution'], answer: 1, why: 'κ(AᵀA) = κ(A)².' },
  ],
},
{
  id: 'gram-schmidt', part: 'p3', title: 'Gram–Schmidt and QR', minutes: 15, prereqs: ['projection'], ml: ['Stable least squares', 'Orthogonal weight initialisation', 'QR algorithm for eigenvalues'],
  summary: 'Turn any independent vectors into an orthonormal basis by subtracting projections. Bookkeeping gives A = QR.',
  body: String.raw`
<p>Take $v_1,v_2,v_3$. Keep the direction of $v_1$; from $v_2$ remove its component along $q_1$; from $v_3$ remove components along $q_1,q_2$; normalise each:</p>
$$q_1=\frac{v_1}{\|v_1\|},\quad w_k=v_k-\sum_{j<k}(q_j^Tv_k)\,q_j,\quad q_k=\frac{w_k}{\|w_k\|}.$$
<p>Step through it in 3D (drag to rotate). The coefficients $q_j^Tv_k$ fill an upper-triangular $R$, so $A=QR$.</p>
<div data-widget="gramSchmidt"></div>
<div class="callout"><b>Why it matters:</b> with $A=QR$, least squares becomes $R\hat x=Q^Tb$ (triangular, stable). Orthogonal matrices have condition number 1. Libraries use Householder reflections (more stable than classical Gram–Schmidt), but the idea is identical.</div>`,
  cells: [
    { title: 'QR in NumPy', code: String.raw`import numpy as np
A = np.array([[2., 1., 0.5], [0.5, 1.5, 0.8], [0.3, 0.2, 1.6]])   # columns v1, v2, v3
Q, R = np.linalg.qr(A)
print("Q^T Q =\n", np.round(Q.T @ Q, 10)); print("R =\n", np.round(R, 4))
print("QR == A:", np.allclose(Q @ R, A))` },
    { id: 'gs-ex', title: 'Implement Gram–Schmidt', prompt: String.raw`Implement <code>gram_schmidt(A)</code> returning <code>Q</code> with orthonormal columns spanning the same space as the columns of <code>A</code> (assume independent columns).`, code: String.raw`import numpy as np
def gram_schmidt(A):
    m, n = A.shape; Q = np.zeros((m, n))
    for k in range(n):
        w = A[:, k].copy()
        # subtract projections onto previous q's, then normalise
    return Q
`, solution: String.raw`import numpy as np
def gram_schmidt(A):
    m, n = A.shape; Q = np.zeros((m, n))
    for k in range(n):
        w = A[:, k].copy()
        for j in range(k):
            w -= (Q[:, j] @ A[:, k]) * Q[:, j]
        Q[:, k] = w / np.linalg.norm(w)
    return Q
`, check: String.raw`import numpy as np
A = np.random.default_rng(2).normal(size=(5, 3)); Q = gram_schmidt(A)
assert np.allclose(Q.T @ Q, np.eye(3))
R = Q.T @ A; assert np.allclose(np.tril(R, -1), 0, atol=1e-10) and np.allclose(Q @ R, A)
print("orthonormal, and Q^T A is upper triangular")` },
  ],
  quiz: [
    { q: 'In A = QR from Gram–Schmidt, R is…', options: ['diagonal', 'upper triangular', 'orthogonal', 'symmetric'], answer: 1, why: 'v_k only uses q_1..q_k.' },
    { q: 'Gram–Schmidt fails (divides by zero) when…', options: ['the vectors are dependent', 'the vectors are unit length', 'n = m', 'A is symmetric'], answer: 0, why: 'w_k = 0 for a dependent v_k.' },
  ],
},
{
  id: 'eigen', part: 'p4', title: 'Eigenvalues and eigenvectors', minutes: 25, prereqs: ['determinant', 'subspaces'], ml: ['PCA', 'PageRank / Markov chains', 'Stability of RNNs & optimisation', 'Spectral clustering'],
  summary: 'Eigenvectors are the directions a matrix only stretches: Ax = λx. They reveal what a transformation really does.',
  body: String.raw`
<p>Most vectors get knocked off their line by $A$. The special ones that stay on their own span are <b>eigenvectors</b>, and the stretch factor is the <b>eigenvalue</b>:
$$Ax=\lambda x,\ x\ne0\quad\iff\quad (A-\lambda I)x=0\quad\iff\quad \det(A-\lambda I)=0.$$
Sweep the unit vector $x$ around the circle and watch $Ax$. When they line up (orange), you have found an eigenvector; the faint lines are the eigen-directions.</p>
<div data-widget="eigenPlay"></div>
<ul><li>$\sum\lambda_i=\operatorname{tr}A$ and $\prod\lambda_i=\det A$.</li>
<li>Shears have one repeated eigenvalue but only one eigen-direction (defective). Rotations have complex eigenvalues — no real direction is preserved.</li>
<li>Symmetric matrices always have real eigenvalues and perpendicular eigenvectors (next lessons).</li></ul>
<div class="callout ahead"><b>PageRank</b> is the dominant eigenvector of the web’s link matrix (fast.ai lesson 7). The stability of an RNN or of gradient descent is governed by eigenvalue magnitudes: $|\lambda|>1$ explodes, $|\lambda|<1$ vanishes.</div>`,
  cells: [
    { title: 'eig in NumPy', code: String.raw`import numpy as np
A = np.array([[2., 1.], [1., 2.]])
vals, vecs = np.linalg.eig(A)
print("eigenvalues:", vals); print("eigenvectors (columns):\n", vecs)
for l, v in zip(vals, vecs.T): print("A v - l v =", A @ v - l * v)
print("trace =", np.trace(A), " sum =", vals.sum(), " det =", np.linalg.det(A), " prod =", vals.prod())
print("rotation eigenvalues:", np.linalg.eigvals(np.array([[0., -1.], [1., 0.]])))` },
    { id: 'eig-ex', title: 'Eigenvalues of a 2×2 by hand', prompt: String.raw`Write <code>eig2(A)</code> returning the two eigenvalues (largest first) of a 2×2 matrix with real eigenvalues, using $\lambda=\frac{\operatorname{tr}}{2}\pm\sqrt{\frac{\operatorname{tr}^2}{4}-\det}$.`, code: String.raw`import numpy as np
def eig2(A):
    # your code here
    pass
`, solution: String.raw`import numpy as np
def eig2(A):
    tr = A[0, 0] + A[1, 1]; det = A[0, 0] * A[1, 1] - A[0, 1] * A[1, 0]
    s = np.sqrt(tr * tr / 4 - det)
    return tr / 2 + s, tr / 2 - s
`, check: String.raw`import numpy as np
for A in [np.array([[2., 1.], [1., 2.]]), np.array([[4., 1.], [2., 3.]]), np.array([[3., 0.], [0., 0.5]])]:
    assert np.allclose(sorted(eig2(A)), sorted(np.linalg.eigvals(A).real))
print("eig2([[4,1],[2,3]]) =", eig2(np.array([[4., 1.], [2., 3.]])))` },
  ],
  quiz: [
    { q: 'Eigenvalues of [[2, 1], [1, 2]]?', options: ['1 and 3', '2 and 2', '0 and 4', '−1 and 3'], answer: 0, why: 'tr = 4, det = 3 ⇒ λ² − 4λ + 3 = 0.' },
    { q: 'A 2D rotation by 90° has…', options: ['eigenvalues ±1', 'complex eigenvalues ±i', 'eigenvalue 0', 'two real eigenvectors'], answer: 1, why: 'No direction stays on its own line.' },
  ],
},
{
  id: 'diagonalization', part: 'p4', title: 'Diagonalisation and powers', minutes: 20, prereqs: ['eigen', 'basis'], ml: ['Power iteration / PageRank', 'Markov chain steady states', 'Linear dynamical systems'],
  summary: 'With n independent eigenvectors, A = SΛS⁻¹. Then Aᵏ = SΛᵏS⁻¹, and repeated multiplication aligns with the dominant eigenvector.',
  body: String.raw`
<p>Put the eigenvectors in the columns of $S$ and the eigenvalues on the diagonal of $\Lambda$. Then $AS=S\Lambda$, so
$$A=S\Lambda S^{-1},\qquad A^k=S\Lambda^kS^{-1}.$$
In the eigenvector basis, $A$ is just independent scaling along each axis — a change of basis that makes the matrix diagonal.</p>
<p>Below, $x_0$ (draggable) is multiplied by $A$ again and again. The component along the eigenvector with the largest $|\lambda|$ wins, so $A^kx_0$ swings onto that line. This is the <b>power method</b>.</p>
<div data-widget="powerPlay"></div>
<p>The default matrix has columns summing to 1 — a <b>Markov matrix</b>. Its dominant eigenvalue is 1 and its eigenvector is the steady-state distribution (the principle behind PageRank).</p>`,
  cells: [
    { title: 'A = SΛS⁻¹ and the power method', code: String.raw`import numpy as np
A = np.array([[0.9, 0.3], [0.1, 0.7]])
lam, S = np.linalg.eig(A)
print("eigenvalues:", lam)
print("S Λ S^-1 == A:", np.allclose(S @ np.diag(lam) @ np.linalg.inv(S), A))
A10 = S @ np.diag(lam ** 10) @ np.linalg.inv(S); print("A^10 via eig == matrix_power:", np.allclose(A10, np.linalg.matrix_power(A, 10)))
x = np.array([1., 0.])
for k in range(50): x = A @ x; x = x / x.sum()
print("steady state (power method):", x)
v = S[:, np.argmax(lam)]; print("dominant eigenvector, normalised:", v / v.sum())` },
    { id: 'diag-ex', title: 'Power iteration', prompt: String.raw`Implement <code>power_iteration(A, iters=200)</code> returning <code>(lam, v)</code>: the dominant eigenvalue and a unit eigenvector. Normalise each step; estimate $\lambda=v^TAv$.`, code: String.raw`import numpy as np
def power_iteration(A, iters=200):
    v = np.ones(A.shape[0])
    # your code here
    pass
`, solution: String.raw`import numpy as np
def power_iteration(A, iters=200):
    v = np.ones(A.shape[0])
    for _ in range(iters):
        v = A @ v
        v = v / np.linalg.norm(v)
    return v @ A @ v, v
`, check: String.raw`import numpy as np
A = np.array([[2., 1., 0.], [1., 3., 1.], [0., 1., 4.]])
lam, v = power_iteration(A)
assert np.isclose(lam, np.linalg.eigvalsh(A).max()) and np.allclose(A @ v, lam * v, atol=1e-8)
print("dominant eigenvalue:", lam)` },
  ],
  quiz: [
    { q: 'If A = SΛS⁻¹, then A³ = ?', options: ['S³Λ³S⁻³', 'SΛ³S⁻¹', '3SΛS⁻¹', 'Λ³'], answer: 1, why: 'Inner S⁻¹S pairs cancel.' },
    { q: 'Power iteration converges to the eigenvector with…', options: ['smallest |λ|', 'largest |λ|', 'λ = 0', 'complex λ'], answer: 1, why: 'Its component grows fastest.' },
  ],
},
{
  id: 'spd', part: 'p4', title: 'Symmetric matrices & positive definiteness', minutes: 20, prereqs: ['eigen', 'dot'], ml: ['Covariance matrices', 'Hessians & convexity', 'Kernel (Gram) matrices'],
  summary: 'Symmetric S = QΛQᵀ (spectral theorem). S is positive definite iff xᵀSx > 0 for all x ≠ 0 iff all λ > 0 — a bowl.',
  body: String.raw`
<p><b>Spectral theorem.</b> A real symmetric matrix has real eigenvalues and an orthonormal basis of eigenvectors:
$$S=S^T\ \Longrightarrow\ S=Q\Lambda Q^T=\sum_i\lambda_i q_iq_i^T.$$
The <b>quadratic form</b> $f(x)=x^TSx$ is a surface. Adjust the entries and watch it change between a bowl, a valley, and a saddle; the arrows are the eigenvectors (the axes of the contour ellipses).</p>
<div data-widget="quadForm"></div>
<h3>Equivalent tests for positive definite (PD)</h3>
<ul><li>$x^TSx&gt;0$ for every $x\ne0$;</li><li>all eigenvalues $&gt;0$;</li><li>all leading principal minors $&gt;0$ (2×2: $a&gt;0$ and $ac-b^2&gt;0$);</li><li>$S=R^TR$ with $R$ having independent columns (Cholesky exists).</li></ul>
<div class="callout"><b>Always PSD:</b> any “Gram” matrix $X^TX$ is positive semidefinite, because $v^TX^TXv=\|Xv\|^2\ge0$.</div>
<div class="callout ahead"><b>ML:</b> covariance matrices $\tfrac1{n-1}X_c^TX_c$ and kernel matrices are therefore always positive semidefinite. A loss is convex where its Hessian is PSD; a PD Hessian means a strict local minimum. Gradient descent speed depends on $\lambda_{max}/\lambda_{min}$.</div>`,
  cells: [
    { title: 'Spectral theorem and PD tests', code: String.raw`import numpy as np
S = np.array([[2., 0.8], [0.8, 1.]])
lam, Q = np.linalg.eigh(S)
print("eigenvalues:", lam, " Q^T Q = I:", np.allclose(Q.T @ Q, np.eye(2)))
print("Q Λ Q^T == S:", np.allclose(Q @ np.diag(lam) @ Q.T, S))
print("Cholesky L:\n", np.linalg.cholesky(S))
X = np.random.default_rng(0).normal(size=(100, 3)); G = X.T @ X
print("Gram matrix X^T X eigenvalues (all >= 0):", np.linalg.eigvalsh(G))` },
    { id: 'spd-ex', title: 'Classify a symmetric matrix', prompt: String.raw`Write <code>classify(S)</code> returning one of <code>"positive definite"</code>, <code>"positive semidefinite"</code>, <code>"indefinite"</code>, <code>"negative definite"</code>, <code>"negative semidefinite"</code> using eigenvalues (tolerance 1e-10).`, code: String.raw`import numpy as np
def classify(S, tol=1e-10):
    lam = np.linalg.eigvalsh(S)
    # your code here
    pass
`, solution: String.raw`import numpy as np
def classify(S, tol=1e-10):
    lam = np.linalg.eigvalsh(S)
    if np.all(lam > tol): return "positive definite"
    if np.all(lam < -tol): return "negative definite"
    if np.all(lam >= -tol): return "positive semidefinite"
    if np.all(lam <= tol): return "negative semidefinite"
    return "indefinite"
`, check: String.raw`import numpy as np
assert classify(np.array([[2., 0.8], [0.8, 1.]])) == "positive definite"
assert classify(np.array([[1., 1.], [1., 1.]])) == "positive semidefinite"
assert classify(np.array([[1., 2.], [2., 1.]])) == "indefinite"
assert classify(-np.eye(3)) == "negative definite"
print("all cases classified")` },
  ],
  quiz: [
    { q: 'Is [[1, 2], [2, 1]] positive definite?', options: ['Yes', 'No — eigenvalues 3 and −1 (saddle)', 'Only semidefinite', 'Cannot tell'], answer: 1, why: 'det = 1 − 4 = −3 < 0.' },
    { q: 'Eigenvectors of a symmetric matrix (distinct λ) are…', options: ['parallel', 'orthogonal', 'complex', 'all equal'], answer: 1, why: 'Spectral theorem.' },
  ],
},
{
  id: 'svd', part: 'p4', title: 'The Singular Value Decomposition', minutes: 30, prereqs: ['spd', 'gram-schmidt', 'subspaces'], ml: ['Image/model compression', 'Recommender systems', 'Pseudo-inverse & lstsq', 'LoRA / low-rank adapters', 'Latent semantic analysis'],
  summary: 'Every matrix is rotate · stretch · rotate: A = UΣVᵀ. Truncating to the top k singular values gives the best rank-k approximation.',
  body: String.raw`
<p>For <i>any</i> $A\in\mathbb{R}^{m\times n}$ (not just square or symmetric):
$$A=U\Sigma V^T=\sum_{i=1}^{r}\sigma_i\,u_iv_i^T,\qquad \sigma_1\ge\sigma_2\ge\dots\ge0,$$
with $U,V$ orthogonal. $v_i$ are eigenvectors of $A^TA$, $u_i$ of $AA^T$, and $\sigma_i^2$ their eigenvalues. Step through what $A$ does to the unit circle: rotate ($V^T$), stretch ($\Sigma$), rotate ($U$).</p>
<div data-widget="svdGeometry"></div>
<h3>Image compression with a rank slider</h3>
<p>A grayscale image is a matrix. Keeping only the top $k$ terms $\sigma_iu_iv_i^T$ gives $A_k$, the <b>best</b> rank-$k$ approximation (Eckart–Young): no other rank-$k$ matrix is closer in Frobenius or spectral norm. The error is exactly the energy in the discarded singular values. (Computed live in your browser with a one-sided Jacobi SVD; upload your own picture.)</p>
<div data-widget="svdImage"></div>
<ul><li>$\operatorname{rank}A$ = number of non-zero $\sigma_i$; $\|A\|_2=\sigma_1$; $\|A\|_F^2=\sum\sigma_i^2$; condition number $\sigma_1/\sigma_{\min}$ (smallest *nonzero* singular value; $\sigma_1/\sigma_r$ where $r=\operatorname{rank}A$).</li>
<li>Pseudo-inverse $A^+=V\Sigma^+U^T$ gives the minimum-norm least-squares solution $x=A^+b$.</li>
<li>The four fundamental subspaces come straight out: first $r$ columns of $U$ span $C(A)$, last $n-r$ columns of $V$ span $N(A)$.</li></ul>`,
  cells: [
    { title: 'SVD compression in NumPy (with a plot)', code: String.raw`import numpy as np
import matplotlib.pyplot as plt
r = np.random.default_rng(0)
y, x = np.mgrid[0:64, 0:64] / 64
img = (np.sin(8 * x) * np.cos(5 * y) > 0).astype(float) * 0.6 + 0.4 * x   # a synthetic picture
img = img + 0.05 * r.normal(size=img.shape)   # small noise: genuinely full rank, so higher k keeps adding detail
U, s, Vt = np.linalg.svd(img)
fig, ax = plt.subplots(1, 4, figsize=(9, 2.4))
for a, k in zip(ax, [1, 3, 8, 64]):
    Ak = U[:, :k] @ np.diag(s[:k]) @ Vt[:k]
    a.imshow(Ak, cmap="gray"); a.set_title(f"k={k}"); a.axis("off")
plt.tight_layout()
k = 8; err = np.linalg.norm(img - U[:, :k] @ np.diag(s[:k]) @ Vt[:k])
print("relative error ||A - A_8||_F / ||A||_F =", err / np.linalg.norm(img))
print("sqrt(sum of discarded s^2) / ||A||_F =", np.sqrt((s[k:] ** 2).sum()) / np.linalg.norm(img))` },
    { id: 'svd-ex', title: 'Best rank-k approximation', prompt: String.raw`Write <code>rank_k(A, k)</code> returning the best rank-k approximation of A via the SVD.`, code: String.raw`import numpy as np
def rank_k(A, k):
    # your code here
    pass
`, solution: String.raw`import numpy as np
def rank_k(A, k):
    U, s, Vt = np.linalg.svd(A, full_matrices=False)
    return U[:, :k] @ np.diag(s[:k]) @ Vt[:k]
`, check: String.raw`import numpy as np
A = np.random.default_rng(1).normal(size=(20, 12)); s = np.linalg.svd(A, compute_uv=False)
B = rank_k(A, 4); assert np.linalg.matrix_rank(B) == 4
assert np.isclose(np.linalg.norm(A - B), np.sqrt((s[4:] ** 2).sum()))
assert np.isclose(np.linalg.norm(A - B, 2), s[4])
print("Eckart-Young verified: ||A - A_4||_2 = sigma_5 =", round(s[4], 4))` },
  ],
  quiz: [
    { q: 'The SVD exists for…', options: ['square matrices only', 'symmetric matrices only', 'every real matrix', 'invertible matrices only'], answer: 2, why: 'That is its superpower.' },
    { q: 'Storage for a rank-k approximation of an m×n matrix (U_k, σ, V_k)?', options: ['mn', 'k(m + n + 1)', 'k²', 'm + n'], answer: 1, why: 'k columns of U and V plus k singular values.' },
  ],
},
{
  id: 'pca', part: 'p4', title: 'Principal Component Analysis', minutes: 25, prereqs: ['svd', 'spd', 'projection'], ml: ['Dimensionality reduction', 'Visualisation', 'Denoising / whitening', 'Eigenfaces'],
  summary: 'Centre the data, find the eigenvectors of the covariance (= right singular vectors of the data). Project onto the top few.',
  body: String.raw`
<p>Data $X\in\mathbb{R}^{n\times d}$ (rows = samples). PCA finds orthogonal directions of maximum variance:</p>
<ol><li>Centre: $X_c=X-\mathbf{1}\mu^T$.</li><li>Covariance $\Sigma=\tfrac1{n-1}X_c^TX_c$ (symmetric PSD).</li><li>Eigen-decompose $\Sigma=Q\Lambda Q^T$; columns of $Q$ are the principal components, $\lambda_i$ the variance along each.</li><li>Project: $Z=X_cQ_k$ (keep top $k$). Reconstruction $\hat X=ZQ_k^T+\mathbf{1}\mu^T$.</li></ol>
<p>Equivalently, take the SVD $X_c=U\Sigma V^T$: PCs are columns of $V$ and $\lambda_i=\sigma_i^2/(n-1)$. Why the top eigenvector? Maximising $\operatorname{Var}(X_cw)=w^T\Sigma w$ subject to $\|w\|=1$ gives $\Sigma w=\lambda w$ (CS229 §4.6).</p>
<div data-widget="pcaPlay"></div>
<div class="callout"><b>Use it for:</b> compressing 784-pixel digits to 50 numbers before a classifier, visualising embeddings in 2D, removing noise (drop low-variance directions), eigenfaces. Always <b>centre</b> (and usually standardise) first.</div>`,
  cells: [
    { title: 'PCA two ways (eig vs SVD)', code: String.raw`import numpy as np
r = np.random.default_rng(0)
X = r.normal(size=(500, 2)) @ np.array([[2., 0.], [1.2, 0.4]]) + [3., -1.]
Xc = X - X.mean(0)
C = Xc.T @ Xc / (len(X) - 1)
lam, Q = np.linalg.eigh(C); lam, Q = lam[::-1], Q[:, ::-1]
U, s, Vt = np.linalg.svd(Xc, full_matrices=False)
print("eig variances :", lam); print("svd s^2/(n-1) :", s ** 2 / (len(X) - 1))
print("PC1 (eig) =", Q[:, 0], " PC1 (svd) =", Vt[0], "(same up to sign)")
print("explained variance ratio:", lam / lam.sum())` },
    { id: 'pca-ex', title: 'Implement PCA', prompt: String.raw`Write <code>pca(X, k)</code> returning <code>(Z, components)</code>: the projected data (n×k) and the top-k principal directions as rows (k×d). Use the SVD of the centred data.`, code: String.raw`import numpy as np
def pca(X, k):
    # your code here
    pass
`, solution: String.raw`import numpy as np
def pca(X, k):
    Xc = X - X.mean(axis=0)
    U, s, Vt = np.linalg.svd(Xc, full_matrices=False)
    comps = Vt[:k]
    return Xc @ comps.T, comps
`, check: String.raw`import numpy as np
X = np.random.default_rng(1).normal(size=(200, 5)) @ np.random.default_rng(2).normal(size=(5, 5))
Z, W = pca(X, 2); assert Z.shape == (200, 2) and W.shape == (2, 5)
assert np.allclose(W @ W.T, np.eye(2))
v = np.var(Z, axis=0, ddof=1); top = np.linalg.eigvalsh(np.cov(X, rowvar=False))[::-1][:2]
assert np.allclose(v, top)
print("variance captured by PC1, PC2:", np.round(v, 3))` },
  ],
  quiz: [
    { q: 'Principal components are eigenvectors of…', options: ['X', 'the covariance matrix', 'the identity', 'X + Xᵀ'], answer: 1, why: 'Σ = X_cᵀX_c/(n−1).' },
    { q: 'Forgetting to centre the data makes PC1…', options: ['unchanged', 'point roughly toward the mean', 'always zero', 'complex'], answer: 1, why: 'Uncentred second moments are dominated by the mean.' },
  ],
},
{
  id: 'calculus', part: 'p5', title: 'Matrix calculus & gradient descent', minutes: 30, prereqs: ['spd', 'least-squares'], ml: ['Backpropagation', 'Training any model with gradient descent', 'Conditioning & learning-rate choice'],
  summary: 'Gradients, Jacobians and Hessians in matrix form. Gradient descent on a quadratic reveals why eigenvalues set the learning rate.',
  body: String.raw`
<p>For $f:\mathbb{R}^n\to\mathbb{R}$, the <b>gradient</b> $\nabla f\in\mathbb{R}^n$ collects partial derivatives and points uphill. For $g:\mathbb{R}^n\to\mathbb{R}^m$, the <b>Jacobian</b> $J\in\mathbb{R}^{m\times n}$ has $J_{ij}=\partial g_i/\partial x_j$ — the best linear approximation $g(x+\delta)\approx g(x)+J\delta$. The <b>Hessian</b> $\nabla^2f$ is the matrix of second derivatives.</p>
<table class="tbl"><tr><th>$f(x)$</th><th>$\nabla_x f$</th><th>Hessian</th></tr>
<tr><td>$b^Tx$</td><td>$b$</td><td>$0$</td></tr>
<tr><td>$x^TAx$</td><td>$(A+A^T)x$ ($=2Ax$ if symmetric)</td><td>$A+A^T$</td></tr>
<tr><td>$\|Ax-b\|^2$</td><td>$2A^T(Ax-b)$</td><td>$2A^TA$</td></tr>
<tr><td>$g(Wx)$, chain rule</td><td>$W^T\nabla g$</td><td></td></tr></table>
<p>(These match the CS229 review §4.) <b>Chain rule = multiply Jacobians</b>: for $h=g\circ f$, $J_h=J_g\,J_f$. Evaluating this product right-to-left, one vector at a time, is how ML libraries compute gradients efficiently.</p>
<h3>Gradient descent on a quadratic bowl</h3>
<p>$f(x)=\tfrac12x^TAx-b^Tx$ with $A$ symmetric PD has gradient $Ax-b$ and minimum at $x^*=A^{-1}b$. Drag the start point; raise the learning rate past $2/\lambda_{max}$ and it diverges; increase the curvature to make the bowl elongated (large condition number $\kappa$) and watch it zig-zag.</p>
<div data-widget="gradDescent"></div>
<div class="callout"><b>Why this is the heart of ML optimisation:</b> near a minimum every smooth loss looks like this quadratic, with $A$ = Hessian. Its eigenvalues set the largest stable step size and the convergence speed — the motivation for momentum, Adam, preconditioning and normalisation layers.</div>`,
  cells: [
    { title: 'Check gradients numerically', code: String.raw`import numpy as np
r = np.random.default_rng(0); A = r.normal(size=(4, 3)); b = r.normal(size=4); x = r.normal(size=3)
f = lambda x: np.sum((A @ x - b) ** 2)
grad = 2 * A.T @ (A @ x - b)
eps = 1e-6; num = np.array([(f(x + eps * e) - f(x - eps * e)) / (2 * eps) for e in np.eye(3)])
print("analytic :", grad); print("numerical:", num); print("max diff :", np.abs(grad - num).max())
# Jacobian of g(x) = sin(Wx) (sin applied entry-wise) is diag(cos(Wx)) @ W
W = r.normal(size=(2, 3)); g = lambda x: np.sin(W @ x)
J = np.diag(np.cos(W @ x)) @ W
Jn = np.column_stack([(g(x + eps * e) - g(x - eps * e)) / (2 * eps) for e in np.eye(3)])
print("Jacobian matches:", np.allclose(J, Jn, atol=1e-8))` },
    { id: 'calc-ex', title: 'Gradient descent for least squares', prompt: String.raw`Minimise $L(\theta)=\frac1n\|X\theta-y\|^2$ with gradient descent. Write <code>gd(X, y, lr, steps)</code> returning θ. Its gradient is $\frac2nX^T(X\theta-y)$.`, code: String.raw`import numpy as np
def gd(X, y, lr=0.1, steps=2000):
    theta = np.zeros(X.shape[1])
    # your code here
    return theta
`, solution: String.raw`import numpy as np
def gd(X, y, lr=0.1, steps=2000):
    theta = np.zeros(X.shape[1])
    n = len(y)
    for _ in range(steps):
        theta -= lr * (2 / n) * X.T @ (X @ theta - y)
    return theta
`, check: String.raw`import numpy as np
r = np.random.default_rng(0); X = np.column_stack([np.ones(50), r.normal(size=(50, 2))]); y = X @ [1., -2., 0.5] + 0.01 * r.normal(size=50)
th = gd(X, y); exact = np.linalg.lstsq(X, y, rcond=None)[0]
assert np.allclose(th, exact, atol=1e-6)
print("GD:", np.round(th, 4), " lstsq:", np.round(exact, 4))` },
  ],
  quiz: [
    { q: '∇ₓ(xᵀAx) for symmetric A is…', options: ['Ax', '2Ax', 'xᵀA', 'A'], answer: 1, why: '(A + Aᵀ)x = 2Ax.' },
    { q: 'Gradient descent on ½xᵀAx − bᵀx is stable iff the learning rate η < …', options: ['1/λ_min', '2/λ_max', 'λ_max', 'det A'], answer: 1, why: 'Each eigen-direction contracts by |1 − ηλ|.' },
  ],
},
{
  id: 'ml-regression', part: 'p6', title: 'Capstone: linear regression', minutes: 25, prereqs: ['least-squares', 'calculus', 'inverse'], ml: ['Linear/ridge regression', 'Feature engineering', 'Bias–variance trade-off'],
  summary: 'Design matrix, normal equations, ridge regularisation, and over-fitting — all in one picture.',
  body: String.raw`
<p>Linear regression is least squares with features. Stack examples as rows of a <b>design matrix</b> $X\in\mathbb{R}^{n\times p}$ (features can be non-linear functions of the input, like $1,x,x^2,\dots$ — the model is still linear in $\theta$):
$$\hat\theta=\arg\min_\theta\|X\theta-y\|^2=(X^TX)^{-1}X^Ty,\qquad \text{ridge: }\ \hat\theta=(X^TX+\lambda I)^{-1}X^Ty.$$
Increase the polynomial degree until the curve wiggles wildly between the points (over-fitting); then raise $\lambda$ to tame it. Ridge adds $\lambda$ to every eigenvalue of $X^TX$, improving the condition number.</p>
<div data-widget="regressionPlay"></div>
<ul><li>Probabilistic view (MML book ch. 9): with Gaussian noise, least squares is maximum likelihood; ridge is MAP with a Gaussian prior.</li>
<li>Geometric view: predictions $X\hat\theta$ are the projection of $y$ onto $C(X)$.</li>
<li>Optimisation view: the same $\hat\theta$ is reached by gradient descent (previous lesson).</li></ul>`,
  cells: [
    { title: 'End-to-end regression with a train/test split', code: String.raw`import numpy as np
r = np.random.default_rng(13)
x = np.sort(r.uniform(-3, 3, 18)); y = np.sin(1.1 * x) * 1.6 + r.normal(scale=0.3, size=18)
te = np.zeros(18, bool); te[np.sort(r.permutation(18)[:5])] = True; tr = ~te   # random 70/30 split: 13 train, 5 test
def design(x, d): return np.column_stack([(x / 3) ** k for k in range(d + 1)])
for d in [1, 3, 5, 12]:
    X = design(x[tr], d); th = np.linalg.solve(X.T @ X, X.T @ y[tr])
    mse = lambda m: np.mean((design(x[m], d) @ th - y[m]) ** 2)
    print(f"degree {d:2d} lambda 0     train MSE {mse(tr):.4f}  test MSE {mse(te):.4f}")
print("ridge at degree 12:")
for lam in [0.0, 0.1, 1.0, 10.0]:
    X = design(x[tr], 12); th = np.linalg.solve(X.T @ X + lam * np.eye(13), X.T @ y[tr])
    mse = lambda m: np.mean((design(x[m], 12) @ th - y[m]) ** 2)
    print(f"degree 12 lambda {lam:<4} train MSE {mse(tr):.4f}  test MSE {mse(te):.4f}")` },
    { id: 'reg-ex', title: 'Ridge regression', prompt: String.raw`Implement <code>ridge(X, y, lam)</code> returning $(X^TX+\lambda I)^{-1}X^Ty$ using <code>np.linalg.solve</code> (no explicit inverse).`, code: String.raw`import numpy as np
def ridge(X, y, lam):
    # your code here
    pass
`, solution: String.raw`import numpy as np
def ridge(X, y, lam):
    return np.linalg.solve(X.T @ X + lam * np.eye(X.shape[1]), X.T @ y)
`, check: String.raw`import numpy as np
r = np.random.default_rng(3); X = r.normal(size=(30, 4)); y = r.normal(size=30)
assert np.allclose(ridge(X, y, 0.0), np.linalg.lstsq(X, y, rcond=None)[0])
t1, t2 = ridge(X, y, 1.0), ridge(X, y, 100.0)
assert np.linalg.norm(t2) < np.linalg.norm(t1)
print("ridge shrinks coefficients:", round(np.linalg.norm(t1), 3), "->", round(np.linalg.norm(t2), 3))` },
  ],
  quiz: [
    { q: 'Adding λI to XᵀX changes its eigenvalues by…', options: ['×λ', '+λ', 'nothing', '÷λ'], answer: 1, why: '(XᵀX + λI)v = (μ + λ)v.' },
    { q: 'A degree-12 polynomial fit to 18 noisy points typically has…', options: ['high train error, low test error', 'low train error, high test error', 'zero test error', 'no solution'], answer: 1, why: 'Over-fitting.' },
  ],
},
{
  id: 'ml-nn', part: 'p6', title: 'Capstone: a neural-network layer', minutes: 25, prereqs: ['matmul', 'linear-maps', 'calculus'], ml: ['MLPs', 'Backpropagation', 'Representation learning'],
  summary: 'A layer is h = σ(Wx + b): a matrix (linear map), a shift, and a bend. Training adjusts W by gradients computed with transposes.',
  body: String.raw`
<p>Everything from the course meets here. A fully connected layer maps $x\in\mathbb{R}^n$ to $h\in\mathbb{R}^m$:
$$h=\sigma(Wx+b),\qquad W\in\mathbb{R}^{m\times n}.$$
For a batch $X$ (rows = examples) it is one matrix product $H=\sigma(XW^T+\mathbf{1}b^T)$ — why GPUs (matrix-multiply machines) dominate deep learning. Below, the two rings of points and the grid are pushed through one 2→2 layer. With “identity” the map is affine: straight lines stay straight. With ReLU/tanh the plane folds — and only folding can separate the inner ring from the outer one.</p>
<div data-widget="nnLayer"></div>
<h3>Backprop is linear algebra</h3>
<p>With $z=Wx+b$, $h=\sigma(z)$ and a loss $L$:
$$\frac{\partial L}{\partial z}=\frac{\partial L}{\partial h}\odot\sigma'(z),\qquad \frac{\partial L}{\partial W}=\frac{\partial L}{\partial z}\,x^T\ (\text{outer product}),\qquad \frac{\partial L}{\partial x}=W^T\frac{\partial L}{\partial z}.$$
The backward pass multiplies by <b>transposes</b> of the forward matrices — the Jacobian chain rule from the previous lesson.</p>`,
  cells: [
    { title: 'A 2-layer network trained with NumPy', code: String.raw`import numpy as np
r = np.random.default_rng(0)
n = 400; ang = r.uniform(0, 2 * np.pi, n); rad = np.where(np.arange(n) % 2, 0.8, 1.9) + r.normal(scale=0.15, size=n)
X = np.column_stack([rad * np.cos(ang), rad * np.sin(ang)]); y = (np.arange(n) % 2).astype(float)
W1 = r.normal(scale=1.0, size=(16, 2)); b1 = np.zeros(16); w2 = r.normal(scale=0.5, size=16); b2 = 0.0
sig = lambda z: 1 / (1 + np.exp(-z))
for step in range(2001):
    Z = X @ W1.T + b1; H = np.maximum(0, Z); p = sig(H @ w2 + b2)          # forward: matrix products
    loss = -np.mean(y * np.log(p + 1e-9) + (1 - y) * np.log(1 - p + 1e-9))
    g = (p - y) / n                                                          # dL/dlogit
    gw2 = H.T @ g; gb2 = g.sum(); gH = np.outer(g, w2); gZ = gH * (Z > 0)    # backward: transposes
    gW1 = gZ.T @ X; gb1 = gZ.sum(0)
    for P, G in [(W1, gW1), (b1, gb1), (w2, gw2)]: P -= 0.5 * G
    b2 -= 0.5 * gb2
    if step % 500 == 0: print(f"step {step:4d} loss {loss:.4f} accuracy {np.mean((p > 0.5) == y):.3f}")` },
    { id: 'nn-ex', title: 'Forward pass of a dense layer', prompt: String.raw`Write <code>dense(X, W, b)</code> returning $\operatorname{ReLU}(XW^T+b)$ for a batch $X$ (n×d_in), $W$ (d_out×d_in), $b$ (d_out). One matrix product, no loops.`, code: String.raw`import numpy as np
def dense(X, W, b):
    # your code here
    pass
`, solution: String.raw`import numpy as np
def dense(X, W, b):
    return np.maximum(0, X @ W.T + b)
`, check: String.raw`import numpy as np
r = np.random.default_rng(0); X = r.normal(size=(7, 3)); W = r.normal(size=(5, 3)); b = r.normal(size=5)
H = dense(X, W, b); assert H.shape == (7, 5)
assert np.allclose(H[2], np.maximum(0, W @ X[2] + b)) and (H >= 0).all()
print("output shape", H.shape)` },
  ],
  quiz: [
    { q: 'Without activation functions, a 10-layer network is equivalent to…', options: ['a 10× larger network', 'a single affine map', 'a decision tree', 'nothing'], answer: 1, why: 'Products of matrices are a matrix.' },
    { q: 'For z = Wx, ∂L/∂x = ?', options: ['W ∂L/∂z', 'Wᵀ ∂L/∂z', '∂L/∂z xᵀ', 'x'], answer: 1, why: 'Jacobian transpose.' },
  ],
},
{
  id: 'ml-attention', part: 'p6', title: 'Capstone: embeddings & attention', minutes: 25, prereqs: ['dot', 'matmul', 'ml-nn'], ml: ['Transformers / LLMs', 'Semantic search & RAG', 'Recommendation'],
  summary: 'Tokens become vectors; attention is three matrix products and a softmax: softmax(QKᵀ/√d)V.',
  body: String.raw`
<p>A transformer turns each token into an embedding vector (rows of $X\in\mathbb{R}^{T\times d}$). Self-attention lets every token gather information from the others:
$$Q=XW_Q,\quad K=XW_K,\quad V=XW_V,\qquad \text{Attention}=\operatorname{softmax}\!\Big(\frac{QK^T}{\sqrt{d}}\Big)V.$$
<ul><li>$QK^T$ is a $T\times T$ table of <b>dot products</b> — how much query $i$ matches key $j$.</li><li>Dividing by $\sqrt d$ keeps the dot products from growing with dimension (their variance is $\approx d$ for random vectors).</li><li>Softmax turns each row into weights that sum to 1; the output is a <b>weighted average</b> (a convex combination!) of the value vectors.</li></ul>
<p>Temperature $\tau$ is a knob on the scores: attention with temperature $\tau$ is $\operatorname{softmax}(QK^T/(\sqrt{d}\,\tau))V$ — $\tau$ divides the scores before the softmax, so $\tau&lt;1$ sharpens the weights (towards winner-takes-all), $\tau&gt;1$ flattens them (towards uniform), and $\tau=1$ reproduces the formula above.</p>
<p>Below: toy 4-d embeddings for “the cat sat on the mat”, their cosine similarities, and the attention weights. Lower the temperature and attention gets sharper; set $W_Q=W_K=I$ to see that attention then simply prefers similar tokens.</p>
<div data-widget="attentionPlay"></div>
<div class="callout"><b>You now have every piece:</b> vectors (embeddings), dot products (similarity), matrix products (projections $W_Q,W_K,W_V$), linear combinations (weighted sums of values), a non-linearity (softmax / MLP), and gradients (training). Transformers are linear algebra at scale.</div>`,
  cells: [
    { title: 'Self-attention from scratch', code: String.raw`import numpy as np
r = np.random.default_rng(0)
T, d = 6, 8
X = r.normal(size=(T, d))
Wq, Wk, Wv = (r.normal(size=(d, d)) / np.sqrt(d) for _ in range(3))
def softmax(Z):
    Z = Z - Z.max(axis=1, keepdims=True); E = np.exp(Z); return E / E.sum(axis=1, keepdims=True)
Q, K, V = X @ Wq, X @ Wk, X @ Wv
A = softmax(Q @ K.T / np.sqrt(d))
out = A @ V
print("attention weights (rows sum to 1):\n", np.round(A, 3)); print("row sums:", A.sum(1))
print("output shape:", out.shape)` },
    { id: 'att-ex', title: 'Scaled dot-product attention', prompt: String.raw`Implement <code>attention(Q, K, V)</code> = softmax$(QK^T/\sqrt{d})V$ with $d$ = number of columns of Q. Use a numerically stable softmax (subtract the row max).`, code: String.raw`import numpy as np
def attention(Q, K, V):
    # your code here
    pass
`, solution: String.raw`import numpy as np
def attention(Q, K, V):
    S = Q @ K.T / np.sqrt(Q.shape[1])
    S = S - S.max(axis=1, keepdims=True)
    W = np.exp(S); W = W / W.sum(axis=1, keepdims=True)
    return W @ V
`, check: String.raw`import numpy as np
r = np.random.default_rng(1); Q, K, V = r.normal(size=(5, 4)), r.normal(size=(7, 4)), r.normal(size=(7, 3))
O = attention(Q, K, V); assert O.shape == (5, 3)
S = Q @ K.T / 2; W = np.exp(S) / np.exp(S).sum(1, keepdims=True); assert np.allclose(O, W @ V)
assert np.allclose(attention(Q * 100, K, V), attention(Q * 100, K, V))  # stable, no NaN
assert np.isfinite(attention(Q * 1000, K, V)).all()
print("attention output row 0:", np.round(O[0], 3))` },
  ],
  quiz: [
    { q: 'Each row of softmax(QKᵀ/√d)…', options: ['sums to 1', 'is orthogonal to the others', 'equals a row of V', 'is all zeros'], answer: 0, why: 'Softmax produces a probability distribution.' },
    { q: 'For T tokens, QKᵀ has shape…', options: ['d×d', 'T×T', 'T×d', '1×T'], answer: 1, why: 'Every query against every key.' },
  ],
}
);
