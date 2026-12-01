# ---------------- matmul ----------------
mc('matmul', 'q1', 'computational', 'A is 3×4 and B is 4×2. What is the shape of AB, and is BA defined?', [
  ok('AB is 3×2; BA is not defined', 'Inner sizes 4 and 4 match for AB, leaving 3×2. For BA the inner sizes are 2 and 3, which do not match.'),
  no('AB is 4×4; BA is 3×2', 'The result keeps the outer sizes (3 and 2), not the inner ones, and BA is undefined.', 'Keeping the inner dimensions. If true, the matched dimension would survive multiplication, yet each entry of AB sums over it and it disappears.', R('matmul', 'formal', 'Study this in more detail: (m×n)(n×p) = m×p.')),
  no('AB is 3×2; BA is 2×4', 'BA would need B’s columns (2) to match A’s rows (3); they do not.', 'Assuming any two matrices can be multiplied in either order. If true, AB and BA would always both exist, which only happens when the shapes are compatible both ways.', R('matmul', 'example', 'Study this in more detail: the shapes example (3×4 times 4×2).')),
  no('Neither product is defined', 'AB is defined because A has 4 columns and B has 4 rows.', 'Requiring equal shapes for multiplication. If true, you could only multiply a matrix by matrices of the same size, which would rule out Ax for a vector x.', R('matmul', 'intuition', 'Study this in more detail: the shape diagram in the playground.')),
], verify="assert (np.ones((3,4))@np.ones((4,2))).shape==(3,2)")
mc('matmul', 'q2', 'conceptual', 'Which identity is always true for matrices A, B of compatible shapes?', [
  ok('(AB)ᵀ = BᵀAᵀ', 'Transposing reverses the order of the factors, like taking off socks and shoes.'),
  no('AB = BA', 'Order matters: the worked example shows AB swaps columns of A while BA swaps rows.', 'Treating matrices like numbers. If true, “rotate then shear” would always equal “shear then rotate”, which the playground shows is false.', R('matmul', 'example', 'Study this in more detail: AB ≠ BA in the worked example.')),
  no('(AB)ᵀ = AᵀBᵀ', 'The factors must be reversed; with non-square shapes AᵀBᵀ is often not even defined.', 'Thinking transpose distributes without reordering. If true, (3×4)(4×2) transposed would be (4×3)(2×4), which cannot be multiplied.', R('matmul', 'formal', 'Study this in more detail: the transpose rule.')),
  no('AB = 0 implies A = 0 or B = 0', 'Two non-zero matrices can multiply to zero, e.g. [[0,1],[0,0]]² = 0.', 'Carrying over the number rule “ab = 0 ⇒ a = 0 or b = 0”. If true, a map could never squash everything another map produces to 0.', R('matmul', 'intuition', 'Study this in more detail: composition — apply B, then A.')),
])
num('matmul', 'n1', 'Compute AB for A = [[1, 2], [3, 4]] and B = [[2, 0], [1, 1]]. Enter the four entries row by row.', [4, 2, 10, 4], 'Row 1: (1·2+2·1, 1·0+2·1) = (4, 2); row 2: (3·2+4·1, 3·0+4·1) = (10, 4).', "ans=(np.array([[1,2],[3,4]])@np.array([[2,0],[1,1]])).ravel()",
  [wr([2, 4, 6, 8], 'computed BA', 'That is BA. AB uses rows of A with columns of B.', R('matmul', 'example', 'Study this in more detail: AB ≠ BA.')),
   wr([2, 0, 3, 4], 'multiplied entry by entry', 'You multiplied matching entries. Matrix multiplication takes row-times-column dot products.', R('matmul', 'formal', 'Study this in more detail: (AB)ᵢⱼ = Σₖ AᵢₖBₖⱼ.')),
   wr([4, 10, 2, 4], 'transposed the result', 'Right numbers, transposed. Enter row 1 first: (4, 2), then row 2: (10, 4).', R('matmul', 'formal', 'Study this in more detail: entry (i, j) is row i of A times column j of B.'))],
  {'feedback': 'Compute each entry as (row i of A)·(column j of B), then list row 1 then row 2.', 'review': R('matmul', 'formal', 'Study this in more detail: the entry formula.')}, tol=1e-6)

