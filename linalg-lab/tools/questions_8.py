# ---------------- gradients ----------------
mc('gradients', 'q1', 'conceptual', 'g maps ℝ³ → ℝ⁵. What is the shape of its Jacobian?', [
  ok('5 × 3', 'One row per output (5), one column per input (3): Jδ maps a small input change in ℝ³ to an output change in ℝ⁵.'),
  no('3 × 5', 'That is the transpose; it would map ℝ⁵ → ℝ³, the wrong direction for a forward change.', 'Putting inputs on the rows. If true, J·δ with δ ∈ ℝ³ would not be defined.', R('gradients', 'formal', 'Study this in more detail: (J_g)ᵢⱼ = ∂gᵢ/∂xⱼ.')),
  no('5 × 5', 'The Jacobian connects inputs to outputs, so it needs both sizes.', 'Using only the output size. If true, the chain rule J_g J_f would not account for the input dimension.', R('gradients', 'intuition', 'Study this in more detail: the shape diagram in the playground.')),
  no('A vector of length 5', 'A vector is the special case with a single input; with 3 inputs you need 3 columns.', 'Treating the Jacobian like a gradient. If true, the derivative would ignore two of the three input directions.', R('gradients', 'formal', 'Study this in more detail: gradient (one output) versus Jacobian.')),
])
mc('gradients', 'q2', 'conceptual', 'For a scalar loss L(f(x)) with f: ℝⁿ → ℝᵐ, which is the gradient with respect to x?', [
  ok('J_fᵀ ∇L (n-vector)', 'The chain rule gives J_L J_f (1×m times m×n = 1×n); transposing gives the n-vector J_fᵀ∇L.'),
  no('J_f ∇L', 'Shapes: (m×n)(m) does not multiply unless m = n.', 'Forgetting the transpose. If true, passing a gradient back through any map with m ≠ n would fail on shapes.', R('gradients', 'intuition', 'Study this in more detail: set m = 1 and watch the transposes.')),
  no('∇L · J_f entry by entry', 'There is no entry-wise product here; the chain rule is a matrix product.', 'Treating derivatives entry-wise. If true, mixing between variables (off-diagonal Jacobian entries) would be ignored.', R('gradients', 'formal', 'Study this in more detail: the chain rule J_{g∘f} = J_g J_f.')),
  no('∇L alone', '∇L is with respect to f(x) (an m-vector); you must still pass back through f.', 'Stopping the chain early. If true, the gradient would have the wrong length m instead of n.', R('gradients', 'example', 'Study this in more detail: the Jacobian example at (1, 2).')),
])
num('gradients', 'n1', 'f(x₁, x₂) = x₁² + 3x₁x₂. Enter ∇f at (1, 2).', [8, 3], '∂f/∂x₁ = 2x₁ + 3x₂ = 8, ∂f/∂x₂ = 3x₁ = 3.', "f=lambda x:x[0]**2+3*x[0]*x[1];x=np.array([1,2.]);h=1e-6;ans=np.array([(f(x+h*e)-f(x-h*e))/(2*h) for e in np.eye(2)])",
  [wr([3, 8], 'swapped partials', 'Order the partial derivatives by variable: ∂/∂x₁ first.', R('gradients', 'example', 'Study this in more detail: ∇f = (2x₁ + 3x₂, 3x₁).')),
   wr([2, 3], 'forgot the x₂ term in ∂f/∂x₁', '∂(3x₁x₂)/∂x₁ = 3x₂ = 6 must be added to 2x₁ = 2.', R('gradients', 'formal', 'Study this in more detail: partial derivatives treat other variables as constants.'))],
  {'feedback': 'Differentiate with respect to x₁ (treating x₂ as constant), then x₂, and evaluate at (1, 2).', 'review': R('gradients', 'example', 'Study this in more detail: the worked example.')}, tol=1e-3)

