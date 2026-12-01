# ---------------- axioms ----------------
mc('axioms', 'q1', 'conceptual', 'Which of these sets is a subspace of ℝ²?', [
  ok('The line y = −3x', 'It contains (0, 0), and sums and multiples of points with y = −3x still satisfy y = −3x.'),
  no('The line y = 2x + 1', 'It misses the origin: (0, 0) does not satisfy 0 = 2·0 + 1, so there is no zero vector.', 'Believing any straight line is a subspace. If true, adding two points on the line would stay on it — but (0,1) + (1,3) = (1,4), which is not on y = 2x + 1.', R('axioms', 'example', 'Study this in more detail: the y = 2x versus y = 2x + 1 worked example.')),
  no('The first quadrant {x ≥ 0, y ≥ 0}', 'Scaling (1, 1) by −1 gives (−1, −1), which leaves the set, so it is not closed under scaling.', 'Forgetting negative scalars. If true, every vector would have to lack an additive inverse — yet the axioms require −u in the set.', R('axioms', 'intuition', 'Study this in more detail: run the checker on “Positive reals”.')),
  no('The unit circle x² + y² = 1', 'It does not contain 0, and (1,0) + (0,1) = (1,1) has length √2, so it is not closed under addition.', 'Thinking any nice-looking curve through the plane is a subspace. If true, sums of unit vectors would always have length 1, which fails for perpendicular ones.', R('axioms', 'formal', 'Study this in more detail: the subspace test (contains 0, closed under + and scaling).')),
])
mc('axioms', 'q2', 'conceptual', 'Why do ML pipelines usually convert 8-bit (uint8) images to float (decimal) numbers before doing arithmetic?', [
  ok('Because uint8 addition and scaling clip or wrap around, breaking the vector-space rules', '200 + 100 wraps to 44 in uint8, so closure and distributivity fail; floats behave (approximately) like real numbers.'),
  no('Because floats use less memory', 'They use more: float32 is 4 bytes per value versus 1 byte for uint8.', 'Assuming the conversion is for efficiency. If true, frameworks would store everything as float to save space, but they keep uint8 on disk precisely because it is smaller.', R('axioms', 'motivation', 'Study this in more detail: the uint8 wrap-around example.')),
  no('Because integers are not a field', 'True that ℤ is not a field, but uint8 values are not even the integers: they wrap modulo 256. The practical problem is the wrap/clip.', 'Equating uint8 with ℤ. If true, 200 + 100 would equal 300, but uint8 gives 44.', R('axioms', 'formal', 'Study this in more detail: the ten axioms assume real-number arithmetic for the scalars.')),
  no('Because GPUs cannot read integers', 'GPUs handle integers fine; the issue is mathematical correctness of the operations.', 'Blaming hardware for a mathematical property. If true, integer image decoding on GPUs would be impossible, yet it is routine.', R('axioms', 'intuition', 'Study this in more detail: run the checker on “8-bit pixels”.')),
])
num('axioms', 'n1', 'In uint8 arithmetic (values wrap modulo 256), what is 200 + 100?', [44], '300 − 256 = 44: the value wraps around, which is why uint8 images are not a vector space.', "ans=int((np.array([200],dtype=np.uint8)+np.array([100],dtype=np.uint8))[0])",
  [wr([300], 'used real-number arithmetic', '300 is the mathematical answer, but uint8 cannot store values above 255 and wraps around.', R('axioms', 'motivation', 'Study this in more detail: why raw images break the rules.')),
   wr([255], 'assumed clipping', 'Some image libraries clip to 255, but plain uint8 arithmetic in NumPy wraps modulo 256.', R('axioms', 'intuition', 'Study this in more detail: run the Python cell in this section.'))],
  {'feedback': 'Compute 200 + 100 and subtract 256 because uint8 stores only 0–255 and wraps around.', 'review': R('axioms', 'python', 'Study this in more detail: the uint8 example cell.')}, tol=1e-9)