# ---------------- systems ----------------
mc('systems', 'q1', 'conceptual', 'Elimination on a 3×3 system finds only two non-zero pivots. What can you conclude?', [
  ok('The matrix is singular: the system has no solution or infinitely many', 'With fewer than n pivots a free variable appears; depending on b, the equations are inconsistent or have a whole family of solutions.'),
  no('There is exactly one solution', 'A unique solution for every b needs n = 3 pivots.', 'Thinking elimination always ends in one answer. If true, a system like x + y = 1, 2x + 2y = 2 would have a single solution, but every point on that line works.', R('systems', 'formal', 'Study this in more detail: exactly one solution iff n non-zero pivots.')),
  no('Elimination failed and must be redone with a row swap', 'Swapping rows helps when a zero sits in a pivot position but a lower row has a non-zero entry; here a whole pivot is genuinely missing.', 'Believing every zero pivot is a bookkeeping accident. If true, every square system would have exactly one solution after enough swaps.', R('systems', 'intuition', 'Study this in more detail: when a row swap (P) is needed in the stepper.')),
  no('The third variable must be zero', 'A missing pivot means the third variable is free (any value), not forced to 0.', 'Confusing “free” with “zero”. If true, the solutions would form a single point rather than a line.', R('systems', 'example', 'Study this in more detail: how back substitution assigns variables.')),
])
mc('systems', 'q2', 'conceptual', 'Why does software store the LU factorisation instead of re-running elimination for each new right-hand side b?', [
  ok('Because the expensive elimination work depends only on A; each new b then needs only two cheap triangular solves', 'Factoring costs about n³ operations once; solving Ly = Pb and Ux = y costs about n² per right-hand side.'),
  no('Because LU gives a more exact answer than elimination', 'LU is elimination with the multipliers saved; the arithmetic is the same.', 'Thinking LU is a different algorithm. If true, the stepper would produce different U entries than plain elimination — it produces the same.', R('systems', 'formal', 'Study this in more detail: PA = LU stores the multipliers.')),
  no('Because L and U are always diagonal', 'They are triangular, not diagonal; triangular systems are what make the solves cheap.', 'Confusing triangular with diagonal. If true, solving would need no back substitution at all.', R('systems', 'intuition', 'Study this in more detail: watch L and U fill in during the stepper.')),
  no('Because LU works even when A is singular, unlike elimination', 'Both meet the same zero pivot; LU does not rescue a singular matrix.', 'Expecting a factorisation to fix singularity. If true, LU would solve systems that have no solution.', R('systems', 'example', 'Study this in more detail: the multiplier ℓ₂₁ in the worked example.')),
])
num('systems', 'n1', 'Solve x + 2y = 5, 3x + 4y = 6. Enter x, y.', [-4, 4.5], 'Subtract 3×row 1 from row 2: −2y = −9, so y = 4.5 and x = 5 − 9 = −4.', "ans=np.linalg.solve(np.array([[1,2],[3,4.]]),[5,6])",
  [wr([4.5, -4], 'swapped x and y', 'Right numbers, wrong order: x comes first.', R('systems', 'example', 'Study this in more detail: back substitution finds the last variable first, but report x first.')),
   wr([4, -4.5], 'sign error', 'Signs flipped: check 3x + 4y = 6 with x = 4, y = −4.5 gives −6, not 6.', R('systems', 'example', 'Study this in more detail: subtracting a multiple of a row, including the right-hand side.'))],
  {'feedback': 'Eliminate x from row 2 (subtract 3 × row 1, right-hand side too), solve for y, then substitute back.', 'review': R('systems', 'intuition', 'Study this in more detail: the elimination stepper.')}, tol=1e-6)

# ---------------- determinant ----------------
mc('determinant', 'q1', 'computational', 'det [[2, 1], [1, 3]] equals 5. What happens to a shape of area 2 under this matrix?', [
  ok('Its area becomes 10', '|det| is the area scale factor: 2 × 5 = 10.'),
  no('Its area becomes 7', 'Areas are multiplied by the determinant, not increased by it.', 'Thinking the determinant is added to areas. If true, a tiny square and a huge one would gain the same amount of area.', R('determinant', 'intuition', 'Study this in more detail: the unit square’s area in the playground.')),
  no('Its area stays 2', 'Only matrices with |det| = 1 preserve area.', 'Equating linear maps with rigid motions. If true, scaling by [[2, 0], [0, 3]] would not change areas, but it multiplies them by 6.', R('determinant', 'formal', 'Study this in more detail: |det A| is the volume scaling factor.')),
  no('Its area becomes 2/5', 'Dividing by det is what undoing the map would do, not what A does.', 'Mixing up A and its reverse. If true, applying A then the reverse would scale areas by 1/25 instead of 1.', R('determinant', 'example', 'Study this in more detail: “multiplies every area by 5”.')),
], verify="assert abs(np.linalg.det([[2,1],[1,3]])*2-10)<1e-9")
mc('determinant', 'q2', 'conceptual', 'A 2×2 matrix has a negative determinant. What does it do to the plane?', [
  ok('It flips orientation (like a mirror) while scaling areas by |det|', 'The sign records orientation: the shaded square turns orange in the playground.'),
  no('It shrinks areas', 'Shrinking is |det| < 1; the sign is separate from the size.', 'Reading the sign as “smaller”. If true, det = −10 would shrink areas, but it multiplies them by 10.', R('determinant', 'intuition', 'Study this in more detail: drag a₁ past a₂ and watch the colour flip.')),
  no('It cannot be undone', 'Only det = 0 means the map cannot be undone (it squashes the plane); det = −3 can be undone just as well as det = 3.', 'Confusing negative with zero. If true, every reflection would be impossible to undo, yet a reflection undoes itself.', R('determinant', 'formal', 'Study this in more detail: det A = 0 iff columns are dependent.')),
  no('It rotates by 180°', 'A 180° rotation [[−1,0],[0,−1]] has det +1; it does not flip orientation.', 'Equating “negative” with “turn around”. If true, two negative-det maps composed would rotate by 360°, but det(AB) = det A · det B > 0 is simply orientation-preserving.', R('determinant', 'formal', 'Study this in more detail: det(AB) = det A · det B.')),
])
num('determinant', 'n1', 'Compute det [[4, 6], [2, 5]].', [8], '4·5 − 6·2 = 20 − 12 = 8.', "ans=np.linalg.det(np.array([[4,6],[2,5.]]))",
  [wr([32], 'added the cross terms', 'You computed 4·5 + 6·2; the formula subtracts: ad − bc.', R('determinant', 'formal', 'Study this in more detail: the 2×2 formula a₁₁a₂₂ − a₁₂a₂₁.')),
   wr([-8], 'sign error', 'You computed bc − ad. The main diagonal product comes first: ad − bc.', R('determinant', 'example', 'Study this in more detail: det [[2,1],[1,3]] = 2·3 − 1·1.'))],
  {'feedback': 'Use det = a₁₁a₂₂ − a₁₂a₂₁ = 4·5 − 6·2.', 'review': R('determinant', 'formal', 'Study this in more detail: the 2×2 determinant formula.')}, tol=1e-6)