# ---------------- calculus ----------------
mc('calculus', 'q1', 'conceptual', 'Gradient descent on f(x) = ½xᵀAx − bᵀx (A symmetric positive definite) diverges. What is the likely cause?', [
  ok('The learning rate η exceeds 2/λ_max', 'The error is multiplied by (I − ηA) each step; it shrinks only if |1 − ηλ| < 1 for every eigenvalue.'),
  no('The learning rate is too small', 'A tiny η makes progress slow, but it does not diverge.', 'Thinking small steps can overshoot. If true, every optimiser would explode when you lower η.', R('calculus', 'intuition', 'Study this in more detail: raise η past 2/λ_max in the playground.')),
  no('The minimum does not exist', 'For positive definite A the unique minimum x* = A⁻¹b always exists.', 'Blaming the problem rather than the step size. If true, positive definite bowls would have no bottom.', R('spd', 'formal', 'Study this in more detail: positive definite means a bowl.')),
  no('The starting point was too far away', 'For a quadratic, convergence depends on η and A, not on x₀.', 'Thinking the start decides convergence. If true, moving x₀ closer would fix divergence; the error factor (I − ηA) is the same everywhere.', R('calculus', 'formal', 'Study this in more detail: xₖ₊₁ − x* = (I − ηA)(xₖ − x*).')),
])
mc('calculus', 'q2', 'computational', 'What is ∇‖Ax − b‖²?', [
  ok('2Aᵀ(Ax − b)', 'Chain rule: the gradient of ‖r‖² is 2r, passed back through r = Ax − b by Aᵀ.'),
  no('2A(Ax − b)', 'Shapes: A is m×n and (Ax − b) is in ℝᵐ; you need Aᵀ to get back to ℝⁿ.', 'Forgetting the transpose in the chain rule. If true, the gradient would not have the shape of x.', R('gradients', 'formal', 'Study this in more detail: J_fᵀ∇L.')),
  no('2(Ax − b)', 'This is the gradient with respect to the residual, not with respect to x.', 'Stopping the chain rule early. If true, setting it to 0 would demand a perfect fit Ax = b.', R('calculus', 'formal', 'Study this in more detail: useful gradients.')),
  no('AᵀA', 'AᵀA (times 2) is the Hessian — the second derivative — not the gradient.', 'Confusing first and second derivatives. If true, the gradient would not depend on x or b.', R('gradients', 'formal', 'Study this in more detail: the Hessian.')),
], verify="rng=np.random.default_rng(0);A=rng.normal(size=(4,2));b=rng.normal(size=4);x=rng.normal(size=2);f=lambda x:np.sum((A@x-b)**2);h=1e-6;g=np.array([(f(x+h*e)-f(x-h*e))/(2*h) for e in np.eye(2)]);assert np.allclose(g,2*A.T@(A@x-b),atol=1e-5)")
num('calculus', 'n1', 'A = [[2, 0], [0, 1]], b = (2, 1), start x₀ = (0, 0), η = 0.5. Enter x₁ = x₀ − η(Ax₀ − b).', [1, 0.5], 'Ax₀ − b = (−2, −1); x₁ = (0, 0) − 0.5·(−2, −1) = (1, 0.5).', "A=np.array([[2,0],[0,1.]]);b=np.array([2,1.]);x=np.zeros(2);ans=x-0.5*(A@x-b)",
  [wr([-1, -0.5], 'sign error (went uphill)', 'Gradient descent subtracts the gradient: x − η∇f. Adding it moves uphill.', R('calculus', 'formal', 'Study this in more detail: xₖ₊₁ = xₖ − η∇f(xₖ).')),
   wr([2, 1], 'forgot η', 'You stepped by the full gradient; multiply by η = 0.5.', R('calculus', 'example', 'Study this in more detail: the worked example’s first step.'))],
  {'feedback': 'Compute the gradient Ax₀ − b, multiply by η, and subtract from x₀.', 'review': R('calculus', 'example', 'Study this in more detail: the worked example.')}, tol=1e-6)

