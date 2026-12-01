# ---------------- numerics ----------------
mc('numerics', 'q1', 'conceptual', 'To solve Ax = b in code, which is the recommended call?', [
  ok('np.linalg.solve(A, b)', 'solve runs LU with pivoting directly: fewer operations and smaller rounding error than forming A⁻¹.'),
  no('np.linalg.inv(A) @ b', 'It works on paper but computes all n columns of A⁻¹ (about 3× the work) and usually adds more rounding error.', 'Believing the inverse is the natural way to solve. If true, libraries would implement solve by calling inv — they do the opposite.', R('numerics', 'motivation', 'Study this in more detail: why solve beats inv.')),
  no('b / A', 'Element-wise division divides entries; it does not undo the matrix-vector product.', 'Treating matrices like numbers. If true, A·(b/A) would equal b, but entry-wise division ignores how A mixes entries.', R('systems', 'formal', 'Study this in more detail: what solving Ax = b means.')),
  no('np.linalg.det(A) * b', 'The determinant is one number; multiplying b by it does not solve anything.', 'Mixing up the determinant with the inverse. If true, every system would have solution x = (det A)·b, which fails even for A = [[2,0],[0,4]].', R('determinant', 'formal', 'Study this in more detail: what the determinant measures.')),
])
mc('numerics', 'q2', 'conceptual', 'A matrix has condition number κ ≈ 10⁸ and you compute in float64 (about 16 digits). Roughly how many correct digits can you expect in the solution?', [
  ok('About 8', 'Roughly log₁₀ κ = 8 digits are lost from the 16 available.'),
  no('About 16', 'Float64 stores 16 digits, but a large κ amplifies rounding errors by up to κ.', 'Ignoring conditioning. If true, nearly singular systems would be solved as accurately as well-behaved ones, contradicting the ε slider demo.', R('numerics', 'intuition', 'Study this in more detail: shrink ε and watch solutions spread.')),
  no('None — the answer is meaningless', 'κ = 10⁸ is bad but not hopeless in float64; it would be hopeless in float32 (about 7 digits).', 'Treating any large κ as fatal. If true, many real regression problems could not be solved at all.', R('numerics', 'formal', 'Study this in more detail: ‖δx‖/‖x‖ ≤ κ ‖δb‖/‖b‖.')),
  no('About 24', 'You cannot gain digits: log₁₀ κ is subtracted, not added.', 'Adding instead of subtracting the lost digits. If true, worse conditioning would improve accuracy.', R('numerics', 'formal', 'Study this in more detail: digits lost ≈ log₁₀ κ.')),
])
num('numerics', 'n1', 'For A = [[1, 1], [1, 1.0001]], solve Ax = b with b = (2, 2.0002). Enter x₁, x₂.', [0, 2], 'Row 2 − row 1: 0.0001·x₂ = 0.0002, so x₂ = 2 and x₁ = 0. A 0.005% change in b moved x from (1, 1) to (0, 2).', "ans=np.linalg.solve(np.array([[1,1],[1,1.0001]]),[2,2.0002])",
  [wr([1, 1], 'used the unperturbed answer', '(1, 1) solves b = (2, 2.0001). The tiny change in b moves the answer a lot — that is the point.', R('numerics', 'example', 'Study this in more detail: the ill-conditioned example.')),
   wr([2, 0], 'swapped x₁ and x₂', 'Right numbers, wrong order: x₂ = 2 comes from 0.0001·x₂ = 0.0002.', R('numerics', 'example', 'Study this in more detail: subtract row 1 from row 2.'))],
  {'feedback': 'Subtract row 1 from row 2 to get 0.0001·x₂ = 0.0002, then back-substitute.', 'review': R('numerics', 'example', 'Study this in more detail: the worked example.')}, tol=1e-6)

