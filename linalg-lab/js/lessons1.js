/* Lesson content, part 1: motivation, foundations, matrices. Bodies use KaTeX ($…$, $$…$$). Widgets are mounted at <div data-widget="…">. */
window.LA = window.LA || {};
LA.PARTS = [
  { id: 'p0', title: 'Why linear algebra?' },
  { id: 'p1', title: 'Vectors & vector spaces' },
  { id: 'p2', title: 'Linear maps & matrices' },
  { id: 'p3', title: 'Geometry: length, angle, projection' },
  { id: 'p4', title: 'Decompositions' },
  { id: 'p5', title: 'Calculus for optimisation' },
  { id: 'p6', title: 'Capstones: linear algebra inside ML' },
];
LA.LESSONS = [];
LA.LESSONS.push(
{
  id: 'why', part: 'p0', title: 'Why do we need linear algebra?', minutes: 20, prereqs: [], ml: ['Every ML input is a vector', 'Data augmentation & mixup', 'Audio processing', 'Embeddings'],
  summary: 'We want to do arithmetic — add, scale, blend, compare — on images, sounds and words the way we do on numbers. Linear algebra is the rulebook that makes that possible.',
  body: String.raw`
<p class="lead">With numbers you can add ($3+4$), scale ($2\times 3$), average ($\tfrac{3+5}{2}$) and measure distance ($|3-5|$). Humans want to do <b>exactly the same things</b> with photos, sound recordings, sentences, customers, molecules… Linear algebra is the subject that says <i>when</i> that works and <i>how</i> to do it efficiently.</p>
<p>The trick is one idea: <b>turn the object into a list of numbers — a vector</b>. A 160×160 colour photo is 160·160·3 = 76,800 numbers, i.e. a single point in $\mathbb{R}^{76800}$. One second of audio at 8 kHz is a vector in $\mathbb{R}^{8000}$. Once something is a vector, “add two of them” and “multiply by 0.5” have an obvious meaning: do it entry by entry.</p>
<h3>1 · Blend two images: $\;a\,\mathbf{x}_1 + b\,\mathbf{x}_2$</h3>
<p>Move the sliders. $a=b=\tfrac12$ is the average image; sweeping $a=1-t,\ b=t$ is a cross-fade (exactly what a video editor does); $a=1, b=-1$ is a difference image (used for change detection). Upload your own photos to try it.</p>
<div data-widget="imageBlend"></div>
<div class="callout">This is the same operation as <b>mixup</b>, a data-augmentation technique that trains on blended images $\lambda \mathbf{x}_i + (1-\lambda)\mathbf{x}_j$ with blended labels. Notice the “clipped” percentage: raw 8-bit pixels live in $[0,255]$, which is <i>not</i> closed under scaling — lesson 4 explains why ML code converts images to decimals first.</div>
<h3>2 · Mix sounds: $\;\text{mix}=a\,s_1 + b\,s_2$</h3>
<p>A mixing desk is a linear combination. Turning a fader is scaling; summing tracks is vector addition. Removing a known noise track is subtraction.</p>
<div data-widget="audioMix"></div>
<h3>3 · A picture is a vector</h3>
<p>Click cells to paint an 8×8 image. The strip underneath is the <i>same</i> object written as a vector in $\mathbb{R}^{64}$ (row by row — numpy’s <code>reshape(-1)</code>). Inverting the image is the vector operation $\mathbf{1}-\mathbf{x}$.</p>
<div data-widget="pixelVector"></div>
<h3>4 · Words as vectors</h3>
<p>Language software represents each word as a vector (an <b>embedding</b>). With well-trained embeddings, directions carry meaning, so arithmetic like $\text{king}-\text{man}+\text{woman}$ lands near $\text{queen}$, and a <b>similarity score</b> (made precise in lesson 3) measures how related two words are.</p>
<div data-widget="wordVectors"></div>
<div class="callout ahead"><b>Where this is going</b> (each item gets its own lesson later):
<ul>
<li><b>A common language</b>: images, audio, text, tables are all vectors; datasets are matrices (one row per example).</li>
<li><b>Transformations</b>: rotate/blur an image, filter a sound, or apply a neural-network layer — all are <i>matrices</i> acting on vectors.</li>
<li><b>Geometry in huge dimensions</b>: length, angle, distance, projection still make sense in $\mathbb{R}^{76800}$ — that is how “similar images” and “nearest neighbours” work.</li>
<li><b>Structure &amp; compression</b>: eigenvectors and the SVD find the few directions that matter (PCA, image compression, recommender systems).</li>
<li><b>Speed</b>: GPUs are machines for multiplying matrices. Writing ML as matrix algebra is what makes it fast.</li>
</ul></div>
<h3>What comes next</h3>
<p>The rest of this lab builds the tools from the ground up — one idea per lesson, each with a playground, a Python cell and questions — until you can read the linear algebra inside modern machine-learning models.</p>`,
  cells: [
    { title: 'Images are arrays — blend them with NumPy', code: String.raw`import numpy as np
rng = np.random.default_rng(0)
img1 = rng.integers(0, 256, size=(4, 4, 3)).astype(float)   # a tiny 4x4 RGB "photo"
img2 = rng.integers(0, 256, size=(4, 4, 3)).astype(float)
print("shape:", img1.shape, "-> as a vector it has", img1.size, "entries")
blend = 0.7 * img1 + 0.3 * img2          # a linear combination
print("first pixel  img1:", img1[0, 0], " img2:", img2[0, 0], " blend:", blend[0, 0])
x = img1.reshape(-1)                      # flatten to a vector in R^48
print("vector view:", x[:6], "...")` },
    { id: 'why-ex', title: 'Cross-fade', prompt: String.raw`Write a function <code>crossfade(a, b, t)</code> that returns $(1-t)\,a + t\,b$ for NumPy arrays. At $t=0$ it must return <code>a</code>, at $t=1$ it must return <code>b</code>.`, code: String.raw`import numpy as np
def crossfade(a, b, t):
    # your code here
    pass
`, solution: String.raw`import numpy as np
def crossfade(a, b, t):
    return (1 - t) * a + t * b
`, check: String.raw`import numpy as np
a = np.arange(6.).reshape(2, 3); b = -a + 10
assert np.allclose(crossfade(a, b, 0), a) and np.allclose(crossfade(a, b, 1), b)
assert np.allclose(crossfade(a, b, 0.25), 0.75 * a + 0.25 * b)
print("crossfade is a linear combination of a and b")` },
  ],
  quiz: [
    { q: 'A 28×28 grayscale image (like MNIST) is a vector in…', options: ['ℝ²⁸', 'ℝ⁵⁶', 'ℝ⁷⁸⁴', 'ℝ²³⁵²'], answer: 2, why: '28·28 = 784 pixels, one number each.' },
    { q: 'Cross-fading from image x₁ to x₂ at time t computes…', options: ['x₁·x₂', '(1−t)x₁ + t x₂', 'x₁ + x₂', 't·x₁·x₂'], answer: 1, why: 'A linear combination whose weights sum to 1 (a convex combination).' },
    { q: 'Why do ML pipelines convert uint8 images to floats?', options: ['Floats are smaller', 'So that scaling/adding behaves like a real vector space (no clipping/wrap-around)', 'GPUs cannot read integers', 'It is required by JPEG'], answer: 1, why: '8-bit values clip or wrap, breaking the vector-space rules.' },
  ],
},
{
  id: 'vectors', part: 'p1', title: 'Vectors: arrows and lists', minutes: 15, prereqs: ['why'], ml: ['Feature vectors', 'Parameter vectors'],
  summary: 'Three views of a vector — arrow, list of numbers, element of a space — and the two operations that matter: addition and scaling.',
  body: String.raw`
<p>Physicists see a vector as an <b>arrow</b> (length + direction); computer scientists see a <b>list of numbers</b>; mathematicians see <b>anything you can add and scale</b> (next lesson). Linear algebra is powerful because these views agree.</p>
$$\mathbf{u}=\begin{bmatrix}u_1\\u_2\end{bmatrix},\quad \mathbf{u}+\mathbf{v}=\begin{bmatrix}u_1+v_1\\u_2+v_2\end{bmatrix},\quad c\,\mathbf{u}=\begin{bmatrix}c\,u_1\\c\,u_2\end{bmatrix},\quad \|\mathbf{u}\|=\sqrt{u_1^2+u_2^2}.$$
<p>Geometrically, $\mathbf{u}+\mathbf{v}$ is “walk along $\mathbf{u}$, then along $\mathbf{v}$” (tip-to-tail, the parallelogram rule), and $c\mathbf{u}$ stretches by $|c|$ and flips direction if $c&lt;0$. Drag the tips:</p>
<div data-widget="vectorPlay"></div>
<p>In ML, a <b>feature vector</b> might be $[\text{sq. ft}, \text{bedrooms}, \text{age}]$ for a house, and a model’s <b>parameters</b> are also a vector (often with millions of entries). Improving a model means nudging its parameter vector: add a small, scaled correction vector, again and again — just addition and scaling.</p>
<div class="callout"><b>Conventions.</b> Vectors are columns by default; $\mathbf{u}^T$ (“u <b>transpose</b>”) is the same numbers written as a row. $\mathbb{R}^n$ is the set of all real $n$-vectors, and $n$ — the number of entries — is called the <b>dimension</b>. In NumPy a 1-D array <code>np.array([1,2])</code> plays both roles.</div>
<div class="callout ahead"><b>Training as vector arithmetic.</b> Gradient descent (lesson “Matrix calculus & gradient descent”) updates parameters by $\theta \leftarrow \theta - \eta\,\nabla L$: subtract a scaled gradient vector.</div>`,
  cells: [
    { title: 'Vector arithmetic in NumPy', code: String.raw`import numpy as np
u = np.array([2.0, 1.0]); v = np.array([-1.0, 2.0])
print("u + v  =", u + v)
print("1.5 u  =", 1.5 * u)
print("||u||  =", np.linalg.norm(u), "= sqrt(5) =", np.sqrt(5))
# vectors of any length work the same way
x = np.arange(1, 6); print("x * 2 =", x * 2, "  sum =", x.sum())` },
    { id: 'vec-ex', title: 'Unit vector', prompt: String.raw`Write <code>unit(v)</code> that returns $v/\|v\|$ (a vector of length 1 pointing the same way).`, code: String.raw`import numpy as np
def unit(v):
    # your code here
    pass
`, solution: String.raw`import numpy as np
def unit(v):
    return v / np.linalg.norm(v)
`, check: String.raw`import numpy as np
for v in [np.array([3., 4.]), np.array([1., -2., 2.])]:
    u = unit(v); assert abs(np.linalg.norm(u) - 1) < 1e-12 and np.allclose(u * np.linalg.norm(v), v)
print("unit([3,4]) =", unit(np.array([3., 4.])))` },
  ],
  quiz: [
    { q: 'If u = (2, 1) and v = (−1, 2), what is u + v?', options: ['(1, 3)', '(3, −1)', '(−2, 2)', '(1, 1)'], answer: 0, why: 'Add entry-wise: (2−1, 1+2).' },
    { q: 'Multiplying a vector by −2…', options: ['Rotates it 90°', 'Doubles its length and reverses its direction', 'Halves its length', 'Leaves direction unchanged'], answer: 1, why: '|c| scales length; negative c flips direction.' },
  ],
},
{
  id: 'axioms', part: 'p1', title: 'Fields, vector spaces and the axioms', minutes: 25, prereqs: ['vectors'], ml: ['Function spaces (kernels)', 'Why images become float tensors'],
  summary: 'The ten rules that define “things you can add and scale”. If they hold, every theorem in this course applies — to arrows, polynomials, images, or functions.',
  body: String.raw`
<p>Why axioms? Because we want results proved <i>once</i> to apply to <i>every</i> kind of data. Axler’s <i>Linear Algebra Done Right</i> starts here: define a vector space abstractly, then every result built in the coming lessons works for any example — arrows, polynomials, images or sounds.</p>
<h3>Scalars come from a field</h3>
<p>A <b>field</b> $\mathbb{F}$ is a number system where $+,-,\times,\div$ (by non-zero) behave as usual: $\mathbb{R}$, $\mathbb{C}$, $\mathbb{Q}$, or the integers mod a prime. The integers $\mathbb{Z}$ are <i>not</i> a field (no $1/2$). In ML the field is almost always $\mathbb{R}$ (computers approximate it with decimal “float” numbers); quantum computing and signal processing use $\mathbb{C}$.</p>
<h3>The vector space axioms</h3>
<p>A set $V$ with an addition $u+v$ and a scalar multiplication $c\,u$ ($c\in\mathbb{F}$) is a <b>vector space</b> if for all $u,v,w\in V$ and $a,b\in\mathbb{F}$:</p>
<ol class="axlist">
<li><b>Closure:</b> $u+v\in V$ and $a u\in V$.</li>
<li><b>Commutativity:</b> $u+v=v+u$.</li>
<li><b>Associativity:</b> $(u+v)+w=u+(v+w)$ and $(ab)u=a(bu)$.</li>
<li><b>Additive identity:</b> there is $0\in V$ with $u+0=u$.</li>
<li><b>Additive inverse:</b> every $u$ has $-u\in V$ with $u+(-u)=0$.</li>
<li><b>Multiplicative identity:</b> $1u=u$.</li>
<li><b>Distributivity:</b> $a(u+v)=au+av$ and $(a+b)u=au+bu$.</li>
</ol>
<p>Pick a candidate below. The checker draws hundreds of random vectors and scalars and tests each axiom, printing a concrete counterexample when one fails.</p>
<div data-widget="axiomChecker"></div>
<h3>Subspaces — the test you will use most</h3>
<p>A subset $U\subseteq V$ is a <b>subspace</b> iff it contains $0$ and is closed under addition and scaling. Lines and planes <i>through the origin</i> are subspaces; the line $y=x+1$ is not.</p>
<h3>Linearity: the axioms for functions</h3>
<p>A map $T:V\to W$ is <b>linear</b> if $T(u+v)=T(u)+T(v)$ and $T(cu)=cT(u)$ — it “respects” the vector-space operations. Such maps get their own lesson soon.</p>
<div class="callout ahead"><b>Surprising vector spaces used in ML:</b> polynomials (feature expansions), all functions $f:\mathbb{R}\to\mathbb{R}$ (kernel methods, Gaussian processes), $m\times n$ matrices (weights), and float tensors of images/audio.</div>`,
  cells: [
    { title: 'Spot-check axioms numerically', code: String.raw`import numpy as np
rng = np.random.default_rng(1)
u, v, w = rng.normal(size=(3, 5)); a, b = rng.normal(size=2)
checks = {
  "commutative":     np.allclose(u + v, v + u),
  "associative":     np.allclose((u + v) + w, u + (v + w)),
  "distributive 1":  np.allclose(a * (u + v), a * u + a * v),
  "distributive 2":  np.allclose((a + b) * u, a * u + b * u),
  "scalar assoc":    np.allclose((a * b) * u, a * (b * u)),
}
for k, ok in checks.items(): print(f"{k:16s} {ok}")
# uint8 images break closure: 200 + 100 wraps around!
p = np.array([200], dtype=np.uint8); q = np.array([100], dtype=np.uint8)
print("uint8 200+100 =", (p + q)[0], "  (not 300 -> not a vector space)")` },
    { id: 'ax-ex', title: 'Is it a subspace?', prompt: String.raw`Write <code>is_subspace_line(m, c)</code> that returns <code>True</code> exactly when the line $y = m x + c$ is a subspace of $\mathbb{R}^2$.`, code: String.raw`def is_subspace_line(m, c):
    # hint: which axiom fails if the line misses the origin?
    pass
`, solution: String.raw`def is_subspace_line(m, c):
    return c == 0
`, check: String.raw`assert is_subspace_line(2, 0) is True and is_subspace_line(0, 0) is True
assert is_subspace_line(1, 1) is False and is_subspace_line(-3, 0.5) is False
print("A line is a subspace iff it passes through 0")` },
  ],
  quiz: [
    { q: 'Which set is a subspace of ℝ²?', options: ['The line y = 2x + 1', 'The first quadrant', 'The line y = −3x', 'The unit circle'], answer: 2, why: 'Through the origin and closed under + and scaling.' },
    { q: 'Why are the integers ℤ not a field?', options: ['They are infinite', 'Most elements have no multiplicative inverse in ℤ', 'Addition is not commutative', 'There is no zero'], answer: 1, why: '2 has no inverse 1/2 inside ℤ.' },
    { q: 'f(x) = x + 1 on ℝ is…', options: ['Linear', 'Not linear: f(0) ≠ 0', 'Linear only for positive x', 'A vector space'], answer: 1, why: 'Linear maps send 0 to 0; this is affine.' },
  ],
},
{
  id: 'span', part: 'p1', title: 'Linear combinations and span', minutes: 20, prereqs: ['axioms'], ml: ['Model outputs as combinations of features', 'Column space of the data matrix'],
  summary: 'Everything reachable as a·v + b·w + … is the span. Two independent arrows span a plane; dependent ones only a line.',
  body: String.raw`
<p>A <b>linear combination</b> of $v_1,\dots,v_k$ is $c_1v_1+\dots+c_kv_k$. The <b>span</b> is the set of all of them:
$$\operatorname{span}(v_1,\dots,v_k)=\{c_1v_1+\dots+c_kv_k : c_i\in\mathbb{R}\}.$$
The span is always a subspace. Move the sliders (or press <i>Random walk</i>) to watch $av+bw$ trace out the span. Then click “Make dependent”.</p>
<div data-widget="spanPlay"></div>
<p>Every linear model is a linear combination: $\hat y = \theta_1x_1+\dots+\theta_nx_n$. And for a data matrix $X$, the set of all possible predictions $X\theta$ is the span of its columns. If the targets $y$ are not in that span, no choice of $\theta$ fits them exactly — a problem we return to later.</p>
<div class="callout"><b>Matrix–vector product = linear combination of columns.</b> $\begin{bmatrix}|&|\\a_1&a_2\\|&|\end{bmatrix}\begin{bmatrix}c_1\\c_2\end{bmatrix}=c_1a_1+c_2a_2.$ This one sentence (Strang’s “column picture”) unlocks most of the course.</div>`,
  cells: [
    { title: 'The column picture of A @ x', code: String.raw`import numpy as np
A = np.array([[1., 0.5], [0.5, 1.5]])     # columns v=(1,0.5), w=(0.5,1.5)
c = np.array([2., -1.])
print("A @ c                =", A @ c)
print("2*col0 + (-1)*col1   =", 2 * A[:, 0] - 1 * A[:, 1])
# Is b in the span of the columns? Solve and check.
b = np.array([3., 1.])
x = np.linalg.solve(A, b); print("coefficients:", x, " check:", A @ x)` },
    { id: 'span-ex', title: 'In the span? (2-D)', prompt: String.raw`Write <code>in_span2(v, w, b)</code> for vectors in $\mathbb{R}^2$: return <code>True</code> if some $a\,v+c\,w=b$. Think geometrically first: if $v$ and $w$ point in different directions they reach the whole plane; if they are parallel (dependent) they only reach one line through 0. Hint: $v$ and $w$ are parallel exactly when $v_1w_2-v_2w_1=0$.`, predict: 'Is (1, 1) in the span of v = (1, 2) and w = (2, 4)?', code: String.raw`import numpy as np
def in_span2(v, w, b, tol=1e-12):
    # your code here
    pass
`, solution: String.raw`import numpy as np
def in_span2(v, w, b, tol=1e-12):
    v, w, b = (np.asarray(t, float) for t in (v, w, b))
    if abs(v[0] * w[1] - v[1] * w[0]) > tol:      # independent: whole plane
        return True
    d = v if np.linalg.norm(v) > tol else w         # parallel: one line (or just 0)
    if np.linalg.norm(d) <= tol:
        return bool(np.linalg.norm(b) <= tol)
    return bool(abs(d[0] * b[1] - d[1] * b[0]) <= tol)   # is b on the line through d?
`, check: String.raw`import numpy as np
assert in_span2([1, 0], [1, 2], [5, -3]), "independent vectors reach every b"
assert not in_span2([1, 2], [2, 4], [1, 1]), "parallel vectors only reach their line: (1,1) is not on it"
assert in_span2([1, 2], [2, 4], [-3, -6]), "(-3,-6) lies on the line through (1,2)"
assert not in_span2([0, 0], [0, 0], [1, 0]) and in_span2([0, 0], [0, 0], [0, 0]), "the zero vectors only reach 0"
print("span test works")` },
  ],
  quiz: [
    { q: 'The span of (1, 2) and (2, 4) in ℝ² is…', options: ['All of ℝ²', 'A line through the origin', 'A single point', 'Empty'], answer: 1, why: '(2,4) = 2·(1,2), so they are dependent.' },
    { q: 'A·x (A is m×n) is…', options: ['A combination of the rows of x', 'A combination of the columns of A with weights x', 'Always the zero vector', 'Only defined if m = n'], answer: 1, why: 'The column picture.' },
  ],
},
{
  id: 'basis', part: 'p1', title: 'Independence, basis and dimension', minutes: 20, prereqs: ['span'], ml: ['Feature redundancy / multicollinearity', 'Latent dimension', 'Change of basis (PCA, Fourier)'],
  summary: 'A basis is a minimal spanning set; every vector gets unique coordinates. The number of basis vectors is the dimension.',
  body: String.raw`
<p>Vectors are <b>linearly independent</b> if the only way to make zero is the trivial way:
$$c_1v_1+\dots+c_kv_k=0 \implies c_1=\dots=c_k=0.$$
Otherwise one of them is a combination of the others — it is redundant. A <b>basis</b> of $V$ is an independent set that spans $V$. Every basis of $V$ has the same size, the <b>dimension</b> $\dim V$.</p>
<p>A basis is a coordinate system. Drag $b_1, b_2$ (and $x$): the skewed grid is the new coordinate system, and $[x]_B=(c_1,c_2)$, the weights with $x=c_1b_1+c_2b_2$, are the coordinates of the same arrow in that basis.</p>
<div data-widget="basisPlay"></div>
<h3>Why ML cares</h3>
<ul><li><b>Redundant features</b> (e.g. price in dollars and in euros) are linearly dependent columns; the model cannot tell their effects apart, so its fitted coefficients are not unique (“multicollinearity”).</li>
<li><b>Choosing a basis</b> is choosing a description: JPEG describes an image block in a basis of cosine patterns; the Fourier transform uses sinusoids.</li>
<li><b>Dimension</b> counts degrees of freedom: a 768-dimensional embedding space, the “intrinsic dimension” of data.</li></ul>
<div class="callout ahead"><b>Looking ahead.</b> Change of basis gets its own lesson; PCA re-expresses data in the eigenvector basis of its covariance.</div>`,
  cells: [
    { title: 'Testing independence with rank', code: String.raw`import numpy as np
V = np.array([[1., 0., 1.], [2., 1., 3.], [0., 1., 1.]]).T   # columns v1, v2, v3
print("rank =", np.linalg.matrix_rank(V), "-> independent?", np.linalg.matrix_rank(V) == 3)
print("v2 == 2*v1 + v3 ?", np.allclose(V[:, 1], 2 * V[:, 0] + V[:, 2]))
# coordinates in a basis B: solve B c = x
B = np.array([[1., -0.5], [0.5, 1.]]); x = np.array([2., 2.])
c = np.linalg.solve(B, x); print("[x]_B =", c, " reconstruct:", B @ c)` },
    { id: 'basis-ex', title: 'Coordinates in a basis', prompt: String.raw`Return the coordinates of <code>x</code> in the basis given by the columns of <code>B</code> (assume the columns of B form a basis of $\mathbb{R}^n$).`, code: String.raw`import numpy as np
def coords(B, x):
    # your code here
    pass
`, solution: String.raw`import numpy as np
def coords(B, x):
    return np.linalg.solve(B, x)
`, check: String.raw`import numpy as np
B = np.array([[1., 1.], [0., 2.]]); x = np.array([3., 4.])
c = coords(B, x); assert np.allclose(B @ c, x) and np.allclose(c, [1., 2.])
print("[x]_B =", c)` },
  ],
  quiz: [
    { q: 'What is the dimension of the space of polynomials of degree ≤ 3?', options: ['3', '4', '∞', '1'], answer: 1, why: 'Basis {1, t, t², t³}.' },
    { q: 'Four vectors in ℝ³ are…', options: ['Always independent', 'Always dependent', 'Always a basis', 'Never spanning'], answer: 1, why: 'At most 3 independent vectors fit in ℝ³.' },
  ],
},
{
  id: 'linear-maps', part: 'p2', title: 'Matrices as linear transformations', minutes: 25, prereqs: ['basis'], ml: ['Every dense / fully-connected layer', 'Image warps & augmentations', 'Rotations in 3D graphics & robotics'],
  summary: 'A linear map is completely determined by where it sends the basis vectors; those images are the columns of its matrix.',
  body: String.raw`
<p>3Blue1Brown’s key picture: a $2\times2$ matrix <b>moves the whole plane</b>, keeping grid lines straight, parallel and evenly spaced, and the origin fixed. Because $x = x_1\hat\imath + x_2\hat\jmath$, linearity gives
$$A x = x_1\,(A\hat\imath) + x_2\,(A\hat\jmath),$$
so the columns of $A$ are just where $\hat\imath$ and $\hat\jmath$ land. Drag the two coloured column tips, type entries, or press a preset and <b>Animate</b>.</p>
<div data-widget="transformPlay"></div>
<h3>Is it linear? Test it.</h3>
<p>Only linear maps have matrices. Pick a function: the tester checks $f(u+v)=f(u)+f(v)$ and $f(cu)=cf(u)$ on random inputs.</p>
<div data-widget="linearityTest"></div>
<div class="callout ahead"><b>Neural nets in one line:</b> a layer computes $\sigma(Wx+b)$. $Wx$ is linear (a matrix), $+b$ is a shift, and the non-linearity $\sigma$ (ReLU) is what the tester above shows is <i>not</i> linear. Without $\sigma$, stacking layers would collapse into a single matrix.</div>`,
  cells: [
    { title: 'Columns are images of the basis vectors', code: String.raw`import numpy as np
theta = np.pi / 6
R = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
e1, e2 = np.array([1., 0.]), np.array([0., 1.])
print("R @ e1 =", R @ e1, "= first column", R[:, 0])
x = np.array([1., 2.])
print("R @ x  =", R @ x, " = 1*(R e1) + 2*(R e2) =", 1 * (R @ e1) + 2 * (R @ e2))
print("rotation keeps length:", np.linalg.norm(x), np.linalg.norm(R @ x))` },
    { id: 'lm-ex', title: 'Build the matrix of a map', prompt: String.raw`The map $T(x,y) = (2x - y,\; x + 3y)$ is linear. Build its matrix <code>T</code> (2×2) by asking where the basis vectors go.`, code: String.raw`import numpy as np
def f(v):
    x, y = v
    return np.array([2 * x - y, x + 3 * y])
T = None   # your code: columns are f(e1), f(e2)
`, solution: String.raw`import numpy as np
def f(v):
    x, y = v
    return np.array([2 * x - y, x + 3 * y])
T = np.column_stack([f(np.array([1., 0.])), f(np.array([0., 1.]))])
`, check: String.raw`import numpy as np
assert T.shape == (2, 2)
for v in np.random.default_rng(0).normal(size=(5, 2)): assert np.allclose(T @ v, f(v))
print("T =", T.tolist())` },
  ],
  quiz: [
    { q: 'A sends î to (1, 2) and ĵ to (3, 4). What is A?', options: ['[[1,2],[3,4]]', '[[1,3],[2,4]]', '[[4,3],[2,1]]', '[[1,0],[0,1]]'], answer: 1, why: 'Images of basis vectors are the columns.' },
    { q: 'Translation x ↦ x + (1, 0) is…', options: ['Linear', 'Not linear (it moves the origin)', 'A rotation', 'Its own inverse'], answer: 1, why: 'Linear maps fix 0; translations need homogeneous coordinates.' },
  ],
},
{
  id: 'matmul', part: 'p2', title: 'Matrix multiplication = composition', minutes: 20, prereqs: ['linear-maps'], ml: ['Deep nets as chains of matrices', 'Batched computation on GPUs', 'Backprop as chained Jacobians'],
  summary: 'AB means “do B, then A”. Order matters. Four equivalent views: entries, columns, rows, sum of outer products.',
  body: String.raw`
<p>Applying $B$ then $A$ to $x$ gives $A(Bx)$. The single matrix that does both is the product $AB$ — that is <i>why</i> matrix multiplication is defined the way it is.</p>
$$(AB)_{ij}=\sum_k A_{ik}B_{kj},\qquad AB=\begin{bmatrix}A b_1 & A b_2 & \cdots\end{bmatrix}=\sum_k a_k\,r_k^T$$
<p>(columns of $AB$ are $A$ times columns of $B$; or a sum of outer products of columns $a_k$ of $A$ and rows $r_k^T$ of $B$). Try a rotation and a shear in both orders:</p>
<div data-widget="composePlay"></div>
<ul><li>Not commutative: generally $AB\neq BA$. Associative: $(AB)C=A(BC)$.</li>
<li>Shapes: $(m\times n)(n\times p)=(m\times p)$ — inner dimensions must match.</li>
<li>$(AB)^T=B^TA^T$ (reverse order — like taking off socks and shoes).</li></ul>
<div class="callout ahead"><b>ML view.</b> A batch of 64 inputs stacked as rows of $X\in\mathbb{R}^{64\times 784}$ goes through a layer with $W\in\mathbb{R}^{784\times 128}$ as <i>one</i> product $XW\in\mathbb{R}^{64\times128}$. A deep linear network $W_3W_2W_1$ is still a single matrix — which is why non-linearities matter.</div>`,
  cells: [
    { title: 'Order matters; shapes must match', code: String.raw`import numpy as np
A = np.array([[0., -1.], [1., 0.]])   # rotate 90 degrees
B = np.array([[1., 1.], [0., 1.]])    # shear
print("AB =\n", A @ B); print("BA =\n", B @ A)
x = np.array([1., 2.]); print("A(Bx) =", A @ (B @ x), " (AB)x =", (A @ B) @ x)
X = np.random.default_rng(0).normal(size=(64, 784)); W = np.random.default_rng(1).normal(size=(784, 128))
print("batch through a layer:", X.shape, "@", W.shape, "->", (X @ W).shape)` },
    { id: 'mm-ex', title: 'Matrix multiply from scratch', prompt: String.raw`Implement <code>matmul(A, B)</code> with plain Python loops using $(AB)_{ij}=\sum_k A_{ik}B_{kj}$. It must agree with <code>A @ B</code>.`, code: String.raw`import numpy as np
def matmul(A, B):
    m, n = A.shape; n2, p = B.shape
    assert n == n2
    C = np.zeros((m, p))
    # your loops here
    return C
`, solution: String.raw`import numpy as np
def matmul(A, B):
    m, n = A.shape; n2, p = B.shape
    assert n == n2
    C = np.zeros((m, p))
    for i in range(m):
        for j in range(p):
            for k in range(n):
                C[i, j] += A[i, k] * B[k, j]
    return C
`, check: String.raw`import numpy as np
r = np.random.default_rng(3); A = r.normal(size=(3, 4)); B = r.normal(size=(4, 2))
assert np.allclose(matmul(A, B), A @ B)
print("matches A @ B; max error", np.abs(matmul(A, B) - A @ B).max())` },
  ],
  quiz: [
    { q: 'A is 3×4 and B is 4×2. AB is…', options: ['4×4', '3×2', '2×3', 'undefined'], answer: 1, why: '(m×n)(n×p) = m×p.' },
    { q: 'The matrix for “first B, then A” is…', options: ['BA', 'AB', 'A + B', 'AᵀBᵀ'], answer: 1, why: 'A(Bx) = (AB)x.' },
  ],
},
{
  id: 'systems', part: 'p2', title: 'Systems of equations & Gaussian elimination', minutes: 25, prereqs: ['matmul'], ml: ['Solving normal equations', 'LU factorisation in solvers'],
  summary: 'Ax = b asks: which combination of the columns of A makes b? Elimination answers it by reducing to triangular form (A = LU).',
  body: String.raw`
<p>The CS229 review opens with the system $4x_1-5x_2=-13,\ -2x_1+3x_2=9$, i.e. $Ax=b$ with $A=\begin{bmatrix}4&-5\\-2&3\end{bmatrix}$, $b=\begin{bmatrix}-13\\9\end{bmatrix}$. Its solution is $x=(3,5)$. Two pictures (Strang):</p>
<ul><li><b>Row picture:</b> each equation is a line (plane, hyperplane); the solution is where they meet.</li>
<li><b>Column picture:</b> find weights so that $x_1 a_1 + x_2 a_2 = b$.</li></ul>
<h3>Elimination, step by step</h3>
<p>Subtract multiples of rows to create zeros below each pivot, giving an upper-triangular $U$; then back-substitute. The multipliers form $L$, so $A=LU$ (with row swaps, $PA=LU$). Step through a 3×3 system (edit entries to try your own):</p>
<div data-widget="elimination"></div>
<h3>Three possible outcomes</h3>
<ul><li><b>Unique solution</b> — every column has a pivot ($A$ is non-singular).</li>
<li><b>No solution</b> — $b$ is not a combination of the columns (inconsistent: a row reads $0=c\ne0$).</li>
<li><b>Infinitely many</b> — free variables; solutions are $x_p$ plus any solution of $Ax=0$.</li></ul>
<div class="callout"><b>In code.</b> Call <code>np.linalg.solve</code>, which runs exactly this elimination (LU with partial pivoting). It is faster and more stable than any approach that first “undoes” $A$ as a separate step — a later lesson on numerical reality shows why.</div>`,
  cells: [
    { title: 'Solve and factor', code: String.raw`import numpy as np
A = np.array([[4., -5.], [-2., 3.]]); b = np.array([-13., 9.])
print("solve:", np.linalg.solve(A, b))
A3 = np.array([[2., 1., -1.], [-3., -1., 2.], [-2., 1., 2.]]); b3 = np.array([8., -11., -3.])
x = np.linalg.solve(A3, b3); print("3x3 solution:", x, " residual:", A3 @ x - b3)` },
    { id: 'sys-ex', title: 'Back substitution', prompt: String.raw`Implement <code>back_sub(U, c)</code> solving $Ux=c$ for an upper-triangular $U$ with non-zero diagonal (work from the last row up).`, code: String.raw`import numpy as np
def back_sub(U, c):
    n = len(c); x = np.zeros(n)
    # your code here
    return x
`, solution: String.raw`import numpy as np
def back_sub(U, c):
    n = len(c); x = np.zeros(n)
    for i in range(n - 1, -1, -1):
        x[i] = (c[i] - U[i, i + 1:] @ x[i + 1:]) / U[i, i]
    return x
`, check: String.raw`import numpy as np
U = np.array([[2., 1., -1.], [0., 0.5, 0.5], [0., 0., -1.]]); c = np.array([8., 1., 1.])
x = back_sub(U, c); assert np.allclose(U @ x, c)
print("x =", x)` },
  ],
  quiz: [
    { q: 'Solution of 4x₁ − 5x₂ = −13, −2x₁ + 3x₂ = 9?', options: ['(3, 5)', '(5, 3)', '(−3, 1)', '(1, 1)'], answer: 0, why: '4·3 − 5·5 = −13 and −2·3 + 3·5 = 9.' },
    { q: 'Ax = b has no solution exactly when…', options: ['A is square', 'b is not in the column space of A', 'A has a zero entry', 'b = 0'], answer: 1, why: 'Ax is always a combination of A’s columns.' },
  ],
},
{
  id: 'determinant', part: 'p2', title: 'Determinants: volume scaling', minutes: 15, prereqs: ['linear-maps'], ml: ['Change of variables / normalising flows', 'Gaussian density normaliser', 'Invertibility test'],
  summary: 'det A is the factor by which A scales area (volume), with a sign for orientation. det A = 0 ⇔ A squashes space, so it cannot be undone.',
  body: String.raw`
<p>Drag the column vectors. The unit square (area 1) becomes a parallelogram whose signed area is $\det A$. Negative means the plane was flipped.</p>
<div data-widget="determinantPlay"></div>
$$\det\begin{bmatrix}a&b\\c&d\end{bmatrix}=ad-bc,\qquad \det(AB)=\det A\,\det B,\qquad \det A^T=\det A.$$
<p>For triangular matrices, $\det$ is the product of the diagonal — so elimination computes determinants: $\det A=\pm\prod(\text{pivots})$.</p>
<div class="callout ahead"><b>Where it shows up in ML:</b> the multivariate Gaussian density has $\det(\Sigma)^{-1/2}$; normalising flows track $\log|\det J|$ of each layer’s Jacobian. Axler deliberately postpones determinants — you can do most of linear algebra without them — but they are the right tool for volume.</div>`,
  cells: [
    { title: 'Determinant facts, checked', code: String.raw`import numpy as np
r = np.random.default_rng(0); A, B = r.normal(size=(2, 3, 3))
print("det(AB) =", np.linalg.det(A @ B), " det(A)det(B) =", np.linalg.det(A) * np.linalg.det(B))
print("det(A^T) =", np.linalg.det(A.T), " det(A) =", np.linalg.det(A))
S = np.array([[1., 2.], [2., 4.]]); print("singular matrix det =", np.linalg.det(S))` },
    { id: 'det-ex', title: 'Area of a triangle', prompt: String.raw`Using a determinant, write <code>tri_area(p, q, r)</code> returning the area of the triangle with corners p, q, r in $\mathbb{R}^2$.`, code: String.raw`import numpy as np
def tri_area(p, q, r):
    # hint: half the |det| of the matrix with columns q-p and r-p
    pass
`, solution: String.raw`import numpy as np
def tri_area(p, q, r):
    M = np.column_stack([np.subtract(q, p), np.subtract(r, p)])
    return abs(np.linalg.det(M)) / 2
`, check: String.raw`assert abs(tri_area((0, 0), (4, 0), (0, 3)) - 6) < 1e-9
assert abs(tri_area((1, 1), (3, 1), (1, 5)) - 4) < 1e-9
print("areas correct")` },
  ],
  quiz: [
    { q: 'det [[2, 1], [1, 3]] = ?', options: ['5', '7', '6', '1'], answer: 0, why: '2·3 − 1·1 = 5.' },
    { q: 'If det A = 3 and det B = −2, then det(AB) = ?', options: ['1', '−6', '6', '−1'], answer: 1, why: 'Determinants multiply.' },
  ],
},
{
  id: 'inverse', part: 'p2', title: 'Inverse matrices', minutes: 15, prereqs: ['determinant', 'systems'], ml: ['Closed-form regression', 'Whitening', 'Kalman filters'],
  summary: 'A⁻¹ undoes A. It exists iff det A ≠ 0 ⇔ columns independent ⇔ Ax = 0 only for x = 0.',
  body: String.raw`
<p>Play the animation: $A$ transforms the plane, then $A^{-1}$ brings every point back. Make $A$ singular and the second half fails — once the plane is squashed onto a line, you cannot recover where points came from.</p>
<div data-widget="inversePlay"></div>
<h3>The invertible matrix theorem (square $A$, $n\times n$)</h3>
<p>These are all equivalent: $A$ invertible $\iff \det A\ne0 \iff$ columns independent $\iff \operatorname{rank}A=n \iff$ $Ax=0$ only for $x=0$ $\iff Ax=b$ has a unique solution for every $b$ $\iff$ elimination finds $n$ pivots.</p>
$$A^{-1}A=AA^{-1}=I,\qquad \begin{bmatrix}a&b\\c&d\end{bmatrix}^{-1}=\frac{1}{ad-bc}\begin{bmatrix}d&-b\\-c&a\end{bmatrix}.$$
<div class="callout"><b>In practice:</b> you rarely need $A^{-1}$ itself; solve systems instead. Nearly-singular matrices amplify tiny errors in $b$ into large errors in $x$ — the next lesson measures exactly how much.</div>`,
  cells: [
    { title: 'Inverse, and why we prefer solve()', code: String.raw`import numpy as np
A = np.array([[1., 1.], [-0.5, 1.]])
Ai = np.linalg.inv(A); print("A^-1 =\n", Ai); print("A^-1 A =\n", Ai @ A)
H = np.array([[1 / (i + j + 1) for j in range(8)] for i in range(8)])  # Hilbert matrix
print("8x8 Hilbert matrix: nearly singular (next lesson measures this)")
x_true = np.ones(8); b = H @ x_true
print("error via solve:", np.abs(np.linalg.solve(H, b) - x_true).max())
print("error via inv  :", np.abs(np.linalg.inv(H) @ b - x_true).max())` },
    { id: 'inv-ex', title: '2×2 inverse formula', prompt: String.raw`Implement <code>inv2(A)</code> with the formula $\frac{1}{ad-bc}\begin{bmatrix}d&-b\\-c&a\end{bmatrix}$. Raise <code>ValueError</code> if the determinant is 0.`, code: String.raw`import numpy as np
def inv2(A):
    (a, b), (c, d) = A
    # your code here
    pass
`, solution: String.raw`import numpy as np
def inv2(A):
    (a, b), (c, d) = A
    det = a * d - b * c
    if det == 0:
        raise ValueError("singular")
    return np.array([[d, -b], [-c, a]]) / det
`, check: String.raw`import numpy as np
A = np.array([[3., 1.], [2., 4.]]); assert np.allclose(inv2(A) @ A, np.eye(2))
try:
    inv2(np.array([[1., 2.], [2., 4.]])); raise AssertionError("should raise for singular")
except ValueError:
    pass
print("inv2 works")` },
  ],
  quiz: [
    { q: '(AB)⁻¹ equals…', options: ['A⁻¹B⁻¹', 'B⁻¹A⁻¹', 'AB', '(BA)ᵀ'], answer: 1, why: 'Undo the last step first.' },
    { q: 'Which guarantees A (n×n) is NOT invertible?', options: ['A has a negative entry', 'A has two equal columns', 'A is symmetric', 'trace A = 0'], answer: 1, why: 'Dependent columns ⇒ det = 0.' },
  ],
},
{
  id: 'subspaces', part: 'p2', title: 'Rank and the four fundamental subspaces', minutes: 25, prereqs: ['inverse', 'basis'], ml: ['Low-rank models (LoRA, matrix factorisation)', 'Identifiability', 'Null-space directions that do not change outputs'],
  summary: 'Every m×n matrix has a column space, null space, row space and left null space. Rank r ties them together: r + (n − r) = n.',
  body: String.raw`
<p>Strang’s “big picture” of $A\in\mathbb{R}^{m\times n}$ with rank $r$:</p>
<table class="tbl"><tr><th>Subspace</th><th>Lives in</th><th>Dimension</th><th>Meaning</th></tr>
<tr><td>Column space $C(A)$</td><td>$\mathbb{R}^m$</td><td>$r$</td><td>all outputs $Ax$</td></tr>
<tr><td>Null space $N(A)$</td><td>$\mathbb{R}^n$</td><td>$n-r$</td><td>inputs sent to 0</td></tr>
<tr><td>Row space $C(A^T)$</td><td>$\mathbb{R}^n$</td><td>$r$</td><td>$\perp N(A)$</td></tr>
<tr><td>Left null space $N(A^T)$</td><td>$\mathbb{R}^m$</td><td>$m-r$</td><td>$\perp C(A)$</td></tr></table>
<p><b>Rank–nullity:</b> $\dim C(A^T)+\dim N(A)=n$. The rank is the number of pivots = number of independent columns = number of independent rows.</p>
<p>Below, 120 random points are pushed through $A$. With rank 2 they fill the plane; with rank 1 they collapse onto the column space (solid line), and every input on the dashed null-space line lands on 0.</p>
<div data-widget="subspacePlay"></div>
<div class="callout ahead"><b>Low rank is a superpower.</b> A rank-$r$ matrix $m\times n$ factors as $UV^T$ with only $r(m+n)$ numbers. Recommender systems (user × item ratings) and LoRA fine-tuning of large language models ($W + BA$ with small inner dimension) exploit exactly this.</div>`,
  cells: [
    { title: 'Rank, null space and orthogonality', code: String.raw`import numpy as np
A = np.array([[1., 2., 3.], [2., 4., 6.], [1., 0., 1.]])
r = np.linalg.matrix_rank(A); print("rank =", r, " nullity =", A.shape[1] - r)
from scipy.linalg import null_space as scipy_null_space   # SciPy's ready-made routine
null = scipy_null_space(A); print("null space basis:", np.round(null.ravel(), 4))
print("A @ null ~ 0:", np.round(A @ null, 10).ravel())
print("row 3 · null vector =", round(float(A[2] @ null[:, 0]), 12), "(row space ⟂ null space)")` },
    { id: 'sub-ex', title: 'A basis for the null space', prompt: String.raw`Write <code>null_space(A, tol=1e-10)</code> returning a matrix whose columns form a basis of $N(A)$. Any valid basis is accepted — the columns need not be orthonormal. Hint: reduce $A$ to reduced row-echelon form, then build one basis vector per free variable (set that free variable to 1 and the others to 0, and solve for the pivot variables).`, code: String.raw`import numpy as np
def null_space(A, tol=1e-10):
    # your code here
    pass
`, solution: String.raw`import numpy as np
def null_space(A, tol=1e-10):
    # reduced row-echelon form by elimination, then one basis vector per free variable
    # Note: this RREF basis is valid but NOT orthonormal (its columns are not unit-length
    # or mutually orthogonal). For an orthonormal basis, take the rows of V^T from the SVD
    # whose singular values are (numerically) zero — see L21.
    R = np.array(A, dtype=float); m, n = R.shape; piv = []; row = 0
    for c in range(n):
        if row == m: break
        p = row + int(np.argmax(np.abs(R[row:, c])))
        if abs(R[p, c]) < tol: continue
        R[[row, p]] = R[[p, row]]; R[row] /= R[row, c]
        for i in range(m):
            if i != row: R[i] -= R[i, c] * R[row]
        piv.append(c); row += 1
    free = [c for c in range(n) if c not in piv]
    N = np.zeros((n, len(free)))
    for k, f in enumerate(free):
        N[f, k] = 1.0
        for i, pc in enumerate(piv): N[pc, k] = -R[i, f]
    return N
`, check: String.raw`import numpy as np
A = np.array([[1., 2., 3.], [2., 4., 6.]])
N = null_space(A); assert N.shape == (3, 2), N.shape
assert np.allclose(A @ N, 0), "columns must lie in N(A)"
assert np.linalg.matrix_rank(N) == N.shape[1], "columns must be independent"
print("dim N(A) =", N.shape[1], "= n - rank =", 3 - np.linalg.matrix_rank(A))` },
  ],
  quiz: [
    { q: 'A is 5×7 with rank 3. dim N(A) = ?', options: ['2', '3', '4', '7'], answer: 2, why: 'n − r = 7 − 3.' },
    { q: 'The row space is orthogonal to…', options: ['the column space', 'the null space', 'the left null space', 'nothing'], answer: 1, why: 'Ax = 0 means every row is ⟂ x.' },
  ],
}
);