# ---------------- ml-regression ----------------
mc('ml-regression', 'q1', 'conceptual', 'A degree-12 polynomial fits 15 noisy training points almost perfectly but predicts new points badly. This is…', [
  ok('overfitting', 'The model memorises noise; ridge or a lower degree trades a little training error for much better generalisation.'),
  no('underfitting', 'Underfitting means high training error; here training error is tiny.', 'Reversing the two failure modes. If true, adding more polynomial terms would help.', R('ml-regression', 'formal', 'Study this in more detail: the definition of overfitting.')),
  no('a numerical bug', 'It is a modelling issue: exact arithmetic would show the same behaviour.', 'Blaming floating point. If true, using float128 would fix the predictions.', R('ml-regression', 'intuition', 'Study this in more detail: press New noisy data.')),
  no('proof that the data are linear', 'A wiggly degree-12 fit says nothing about linearity.', 'Reading a good fit as a true model. If true, any dataset would be “proved” to follow whatever curve fits it.', R('ml-regression', 'motivation', 'Study this in more detail: why generalisation matters.')),
])
mc('ml-regression', 'q2', 'computational', 'With one feature X = (1, 2)ᵀ, y = (2, 4) and ridge λ = 1, what is θ̂?', [
  ok('10/6 ≈ 1.667', 'θ̂ = Xᵀy/(XᵀX + λ) = 10/(5 + 1).'),
  no('2', '2 = 10/5 is the unregularised least-squares answer (λ = 0).', 'Ignoring the penalty. If true, λ would have no effect on the coefficient.', R('ml-regression', 'example', 'Study this in more detail: the ridge worked example.')),
  no('10/4 = 2.5', 'Ridge adds λ to XᵀX; it does not subtract.', 'Subtracting the penalty. If true, larger λ would inflate the coefficients.', R('least-squares', 'formal', 'Study this in more detail: (AᵀA + λI)x̂ = Aᵀb.')),
  no('10/1 = 10', 'This keeps only λ in the denominator and drops XᵀX = 5 entirely.', 'Treating λ as the whole denominator. If true, θ̂ would not depend on the scale of X.', R('ml-regression', 'formal', 'Study this in more detail: θ̂_λ = (XᵀX + λI)⁻¹Xᵀy.')),
], verify="X=np.array([[1],[2.]]);y=np.array([2,4.]);t=np.linalg.solve(X.T@X+np.eye(1),X.T@y);assert abs(t[0]-10/6)<1e-9")
num('ml-regression', 'n1', 'Design matrix X has 200 rows (examples) and 7 columns (features). What is the shape of XᵀX? Enter rows, columns.', [7, 7], 'XᵀX is (7×200)(200×7) = 7×7: one entry per pair of features.', "ans=(np.ones((200,7)).T@np.ones((200,7))).shape",
  [wr([200, 200], 'computed XXᵀ', 'XXᵀ is 200×200 (example by example). The normal equations use XᵀX.', R('ml-regression', 'formal', 'Study this in more detail: θ̂ = (XᵀX)⁻¹Xᵀy.')),
   wr([200, 7], 'kept the shape of X', 'Multiplying by Xᵀ removes the example dimension.', R('matmul', 'formal', 'Study this in more detail: (m×n)(n×p) = m×p.'))],
  {'feedback': 'Xᵀ is 7×200; multiply by X (200×7) and keep the outer sizes.', 'review': R('matmul', 'formal', 'Study this in more detail: matrix product shapes.')}, tol=1e-9)

# ---------------- batches ----------------
mc('batches', 'q1', 'computational', 'X has shape (32, 10), W has shape (10, 4), b has shape (4,). What is the shape of X @ W + b?', [
  ok('(32, 4)', 'X @ W is (32, 4); b broadcasts across the 32 rows.'),
  no('(10, 4)', 'The batch dimension 32 survives; the feature dimension 10 is summed away.', 'Dropping the batch dimension. If true, the output would no longer have one row per example.', R('batches', 'formal', 'Study this in more detail: XW + 1bᵀ.')),
  no('Error: shapes (32, 4) and (4,) do not match', 'Broadcasting aligns from the right: 4 matches 4, and the missing dimension is stretched.', 'Not knowing broadcasting. If true, adding a bias to a batch would need an explicit loop.', R('batches', 'intuition', 'Study this in more detail: b keeps shape (k,) and is stretched.')),
  no('(32, 10)', 'Multiplying by W maps 10 features to 4 units.', 'Thinking W preserves the feature count. If true, a layer could never change the width of the network.', R('matmul', 'formal', 'Study this in more detail: (m×n)(n×p) = m×p.')),
], verify="assert (np.ones((32,10))@np.ones((10,4))+np.ones(4)).shape==(32,4)")
mc('batches', 'q2', 'conceptual', 'Why subtract max(z) before computing softmax(z)?', [
  ok('To avoid overflow in exp; the result is unchanged because the shift cancels in the ratio', 'e^{z−c}/Σe^{z−c} = e^z/Σe^z, but e^1000 overflows while e^0 does not.'),
  no('To make the outputs sum to 1', 'Softmax outputs already sum to 1; the shift is for numerical safety.', 'Thinking the shift normalises. If true, softmax without it would produce invalid probabilities, even for small inputs.', R('batches', 'formal', 'Study this in more detail: the softmax definition.')),
  no('To make the largest output 0', 'The largest input becomes 0 before exp; its output is still the largest probability.', 'Confusing inputs and outputs. If true, the most likely class would get probability 0.', R('batches', 'example', 'Study this in more detail: the softmax fix-the-shape cell.')),
  no('It changes the answer slightly but is faster', 'The answer is mathematically identical; only overflow is avoided.', 'Believing stability tricks change the model. If true, every framework would give different predictions.', R('numerics', 'formal', 'Study this in more detail: floating-point limits.')),
])
num('batches', 'n1', 'NumPy: what is the shape of np.ones((3, 1)) + np.ones((4,))? Enter rows, columns.', [3, 4], 'Align from the right: (3, 1) and (1, 4) → (3, 4); each size-1 dimension stretches.', "ans=(np.ones((3,1))+np.ones((4,))).shape",
  [wr([3, 1], 'ignored broadcasting', 'The size-1 column stretches to 4.', R('batches', 'formal', 'Study this in more detail: broadcasting rules.')),
   wr([4, 3], 'transposed', 'Shapes are aligned from the right, so the 4 lands in the last (column) position.', R('batches', 'intuition', 'Study this in more detail: run the broadcasting cell.'))],
  {'feedback': 'Pad the shorter shape on the left with 1s, then stretch every size-1 dimension to match.', 'review': R('batches', 'formal', 'Study this in more detail: broadcasting rules.')}, tol=1e-9)

