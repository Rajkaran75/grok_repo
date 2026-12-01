# ---------------- eigen ----------------
mc('eigen', 'q1', 'computational', 'What are the eigenvalues of [[2, 1], [1, 2]]?', [
  ok('3 and 1', 'det(A − λI) = (2 − λ)² − 1 = (λ − 3)(λ − 1). Check: trace 4 = 3 + 1, det 3 = 3·1.'),
  no('2 and 2', 'The diagonal entries are the eigenvalues only for triangular matrices; the off-diagonal 1s matter here.', 'Reading eigenvalues off the diagonal. If true, A(1, 1) would equal 2·(1, 1), but it is (3, 3).', R('eigen', 'example', 'Study this in more detail: the characteristic polynomial in the worked example.')),
  no('1 and −1', 'Those are the eigenvalues of the off-diagonal part [[0,1],[1,0]]; adding 2I shifts each by 2.', 'Ignoring the diagonal. If true, the trace would be 0, but trace A = 4.', R('eigen', 'formal', 'Study this in more detail: Σλᵢ = tr A.')),
  no('4 and 3', 'These are the trace and determinant, not the eigenvalues.', 'Confusing summary numbers with eigenvalues. If true, the eigenvalues would sum to 7, contradicting Σλ = tr A = 4.', R('eigen', 'formal', 'Study this in more detail: trace = sum, det = product of eigenvalues.')),
], verify="assert np.allclose(sorted(np.linalg.eigvalsh([[2,1],[1,2]])),[1,3])")
mc('eigen', 'q2', 'conceptual', 'A real 2×2 matrix has eigenvalues 0.8 ± 0.6i. What does repeated multiplication by it do?', [
  ok('Rotates vectors (|λ| = 1, so lengths neither grow nor shrink overall)', 'Complex eigenvalues mean no real stretch-only direction: the map turns vectors; |0.8 ± 0.6i| = 1 sets the scaling.'),
  no('Stretches along two real lines', 'Real eigen-lines require real eigenvalues.', 'Assuming every matrix has real eigenvectors. If true, a 90° rotation would leave some line in place, but it moves every line.', R('eigen', 'intuition', 'Study this in more detail: choose the Rotation preset in the playground.')),
  no('Shrinks every vector to 0', 'Shrinking needs |λ| < 1; here |λ| = √(0.64 + 0.36) = 1.', 'Looking only at the real part 0.8. If true, a pure rotation by angle θ (eigenvalues cos θ ± i sin θ) would shrink vectors.', R('eigen', 'formal', 'Study this in more detail: complex eigenvalues a ± bi act as rotation-and-scaling.')),
  no('Nothing — complex eigenvalues are meaningless for real data', 'They describe rotation, which is very real (e.g. oscillating systems).', 'Dismissing complex numbers. If true, rotation matrices would have no eigen-description at all.', R('eigen', 'formal', 'Study this in more detail: the complex-eigenvalue note.')),
])
num('eigen', 'n1', 'A = [[4, 1], [2, 3]]. Enter its two eigenvalues, larger first.', [5, 2], 'Trace 7 and det 10: λ² − 7λ + 10 = (λ − 5)(λ − 2).', "ans=np.sort(np.linalg.eigvals(np.array([[4,1],[2,3.]])).real)[::-1]",
  [wr([4, 3], 'read the diagonal', 'The diagonal gives eigenvalues only for triangular matrices.', R('eigen', 'example', 'Study this in more detail: solve det(A − λI) = 0.')),
   wr([7, 10], 'gave trace and determinant', 'These are the sum (7) and product (10) of the eigenvalues; find two numbers with that sum and product.', R('eigen', 'formal', 'Study this in more detail: Σλ = tr A, Πλ = det A.')),
   wr([2, 5], 'wrong order', 'Right values; list the larger one first.', R('eigen', 'example', 'Study this in more detail: ordering eigenvalues.'))],
  {'feedback': 'Solve λ² − (trace)λ + det = 0 with trace 7 and det 10.', 'review': R('eigen', 'example', 'Study this in more detail: the worked example.')}, tol=1e-6)