# ---------------- span ----------------
mc('span', 'q1', 'conceptual', 'What is the span of (1, 2) and (2, 4) in ℝ²?', [
  ok('A line through the origin', '(2, 4) = 2·(1, 2), so every combination a(1,2) + b(2,4) = (a + 2b)(1, 2) lies on one line.'),
  no('All of ℝ²', 'Two vectors span the plane only if they are not multiples of each other; here they are.', 'Counting vectors instead of independent directions. If true, the point (1, 0) would be reachable, but a(1,2) + b(2,4) always has second entry twice the first.', R('span', 'intuition', 'Study this in more detail: press “Make dependent” in the playground.')),
  no('Only the two points (1, 2) and (2, 4)', 'The span includes every combination, e.g. 0.5·(1,2) = (0.5,1) and −(1,2).', 'Forgetting that weights can be any real numbers. If true, the span would not contain 0, so it could not be a subspace.', R('span', 'formal', 'Study this in more detail: the definition {c₁v₁ + … + cₖvₖ}.')),
  no('Only the zero vector', 'Non-zero vectors always span at least their own line.', 'Thinking dependence destroys everything. If true, a single non-zero vector would span nothing.', R('span', 'example', 'Study this in more detail: which vectors are reachable in the worked example.')),
])
mc('span', 'q2', 'computational', 'With A having columns (1, 0) and (1, 2), what is A·(3, −1)?', [
  ok('(2, −2)', '3·(1, 0) + (−1)·(1, 2) = (3 − 1, 0 − 2) = (2, −2): a combination of the columns.'),
  no('(3, −1)', 'That is the input vector unchanged; A mixes its columns with these weights.', 'Thinking a matrix leaves its input alone. If true, multiplying by any matrix would leave every vector unchanged, and the columns of A would play no role.', R('span', 'formal', 'Study this in more detail: Ax = x₁a₁ + x₂a₂.')),
  no('(3, 1)', 'This combines the rows instead of the columns (row 1 · x = 3 − 1 = 2, not 3).', 'Mixing up the column and row pictures. If true, Ax would be built from the rows of A used as vectors, which gives a different answer whenever the rows and columns of A differ.', R('span', 'intuition', 'Study this in more detail: “matrix times weights is mixing the columns”.')),
  no('(4, 2)', '(4, 2) = 3·(1, 0) + 1·(1, 2): the sign of the second weight was dropped. The weights are 3 and −1.', 'Ignoring the sign of a weight. If true, A·(3, −1) and A·(3, 1) would be equal, so A could never map two different inputs apart along the second column.', R('span', 'example', 'Study this in more detail: the coefficients a = 3.2, b = −0.4 example.')),
], verify="assert np.allclose(np.array([[1,1],[0,2]])@[3,-1],[2,-2])")
num('span', 'n1', 'Find weights a, b with a·(1, 1) + b·(1, −1) = (5, 1). Enter a, b.', [3, 2], 'a + b = 5 and a − b = 1 give a = 3, b = 2.', "ans=np.linalg.solve(np.array([[1,1],[1,-1.]]),[5,1])",
  [wr([2, 3], 'swapped a and b', 'You found the right numbers in the wrong order: check 2·(1,1) + 3·(1,−1) = (5, −1), not (5, 1).', R('span', 'example', 'Study this in more detail: write the two equations entry by entry.')),
   wr([3, -2], 'sign error', 'Check the second entry: a·1 + b·(−1) must equal 1, so a − b = 1 and b = +2.', R('span', 'example', 'Study this in more detail: the worked example solves exactly this kind of system.'))],
  {'feedback': 'Write one equation per entry: a + b = 5 and a − b = 1, then add/subtract them.', 'review': R('span', 'example', 'Study this in more detail: the worked example.')}, tol=1e-6)

# ---------------- basis ----------------
mc('basis', 'q1', 'conceptual', 'Four vectors in ℝ³ are always…', [
  ok('linearly dependent', 'ℝ³ has dimension 3, so at most 3 vectors can be independent; the fourth is a combination of the others.'),
  no('linearly independent', 'Independence needs at most dim V vectors; four exceeds 3.', 'Believing more vectors means more independent directions without limit. If true, ℝ³ would contain 4 independent directions and its dimension would be at least 4.', R('basis', 'formal', 'Study this in more detail: all bases have the same size, the dimension.')),
  no('a basis of ℝ³', 'A basis must be independent; four vectors in ℝ³ cannot be.', 'Thinking “spans” is enough for a basis. If true, coordinates would not be unique — the same point would have many coordinate lists.', R('basis', 'intuition', 'Study this in more detail: “a third ruler in the same plane adds nothing new”.')),
  no('unable to span ℝ³', 'They can span ℝ³ (e.g. the three axis vectors plus any fourth); they just cannot be independent.', 'Confusing “dependent” with “not spanning”. If true, adding a vector to a spanning set could make it stop spanning, which is impossible.', R('basis', 'example', 'Study this in more detail: the dependent triple in the worked example.')),
])
mc('basis', 'q2', 'computational', 'What is the dimension of the space of polynomials of degree at most 3?', [
  ok('4', 'A basis is {1, t, t², t³}: four coefficients describe each polynomial.'),
  no('3', 'Counting only up to the degree misses the constant term 1.', 'Equating degree with dimension. If true, constants (degree 0) would form a space of dimension 0, but the constants form a line.', R('basis', 'formal', 'Study this in more detail: dimension = number of basis vectors.')),
  no('Infinite', 'Only polynomials of all degrees form an infinite-dimensional space; bounding the degree gives 4 dimensions.', 'Thinking functions always form infinite-dimensional spaces. If true, a cubic could not be stored with four numbers.', R('axioms', 'formal', 'Study this in more detail: polynomials as a vector space.')),
  no('1', 'One basis polynomial cannot produce both 1 and t³ by scaling.', 'Thinking one “polynomial” direction suffices. If true, every cubic would be a multiple of a single fixed polynomial.', R('basis', 'intuition', 'Study this in more detail: how many “rulers” are needed.')),
], verify="assert np.linalg.matrix_rank(np.vander(np.linspace(0,1,10),4))==4")
num('basis', 'n1', 'Find the coordinates of x = (5, 4) in the basis b₁ = (1, 0), b₂ = (1, 2). Enter c₁, c₂.', [3, 2], '2c₂ = 4 gives c₂ = 2; c₁ + 2 = 5 gives c₁ = 3. Check: 3(1,0) + 2(1,2) = (5, 4).', "ans=np.linalg.solve(np.array([[1,1],[0,2.]]),[5,4])",
  [wr([5, 4], 'gave standard coordinates', 'Those are the coordinates in the standard basis. In the basis b₁, b₂ you need c₁b₁ + c₂b₂ = x.', R('basis', 'example', 'Study this in more detail: the coordinates example with x = (3, 4).')),
   wr([5, 2], 'forgot b₂ has a first entry', 'b₂ = (1, 2) also contributes to the first entry: c₁ + c₂ = 5, so c₁ = 3.', R('basis', 'intuition', 'Study this in more detail: follow the dashed path in the playground.'))],
  {'feedback': 'Solve c₁·(1,0) + c₂·(1,2) = (5,4) entry by entry, starting with the second entry.', 'review': R('basis', 'example', 'Study this in more detail: the worked example.')}, tol=1e-6)