# ---------------- subspaces ----------------
mc('subspaces', 'q1', 'computational', 'A is 3×5 with rank 2. What is the dimension of its null space?', [
  ok('3', 'Rank–nullity: dim N(A) = n − r = 5 − 2 = 3.'),
  no('1', '3 − 2 = 1 uses the number of rows; the null space lives in ℝⁿ with n = 5 columns.', 'Using m instead of n. If true, the null space would be computed from the output space, but Ax = 0 is about inputs x ∈ ℝ⁵.', R('subspaces', 'formal', 'Study this in more detail: N(A) ⊆ ℝⁿ has dimension n − r.')),
  no('2', '2 is the rank — the dimension of the column and row spaces, not the null space.', 'Confusing rank with nullity. If true, rank + nullity would be 4, not n = 5.', R('subspaces', 'intuition', 'Study this in more detail: the four subspaces picture.')),
  no('0', 'A null space of dimension 0 needs rank = n = 5, impossible with only 3 rows.', 'Assuming Ax = 0 has only x = 0. If true, A would have 5 independent columns in ℝ³.', R('basis', 'formal', 'Study this in more detail: at most 3 independent vectors in ℝ³.')),
], verify="A=np.random.default_rng(0).normal(size=(3,2))@np.random.default_rng(1).normal(size=(2,5));assert 5-np.linalg.matrix_rank(A)==3")
mc('subspaces', 'q2', 'conceptual', 'x is in the null space of A and y is in the row space of A. What is xᵀy?', [
  ok('0', 'Ax = 0 says x is orthogonal to every row of A, hence to every combination of rows.'),
  no('It depends on x and y', 'Orthogonality holds for every such pair.', 'Thinking the subspaces are unrelated. If true, the big-picture demo would show the null space at varying angles to the row space — it is always at 90°.', R('subspaces', 'intuition', 'Study this in more detail: rank 1 in the big picture.')),
  no('1', 'Nothing normalises x or y; and the actual value is 0.', 'Assuming vectors from the two spaces are aligned. If true, x would have a component along the rows, so Ax would not be 0.', R('subspaces', 'formal', 'Study this in more detail: C(Aᵀ) ⊥ N(A).')),
  no('‖x‖·‖y‖', 'That would mean x and y point the same way, but the spaces are perpendicular.', 'Treating them as parallel. If true, x would lie in the row space and Ax = 0 would force x = 0.', R('dot', 'formal', 'Study this in more detail: a·b = ‖a‖‖b‖cos θ.')),
])
num('subspaces', 'n1', 'What is the rank of A = [[1, 2, 3], [2, 4, 6], [1, 0, 1]]?', [2], 'Row 2 = 2·row 1, and row 3 is not a multiple of row 1, so there are 2 independent rows.', "ans=np.linalg.matrix_rank(np.array([[1,2,3],[2,4,6],[1,0,1]]))",
  [wr([3], 'counted rows', 'There are 3 rows but row 2 is twice row 1, so only 2 are independent.', R('subspaces', 'example', 'Study this in more detail: the rank-1 example where row 2 = 2·row 1.')),
   wr([1], 'missed the third row', 'Row 3 = (1, 0, 1) is not a multiple of (1, 2, 3), so it adds a direction.', R('basis', 'formal', 'Study this in more detail: rank = number of independent columns (or rows).'))],
  {'feedback': 'Count independent rows: check whether any row is a combination of the others.', 'review': R('subspaces', 'example', 'Study this in more detail: the worked example.')}, tol=1e-9)

# ---------------- projection ----------------
mc('projection', 'q1', 'conceptual', 'P is a projection matrix. What is P²?', [
  ok('P', 'Projecting a point that is already on the subspace leaves it there: P(Px) = Px.'),
  no('I', 'P² = I would mean projecting twice undoes the projection, but a shadow of a shadow is the same shadow.', 'Confusing projection with reflection. If true, P would be invertible, yet it squashes the perpendicular direction to 0.', R('projection', 'formal', 'Study this in more detail: P² = P.')),
  no('0', 'Then Px would vanish after two projections, but points on the line stay put.', 'Thinking repeated projection shrinks to nothing. If true, Pp = 0 for p on the line, so the line would not be part of the projection’s output.', R('projection', 'intuition', 'Study this in more detail: drag b and watch p.')),
  no('2P', 'Projection does not grow vectors; P(Px) = Px.', 'Expecting a doubling effect. If true, projecting repeatedly would make vectors grow without bound.', R('projection', 'example', 'Study this in more detail: P = aaᵀ/aᵀa in the worked example.')),
])
mc('projection', 'q2', 'conceptual', 'Why is the error e = b − p perpendicular to the subspace we project onto?', [
  ok('Because the closest point is reached exactly when the remaining error has no component along the subspace', 'If e had a component along the subspace, moving p in that direction would get closer to b.'),
  no('Because b is always perpendicular to the subspace', 'b is arbitrary; only the error part is perpendicular.', 'Thinking the whole vector is perpendicular. If true, p would always be 0.', R('projection', 'intuition', 'Study this in more detail: the right angle between e and the line.')),
  no('Because the subspace contains b', 'If b were in the subspace, p = b and e = 0; the interesting case is b outside.', 'Assuming b already lies in the subspace. If true, no projection would ever be needed.', R('projection', 'motivation', 'Study this in more detail: why we need the closest point.')),
  no('It is a convention, not a fact', 'It follows from minimising distance (Pythagoras), not from a choice.', 'Treating perpendicularity as arbitrary. If true, a slanted error could be shorter, contradicting Pythagoras.', R('projection', 'formal', 'Study this in more detail: Aᵀ(b − Ax̂) = 0.')),
])
num('projection', 'n1', 'Project b = (5, 0) onto the line through a = (3, 4). Enter the projection p as two numbers.', [1.8, 2.4], 'aᵀb/aᵀa = 15/25 = 0.6, so p = 0.6·(3, 4) = (1.8, 2.4).', "a=np.array([3,4.]);b=np.array([5,0.]);ans=(a@b)/(a@a)*a",
  [wr([3, 4], 'used a itself', 'p must be scaled by aᵀb/aᵀa = 0.6.', R('projection', 'example', 'Study this in more detail: the x̂ = aᵀb/aᵀa step.')),
   wr([9, 12], 'divided by ‖a‖ instead of ‖a‖²', 'You used aᵀb/‖a‖ = 3 as the coefficient; it must be aᵀb/aᵀa = 15/25.', R('projection', 'formal', 'Study this in more detail: P = aaᵀ/aᵀa.')),
   wr([3.2, -2.4], 'gave the error vector', 'That is e = b − p, the perpendicular part. p is the part along a.', R('projection', 'intuition', 'Study this in more detail: p versus e in the playground.'))],
  {'feedback': 'Compute x̂ = (aᵀb)/(aᵀa) and then p = x̂·a.', 'review': R('projection', 'example', 'Study this in more detail: the worked example.')}, tol=1e-6)