# ---------------- ml-nn ----------------
mc('ml-nn', 'q1', 'conceptual', 'Why does a network of stacked linear layers with no activation functions gain no expressive power?', [
  ok('Because W₂(W₁x + b₁) + b₂ = (W₂W₁)x + (W₂b₁ + b₂) is a single affine map', 'Composition of affine maps is affine; the nonlinearity is what lets the network bend space.'),
  no('Because there are too few parameters', 'Parameter count is irrelevant; even huge stacks collapse to one matrix.', 'Thinking width/depth alone adds power. If true, a 100-layer linear network could fit a circle boundary.', R('ml-nn', 'intuition', 'Study this in more detail: “two stacked linear layers” in the playground.')),
  no('Because matrix multiplication is not associative', 'It is associative — that is exactly why the stack collapses.', 'Misremembering associativity. If true, W₂(W₁x) and (W₂W₁)x could differ.', R('matmul', 'formal', 'Study this in more detail: (AB)x = A(Bx).')),
  no('It does gain power with enough layers', 'Without activations, depth adds no new functions.', 'Assuming depth always helps. If true, the folded-grid demo would work with “none” selected.', R('ml-nn', 'formal', 'Study this in more detail: without activations the composition is one affine map.')),
])
mc('ml-nn', 'q2', 'computational', 'Layer z = Wx + b with W of shape (3, 5). What is the shape of ∂L/∂W?', [
  ok('(3, 5) — same as W', '∂L/∂W = (∂L/∂z) xᵀ is (3×1)(1×5) = 3×5, so every weight gets a gradient.'),
  no('(5, 3)', 'Gradients must match the parameter’s shape so you can subtract η·∂L/∂W.', 'Transposing the gradient. If true, the update W − η∂L/∂W would not type-check.', R('ml-nn', 'formal', 'Study this in more detail: ∂L/∂W = (∂L/∂z)xᵀ.')),
  no('(3,)', 'That is the shape of ∂L/∂z (and of ∂L/∂b).', 'Confusing the bias gradient with the weight gradient. If true, all weights in a row would get the same update.', R('gradients', 'formal', 'Study this in more detail: the chain rule through z.')),
  no('(5,)', 'That is the shape of x and ∂L/∂x.', 'Confusing input gradient with weight gradient. If true, there would be only 5 numbers to update 15 weights.', R('ml-nn', 'example', 'Study this in more detail: the one-input worked example.')),
], verify="g=np.ones((3,1))@np.ones((1,5));assert g.shape==(3,5)")
num('ml-nn', 'n1', 'x = (1, −2), W = [[1, 1], [2, −1]], b = (0.5, −1). Enter h = ReLU(Wx + b).', [0, 3], 'Wx + b = (1 − 2 + 0.5, 2 + 2 − 1) = (−0.5, 3); ReLU zeros the negative entry.', "x=np.array([1,-2.]);W=np.array([[1,1],[2,-1.]]);b=np.array([0.5,-1]);ans=np.maximum(W@x+b,0)",
  [wr([-0.5, 3], 'forgot ReLU', 'That is the pre-activation z; ReLU replaces negatives with 0.', R('ml-nn', 'example', 'Study this in more detail: the worked example.')),
   wr([0.5, 3], 'took the absolute value', 'ReLU is max(z, 0): negative entries become 0, they do not flip sign like |z|.', R('linear-maps', 'intuition', 'Study this in more detail: ReLU in the linearity tester.')),
   wr([0, 2], 'used Wᵀ', 'With Wᵀ you get z = (1 − 4 + 0.5, 1 + 2 − 1) = (−2.5, 2). Wx uses the rows of W: row 1 · x = 1 − 2 = −1.', R('matmul', 'formal', 'Study this in more detail: matrix–vector products use rows of W.'))],
  {'feedback': 'Compute z = Wx + b entry by entry, then apply max(z, 0).', 'review': R('ml-nn', 'example', 'Study this in more detail: the worked example.')}, tol=1e-6)