# ---------------- linear-maps ----------------
mc('linear-maps', 'q1', 'computational', 'A linear map sends î = (1, 0) to (1, 2) and ĵ = (0, 1) to (3, 4). Which matrix represents it?', [
  ok('[[1, 3], [2, 4]]', 'The images of the basis vectors are the columns: column 1 = (1, 2), column 2 = (3, 4).'),
  no('[[1, 2], [3, 4]]', 'Here the images were written as rows; this is the transpose of the right matrix.', 'Writing images of basis vectors as rows. If true, A·(1, 0) would give the first column (1, 3), not the required (1, 2).', R('linear-maps', 'formal', 'Study this in more detail: A = [T(e₁) … T(eₙ)] — images are columns.')),
  no('[[4, 3], [2, 1]]', 'Entries were reversed; nothing in the definition reverses order.', 'Guessing a pattern instead of using the definition. If true, A·(1, 0) = (4, 2), which is not where î goes.', R('linear-maps', 'intuition', 'Study this in more detail: drag the column tips in the playground.')),
  no('[[1, 0], [0, 1]]', 'That matrix leaves î and ĵ where they are, so it does nothing.', 'Thinking the basis vectors define the matrix rather than their images. If true, every linear map would leave every vector unchanged.', R('linear-maps', 'example', 'Study this in more detail: building the rotation matrix from where î and ĵ land.')),
], verify="A=np.array([[1,3],[2,4]]);assert np.allclose(A@[1,0],[1,2]) and np.allclose(A@[0,1],[3,4])")
mc('linear-maps', 'q2', 'conceptual', 'Is the translation x ↦ x + (1, 0) a linear map?', [
  ok('No — it moves the origin, but every linear map sends 0 to 0', 'T(0) = (1, 0) ≠ 0, and T(2x) = 2x + (1,0) ≠ 2T(x). It is an affine map.'),
  no('Yes — it keeps lines straight', 'Keeping lines straight is necessary but not sufficient; linear maps must also fix the origin.', 'Equating “straight lines stay straight” with linear. If true, it would have a matrix A with A·0 = (1, 0), but A·0 is always 0.', R('linear-maps', 'formal', 'Study this in more detail: linear maps send 0 to 0.')),
  no('Yes — it is a rotation', 'Translations slide every point; rotations turn about the origin and fix it.', 'Mixing translation with rotation. If true, the point (0, 0) would stay put, but it moves to (1, 0).', R('linear-maps', 'intuition', 'Study this in more detail: the origin stays put under a linear map.')),
  no('Only for vectors with positive entries', 'Linearity must hold for all inputs; one failure (e.g. at x = 0) is enough to rule it out.', 'Thinking linearity can hold “in some region”. If true, the linearity tester would pass on some random pairs and fail on others for a linear map — it never does.', R('linear-maps', 'intuition', 'Study this in more detail: run the linearity tester on Translation.')),
])
num('linear-maps', 'n1', 'R is rotation by 90° counter-clockwise, R = [[0, −1], [1, 0]]. Compute R·(3, 1).', [-1, 3], '3·(0, 1) + 1·(−1, 0) = (−1, 3).', "ans=np.array([[0,-1],[1,0]])@np.array([3,1])",
  [wr([1, -3], 'rotated clockwise (sign error)', 'That is the clockwise rotation (or −R·x). Counter-clockwise by 90° sends (1, 0) to (0, 1).', R('linear-maps', 'example', 'Study this in more detail: where î and ĵ land under the 90° rotation.')),
   wr([1, 3], 'used the transpose', 'Multiplying by Rᵀ (rows as columns) gives (1, −3) or similar mix-ups; use columns (0,1) and (−1,0).', R('linear-maps', 'formal', 'Study this in more detail: images of basis vectors are the columns.'))],
  {'feedback': 'Use the column picture: 3·(first column) + 1·(second column).', 'review': R('linear-maps', 'example', 'Study this in more detail: the worked example computes R(2,1).')}, tol=1e-6)