# ---------------- inverse ----------------
mc('inverse', 'q1', 'computational', 'What is the inverse of A = [[2, 0], [0, 4]]?', [
  ok('[[0.5, 0], [0, 0.25]]', 'A scales x by 2 and y by 4; undoing it scales by ½ and ¼.'),
  no('[[−2, 0], [0, −4]]', 'Negating entries gives −A, not A⁻¹; (−A)A = −A² ≠ I.', 'Thinking “inverse” means “negative”. If true, A⁻¹A would be −A², which is not the identity.', R('inverse', 'formal', 'Study this in more detail: A⁻¹A = I.')),
  no('[[4, 0], [0, 2]]', 'Swapping the diagonal without dividing by det = 8 gives 8·A⁻¹.', 'Forgetting to divide by the determinant. If true, the product with A would be 8I instead of I.', R('inverse', 'example', 'Study this in more detail: the 1/det factor in the worked example.')),
  no('It has no inverse', 'det A = 8 ≠ 0, so A is invertible.', 'Thinking diagonal matrices are special cases without inverses. If true, simple scaling of an image could never be undone.', R('inverse', 'formal', 'Study this in more detail: invertible iff det A ≠ 0.')),
], verify="assert np.allclose(np.linalg.inv([[2,0],[0,4]]),[[0.5,0],[0,0.25]])")
mc('inverse', 'q2', 'conceptual', 'If A and B are invertible, what is (AB)⁻¹?', [
  ok('B⁻¹A⁻¹', 'AB means “do B, then A”; to undo it, first undo A, then undo B.'),
  no('A⁻¹B⁻¹', 'The order must be reversed; A⁻¹B⁻¹·AB is not I in general.', 'Assuming inverses keep the order. If true, taking off your shoes before your socks would work.', R('inverse', 'formal', 'Study this in more detail: (AB)⁻¹ = B⁻¹A⁻¹.')),
  no('BA', 'BA is a product, not an undo; it is not even related to AB in general.', 'Thinking reversing the order alone undoes a product. If true, (AB)(BA) would always be I.', R('matmul', 'formal', 'Study this in more detail: composition order in matrix products.')),
  no('It may not exist even though A and B are invertible', 'det(AB) = det A · det B ≠ 0, so AB is always invertible.', 'Fearing products lose invertibility. If true, composing two undoable steps could produce an un-undoable one.', R('determinant', 'formal', 'Study this in more detail: det(AB) = det A · det B.')),
])
num('inverse', 'n1', 'Compute A⁻¹ for A = [[3, 1], [2, 4]]. Enter the four entries row by row.', [0.4, -0.1, -0.2, 0.3], '(1/10)·[[4, −1], [−2, 3]] since det A = 12 − 2 = 10.', "ans=np.linalg.inv(np.array([[3,1],[2,4.]])).ravel()",
  [wr([4, -1, -2, 3], 'forgot to divide by det', 'This is 10·A⁻¹; divide every entry by det A = 10.', R('inverse', 'example', 'Study this in more detail: the 1/det factor.')),
   wr([0.4, -0.2, -0.1, 0.3], 'transposed', 'You wrote the transpose. The off-diagonal entries are −b/det = −0.1 (top right) and −c/det = −0.2 (bottom left).', R('inverse', 'example', 'Study this in more detail: which entries swap and which change sign.')),
   wr([0.4, 0.1, 0.2, 0.3], 'missed the sign change', 'The off-diagonal entries must change sign: [[d, −b], [−c, a]]/det.', R('inverse', 'example', 'Study this in more detail: the 2×2 inverse pattern.'))],
  {'feedback': 'Use A⁻¹ = (1/det A)·[[d, −b], [−c, a]] with det A = 10.', 'review': R('inverse', 'example', 'Study this in more detail: the worked example uses this exact matrix.')}, tol=1e-6)
