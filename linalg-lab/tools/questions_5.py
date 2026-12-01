# ---------------- gram-schmidt ----------------
mc('gram-schmidt', 'q1', 'conceptual', 'Q is a square matrix with orthonormal columns. What is Q⁻¹?', [
  ok('Qᵀ', 'QᵀQ = I because each entry is a dot product of two orthonormal columns (1 on the diagonal, 0 elsewhere).'),
  no('Q', 'Q⁻¹ = Q only when Q is its own undo (e.g. a reflection); a 30° rotation is not.', 'Thinking every orthogonal matrix undoes itself. If true, rotating twice by 30° would bring you back to the start.', R('gram-schmidt', 'formal', 'Study this in more detail: QᵀQ = I.')),
  no('It has no inverse', 'Orthonormal columns are independent, so Q is invertible.', 'Missing that orthonormal implies independent. If true, a rotation could not be undone.', R('basis', 'formal', 'Study this in more detail: independent columns and invertibility.')),
  no('−Q', 'Q·(−Q) = −Q², which is not I in general.', 'Treating “inverse” as “negative”. If true, the identity matrix would have inverse −I.', R('inverse', 'formal', 'Study this in more detail: A⁻¹A = I.')),
])
mc('gram-schmidt', 'q2', 'conceptual', 'In Gram–Schmidt, what does w₂ = v₂ − (q₁ᵀv₂)q₁ remove from v₂?', [
  ok('Its component along q₁ (its projection onto q₁)', 'What remains is perpendicular to q₁, ready to be normalised into q₂.'),
  no('Its length', 'Normalising (dividing by ‖w₂‖) handles length afterwards; subtraction removes a direction.', 'Confusing subtraction of a projection with normalisation. If true, w₂ would always be a unit vector already.', R('gram-schmidt', 'example', 'Study this in more detail: ‖w₂‖ = 0.8 before normalising.')),
  no('Its component perpendicular to q₁', 'That is exactly the part we keep.', 'Reversing projection and error. If true, w₂ would be parallel to q₁ and the new basis would be dependent.', R('projection', 'intuition', 'Study this in more detail: p (along) versus e (perpendicular).')),
  no('Nothing — it just renames v₂', 'The subtraction changes v₂ unless v₂ is already perpendicular to q₁.', 'Missing the projection step. If true, Q would not have orthonormal columns.', R('gram-schmidt', 'intuition', 'Study this in more detail: step through the animation.')),
])
num('gram-schmidt', 'n1', 'Apply Gram–Schmidt to v₁ = (3, 4), v₂ = (1, 0). Enter q₂ (two numbers).', [0.8, -0.6], 'q₁ = (0.6, 0.8); w₂ = (1,0) − 0.6·(0.6,0.8) = (0.64, −0.48); ‖w₂‖ = 0.8, so q₂ = (0.8, −0.6).', "v1=np.array([3,4.]);v2=np.array([1,0.]);q1=v1/5;w=v2-(q1@v2)*q1;ans=w/np.linalg.norm(w)",
  [wr([0.64, -0.48], 'forgot to normalise', 'That is w₂. Divide by ‖w₂‖ = 0.8 to get a unit vector.', R('gram-schmidt', 'example', 'Study this in more detail: q₂ = w₂/‖w₂‖.')),
   wr([-0.8, 0.6], 'sign flipped', 'That is −q₂: also unit and perpendicular, but Gram–Schmidt keeps the direction of w₂.', R('gram-schmidt', 'formal', 'Study this in more detail: qₖ = wₖ/‖wₖ‖ (positive scaling).'))],
  {'feedback': 'Normalise v₁, subtract the projection of v₂ onto q₁, then normalise the result.', 'review': R('gram-schmidt', 'example', 'Study this in more detail: the worked example uses these vectors.')}, tol=1e-6)

# ---------------- change-basis ----------------
mc('change-basis', 'q1', 'conceptual', 'If B’s columns are a basis, what does B⁻¹AB represent?', [
  ok('The same linear map as A, written in the coordinates of the new basis', 'Convert new coordinates to standard (B), apply A, convert back (B⁻¹).'),
  no('A different linear map', 'The map is the same; only the coordinates describing it change.', 'Thinking a change of description changes the action. If true, the determinant and trace would change, but they are the same for similar matrices.', R('change-basis', 'formal', 'Study this in more detail: similar matrices share det, rank, trace.')),
  no('The matrix A applied twice', 'B is not A; B⁻¹AB is a conversion sandwich around one application of A.', 'Misreading the product. If true, B⁻¹AB would equal A² for any B.', R('change-basis', 'intuition', 'Study this in more detail: the three-step sandwich.')),
  no('A transposed', 'Transposing swaps rows and columns; changing basis is a different operation.', 'Confusing similarity with transpose. If true, every square matrix would be similar to its transpose by the same B.', R('matmul', 'formal', 'Study this in more detail: the transpose.')),
])
mc('change-basis', 'q2', 'computational', 'What is the trace of [[3, 1], [0, 2]]?', [
  ok('5', 'The trace adds the diagonal entries: 3 + 2.'),
  no('6', '6 = 3·2 is the determinant (the product of the diagonal for a triangular matrix), not the trace.', 'Mixing trace and determinant. If true, the trace of [[2,0],[0,3]] would be 6 too, but it is 5.', R('change-basis', 'formal', 'Study this in more detail: tr A = Σ Aᵢᵢ.')),
  no('It is only defined for diagonal matrices', 'The trace is defined for every square matrix; it simply adds the diagonal entries and ignores the rest.', 'Thinking off-diagonal entries must be zero. If true, the statement “similar matrices have the same trace” would make no sense for A versus its diagonal form.', R('change-basis', 'formal', 'Study this in more detail: the definition of trace for any square matrix.')),
  no('1', '3 − 2 subtracts the diagonal entries; the trace adds them.', 'Subtracting instead of adding. If true, swapping the order of the basis vectors would flip the sign of the trace.', R('change-basis', 'example', 'Study this in more detail: the diagonal [A]_B in the worked example.')),
], verify="assert np.trace([[3,1],[0,2]])==5")
num('change-basis', 'n1', 'With B = [[1, 1], [0, −1]] (columns (1, 0) and (1, −1)), compute B⁻¹AB for A = [[3, 1], [0, 2]]. Enter the four entries row by row.', [3, 0, 0, 2], 'A b₁ = 3b₁ and A b₂ = 2b₂, so in this basis A just stretches: [[3, 0], [0, 2]].', "B=np.array([[1,1],[0,-1.]]);A=np.array([[3,1],[0,2.]]);ans=(np.linalg.inv(B)@A@B).ravel()",
  [wr([3, 1, 0, 2], 'returned A unchanged', 'That is A in the standard basis. In the new basis the off-diagonal entry disappears.', R('change-basis', 'example', 'Study this in more detail: A b₂ = 2b₂.')),
   wr([3, 2, 0, -2], 'forgot B⁻¹ (computed AB)', 'AB gives the images A b₁, A b₂ in standard coordinates. Convert them back to the new basis with B⁻¹.', R('change-basis', 'formal', 'Study this in more detail: [A]_B = B⁻¹AB — all three factors.'))],
  {'feedback': 'Compute A b₁ and A b₂ and write each in terms of b₁ and b₂; those coordinates are the columns.', 'review': R('change-basis', 'example', 'Study this in more detail: the worked example.')}, tol=1e-6)