# ---------------- ml-attention ----------------
mc('ml-attention', 'q1', 'conceptual', 'Why divide QKᵀ by √d before the softmax?', [
  ok('Dot products of d-dimensional vectors grow like √d, which would make the softmax too peaked', 'Scaling keeps scores in a range where softmax gives useful, non-saturated weights and gradients.'),
  no('To make each row sum to 1', 'The softmax does that; the √d only rescales scores.', 'Confusing scaling with normalisation. If true, the softmax would be unnecessary.', R('batches', 'formal', 'Study this in more detail: softmax.')),
  no('Because Q and K are unit vectors', 'They are not normalised in general — that is why the scale grows with d.', 'Assuming normalised embeddings. If true, dot products would be cosines bounded by 1 and no scaling would be needed.', R('dot', 'formal', 'Study this in more detail: a·b versus cos θ.')),
  no('To reduce memory use', 'Division does not change memory; QKᵀ is still T×T.', 'Treating a numerical-range fix as an efficiency trick. If true, larger d would need less memory.', R('ml-attention', 'formal', 'Study this in more detail: scaled dot-product attention.')),
])
mc('ml-attention', 'q2', 'computational', 'With T = 6 tokens and d = 16, what is the shape of the attention matrix softmax(QKᵀ/√d)?', [
  ok('6 × 6', 'One row per query token, one column per key token: (6×16)(16×6).'),
  no('16 × 16', 'That would be QᵀK, comparing feature dimensions rather than tokens.', 'Transposing the wrong factor. If true, attention weights would be between features, not between tokens.', R('ml-attention', 'formal', 'Study this in more detail: QKᵀ.')),
  no('6 × 16', 'That is the shape of Q, K, V (and the output), not the attention weights.', 'Confusing the weights with the output. If true, each token would have 16 weights instead of one per other token.', R('ml-attention', 'intuition', 'Study this in more detail: the attention heatmap.')),
  no('6', 'Each token gets a whole row of weights, one per token.', 'Thinking each token gets a single score. If true, attention could not mix information from several tokens.', R('ml-attention', 'example', 'Study this in more detail: row 1 softmax in the worked example.')),
], verify="assert (np.ones((6,16))@np.ones((16,6))).shape==(6,6)")
num('ml-attention', 'n1', 'Two tokens with Q = K = I (2×2), d = 2. Enter row 1 of softmax(QKᵀ/√2).', [0.670, 0.330], 'Scores (0.707, 0); softmax gives e^0.707/(e^0.707 + 1) ≈ 0.670 and 0.330.', "S=np.eye(2)/np.sqrt(2);e=np.exp(S[0]);ans=e/e.sum()",
  [wr([0.731, 0.269], 'forgot to scale by √d', 'Without dividing by √2 the scores are (1, 0), giving (0.731, 0.269).', R('ml-attention', 'formal', 'Study this in more detail: the division by √d before the softmax.')),
   wr([0.707, 0], 'skipped the softmax', 'These are the scaled scores; apply softmax so the row sums to 1.', R('batches', 'formal', 'Study this in more detail: the softmax definition.'))],
  {'feedback': 'Compute scores QKᵀ/√2, then apply softmax to row 1.', 'review': R('ml-attention', 'example', 'Study this in more detail: the worked example.')}, tol=2e-3)