# ---------------- least-squares ----------------
mc('least-squares', 'q1', 'conceptual', 'In least squares, which equation characterises the best x̂?', [
  ok('AᵀA x̂ = Aᵀb', 'The normal equations say the residual b − Ax̂ is perpendicular to every column of A.'),
  no('A x̂ = b', 'With more equations than unknowns this usually has no solution — that is why we need least squares.', 'Expecting an exact fit. If true, any noisy data would lie exactly on a line.', R('least-squares', 'motivation', 'Study this in more detail: overdetermined systems.')),
  no('AAᵀ x̂ = b', 'Shapes: AAᵀ is m×m but x̂ has n entries, so this does not even type-check.', 'Transposing the wrong factor. If true, for a 100×2 data matrix x̂ would need 100 entries instead of 2.', R('least-squares', 'formal', 'Study this in more detail: the normal equations.')),
  no('x̂ = Aᵀb', 'This skips the (AᵀA)⁻¹ factor; it is only correct when the columns are orthonormal.', 'Forgetting to account for column lengths and angles. If true, rescaling a feature would change predictions.', R('projection', 'formal', 'Study this in more detail: x̂ = (AᵀA)⁻¹Aᵀb.')),
])
mc('least-squares', 'q2', 'conceptual', 'What does ridge regression (adding λI to AᵀA, λ > 0) do?', [
  ok('Shrinks the coefficients toward 0 and makes the system always solvable', 'AᵀA + λI is always invertible for λ > 0 and penalises large coefficients.'),
  no('Makes the fit exact', 'Ridge usually increases training error slightly in exchange for stability.', 'Thinking regularisation improves the training fit. If true, larger λ would always give a smaller residual, but the playground shows the opposite.', R('least-squares', 'intuition', 'Study this in more detail: raise λ and watch the line.')),
  no('Removes outliers', 'Ridge treats all points equally; it changes the coefficients, not the data.', 'Confusing regularisation with data cleaning. If true, the residual for an outlier would be zero after ridge.', R('least-squares', 'formal', 'Study this in more detail: (AᵀA + λI)x̂ = Aᵀb.')),
  no('Makes AᵀA singular', 'Adding λI adds λ to every diagonal entry, which pushes it away from singular.', 'Reversing the effect. If true, ridge would fail exactly when it is needed.', R('numerics', 'formal', 'Study this in more detail: conditioning and near-singular matrices.')),
])
num('least-squares', 'n1', 'Fit y ≈ c + m·x to the points (0, 1), (1, 3), (2, 4). Enter c, m.', [7/6, 1.5], 'AᵀA = [[3, 3], [3, 5]], Aᵀy = (8, 11): c = 7/6 ≈ 1.167, m = 1.5.', "A=np.c_[np.ones(3),[0,1,2.]];ans=np.linalg.lstsq(A,[1,3,4.],rcond=None)[0]",
  [wr([1.5, 7/6], 'swapped c and m', 'Right numbers, wrong order: c (intercept) comes first.', R('least-squares', 'example', 'Study this in more detail: the columns of A are (1, xᵢ).')),
   wr([1, 1.5], 'line through the first point', 'Forcing the line through (0, 1) is not least squares; the best line misses every point a little.', R('least-squares', 'intuition', 'Study this in more detail: the residuals are balanced, not zero.'))],
  {'feedback': 'Form AᵀA and Aᵀy with A = [[1,0],[1,1],[1,2]] and solve the 2×2 system.', 'review': R('least-squares', 'example', 'Study this in more detail: the worked example uses these points.')}, tol=1e-3)