# ---------------- diagonalization ----------------
mc('diagonalization', 'q1', 'conceptual', 'If A = SΛS⁻¹, why is A¹⁰⁰ easy to compute?', [
  ok('A¹⁰⁰ = SΛ¹⁰⁰S⁻¹, and Λ¹⁰⁰ just raises each diagonal entry to the 100th power', 'The inner S⁻¹S pairs cancel, leaving one diagonal matrix to power up.'),
  no('Because A¹⁰⁰ = S¹⁰⁰Λ¹⁰⁰S⁻¹⁰⁰', 'The S factors cancel in pairs; they are not powered.', 'Powering every factor. If true, matrix powers would distribute over products like numbers, which needs commuting factors.', R('diagonalization', 'formal', 'Study this in more detail: Aᵏ = SΛᵏS⁻¹.')),
  no('Because A¹⁰⁰ = 100·A', 'Powers multiply A by itself; 100·A scales it.', 'Confusing powers with multiples. If true, a Markov chain after 100 steps would have entries 100 times larger instead of staying probabilities.', R('diagonalization', 'intuition', 'Study this in more detail: watch the iterates as k grows.')),
  no('It is not easier — you still need 99 multiplications', 'With the eigen-decomposition only n scalar powers are needed.', 'Missing the cancellation. If true, Google could not compute PageRank on billions of pages.', R('diagonalization', 'motivation', 'Study this in more detail: why repeated maps call for eigenvectors.')),
])
mc('diagonalization', 'q2', 'conceptual', 'Power iteration xₖ₊₁ = Axₖ/‖Axₖ‖ converges to…', [
  ok('the eigenvector of the eigenvalue with the largest magnitude', 'Each step multiplies the component along eigenvector i by λᵢ; the largest |λ| wins.'),
  no('the eigenvector of the smallest eigenvalue', 'Small |λ| components shrink relative to the others.', 'Reversing the growth rates. If true, PageRank would find the least important direction.', R('diagonalization', 'formal', 'Study this in more detail: power iteration.')),
  no('the starting vector x₀', 'x₀ is only the start; the iterates swing toward the dominant eigen-line.', 'Thinking A leaves vectors alone. If true, the PageRank steady state would depend on where you start.', R('diagonalization', 'intuition', 'Study this in more detail: drag x₀ to a different start.')),
  no('the zero vector', 'The normalisation keeps ‖xₖ‖ = 1, so it cannot go to 0.', 'Forgetting the normalisation. If true, the readout would show shrinking arrows.', R('diagonalization', 'formal', 'Study this in more detail: the division by ‖Axₖ‖.')),
])
num('diagonalization', 'n1', 'Markov matrix A = [[0.9, 0.3], [0.1, 0.7]]. Enter its steady state (eigenvector for λ = 1, entries summing to 1).', [0.75, 0.25], '(A − I)x = 0 gives −0.1x₁ + 0.3x₂ = 0, so x ∝ (3, 1) → (0.75, 0.25).', "A=np.array([[0.9,0.3],[0.1,0.7]]);w,V=np.linalg.eig(A);v=V[:,np.argmin(abs(w-1))];ans=v/v.sum()",
  [wr([3, 1], 'not normalised', 'Right direction; divide by 3 + 1 so the entries sum to 1.', R('diagonalization', 'example', 'Study this in more detail: normalising the steady state.')),
   wr([0.25, 0.75], 'swapped entries', 'Check: A(0.25, 0.75) = (0.45, 0.55) ≠ (0.25, 0.75).', R('diagonalization', 'example', 'Study this in more detail: solve −0.1x₁ + 0.3x₂ = 0.'))],
  {'feedback': 'Solve (A − I)x = 0, then scale x so its entries add to 1.', 'review': R('diagonalization', 'example', 'Study this in more detail: the worked example.')}, tol=1e-6)

# ---------------- spd ----------------
mc('spd', 'q1', 'conceptual', 'What does the spectral theorem guarantee for a real symmetric matrix S?', [
  ok('Real eigenvalues and an orthonormal basis of eigenvectors: S = QΛQᵀ', 'This is why symmetric matrices are the best-behaved: rotate, stretch along perpendicular axes, rotate back.'),
  no('All eigenvalues are positive', 'That is positive definiteness, an extra condition; [[1,2],[2,1]] is symmetric with eigenvalue −1.', 'Confusing symmetric with positive definite. If true, every symmetric quadratic form would be a bowl, never a saddle.', R('spd', 'intuition', 'Study this in more detail: raise b until the form becomes indefinite.')),
  no('S is diagonal', 'S becomes diagonal in the eigenvector basis, but S itself can have off-diagonal entries.', 'Mixing “diagonalisable” with “diagonal”. If true, [[2,1],[1,2]] would not be symmetric.', R('change-basis', 'formal', 'Study this in more detail: a diagonal matrix in a different basis.')),
  no('S is invertible', 'Symmetric matrices can be singular, e.g. [[1,1],[1,1]].', 'Assuming symmetry prevents zero eigenvalues. If true, the zero matrix would not be symmetric.', R('inverse', 'formal', 'Study this in more detail: invertible iff no zero eigenvalue / det ≠ 0.')),
])
mc('spd', 'q2', 'computational', 'Is S = [[1, 2], [2, 1]] positive definite?', [
  ok('No — its eigenvalues are 3 and −1, so xᵀSx < 0 for x = (1, −1)', 'xᵀSx = 1 − 4 + 1 = −2 for x = (1, −1): a saddle, so indefinite.'),
  no('Yes — all entries are positive', 'Positive entries do not imply positive definite; check eigenvalues or xᵀSx.', 'Equating positive entries with positive definite. If true, every matrix of all-positive entries would define a bowl.', R('spd', 'example', 'Study this in more detail: [[1,2],[2,1]] has det = −3.')),
  no('Yes — it is symmetric', 'Symmetry guarantees real eigenvalues, not positive ones.', 'Confusing the spectral theorem with positive definiteness. If true, −I would be positive definite.', R('spd', 'formal', 'Study this in more detail: positive definite ⇔ all λᵢ > 0.')),
  no('It cannot be determined without a computer', 'det = −3 < 0 already shows the two eigenvalues have opposite signs.', 'Thinking definiteness needs heavy computation. If true, 2×2 cases could not be classified by hand.', R('spd', 'formal', 'Study this in more detail: leading principal minors test.')),
], verify="assert np.allclose(sorted(np.linalg.eigvalsh([[1,2],[2,1]])),[-1,3])")
num('spd', 'n1', 'Evaluate the quadratic form xᵀSx for S = [[2, 1], [1, 2]] and x = (1, −1).', [2], 'xᵀSx = 2·1 + 2·1·(−1) + 2·1 = 2 (equivalently 1·λ for eigenvector (1, −1) with λ = 1, times ‖x‖² = 2).', "S=np.array([[2,1],[1,2.]]);x=np.array([1,-1.]);ans=x@S@x",
  [wr([6], 'added the cross term with the wrong sign', 'The cross term 2x₁x₂ = −2 here, not +2.', R('spd', 'example', 'Study this in more detail: expanding xᵀSx.')),
   wr([1], 'gave the eigenvalue', 'λ = 1 for this direction, but x has ‖x‖² = 2, so xᵀSx = 2.', R('spd', 'formal', 'Study this in more detail: the quadratic form xᵀSx.'))],
  {'feedback': 'Compute Sx first, then take the dot product with x.', 'review': R('spd', 'example', 'Study this in more detail: the worked example.')}, tol=1e-6)
