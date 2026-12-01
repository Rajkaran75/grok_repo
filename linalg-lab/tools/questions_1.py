# ---------------- why ----------------
mc('why', 'q1', 'computational', 'A 28×28 grayscale image (like a handwritten digit) is how long a vector?', [
  ok('784', 'Each of the 28·28 = 784 pixels contributes one number, so the image is a vector in ℝ⁷⁸⁴.'),
  no('28', 'That is the length of one row of pixels, not the whole image.', 'Treating the image as a single row. If true, an image would only store one line of pixels and most of the picture would be lost.', R('why', 'example', 'Study this in more detail: how a 2×2 image becomes 4 numbers in the worked example.')),
  no('56', 'Adding 28 + 28 counts rows plus columns, not pixels.', 'Adding the side lengths instead of multiplying them. If true, a 1000×1000 photo would need only 2000 numbers — far too few to describe a million pixels.', R('why', 'intuition', 'Study this in more detail: “write the object down as a long list of numbers”.')),
  no('2352', '2352 = 28·28·3 is for a colour image with three channels; this image is grayscale.', 'Assuming every image has RGB channels. If true, a grayscale image would carry three identical copies of each pixel.', R('why', 'intuition', 'Study this in more detail: every stored number (one per pixel, or one per colour channel) becomes one entry.')),
], verify="assert 28*28==784")
mc('why', 'q2', 'conceptual', 'Cross-fading from image x₁ to image x₂ at time t (0 ≤ t ≤ 1) computes which expression?', [
  ok('(1 − t)·x₁ + t·x₂', 'A linear combination whose weights sum to 1: at t = 0 you see x₁, at t = 1 you see x₂, and in between a blend.'),
  no('x₁ · x₂ (entry-wise product)', 'Multiplying pixel values darkens wherever either image is dark; it never reproduces x₁ or x₂ at the ends.', 'Thinking “combine” means “multiply”. If true, fading from a photo to a black frame would erase the photo instantly at t = 0.', R('why', 'formal', 'Study this in more detail: the definition of a linear combination.')),
  no('x₁ + x₂', 'There is no t, so nothing changes over time, and the sum can exceed the brightest valid pixel value.', 'Ignoring the weights in a combination. If true, a cross-fade would be a single static, over-bright image.', R('why', 'intuition', 'Study this in more detail: weighted sums such as 0.7·x₁ + 0.3·x₂.')),
  no('t·x₁ + t·x₂', 'Both weights grow together, so at t = 0 the screen is black and at t = 1 it is the over-bright sum — x₁ is never shown alone.', 'Using the same weight for both images. If true, the start and end frames would not be the two original images.', R('why', 'example', 'Study this in more detail: the averaging example with weights ½ and ½.')),
])
num('why', 'n1', 'Average the two 1×3 “images” x₁ = (200, 100, 0) and x₂ = (0, 100, 200). Enter the result as three numbers separated by commas.',
  [100, 100, 100], 'Entry by entry: (200+0)/2, (100+100)/2, (0+200)/2.', "ans=0.5*np.array([200,100,0])+0.5*np.array([0,100,200])",
  [wr([200, 200, 200], 'forgot to halve', 'You added the images but did not multiply by ½: that is x₁ + x₂, which can exceed the valid pixel range.', R('why', 'example', 'Study this in more detail: the ½X₁ + ½X₂ worked example.')),
   wr([0, 10000, 0], 'multiplied', 'You multiplied entries; averaging adds them and halves.', R('why', 'formal', 'Study this in more detail: (a·x + b·y)ᵢ = a·xᵢ + b·yᵢ.'))],
  {'feedback': 'Not the average. Compute (x₁ᵢ + x₂ᵢ)/2 for each of the three positions separately.', 'review': R('why', 'example', 'Study this in more detail: the worked example.')}, tol=1e-6)

# ---------------- vectors ----------------
mc('vectors', 'q1', 'computational', 'If u = (2, 1) and v = (−1, 2), what is u + v?', [
  ok('(1, 3)', 'Add matching entries: (2 + (−1), 1 + 2) = (1, 3).'),
  no('(3, −1)', 'This is u − v, not u + v.', 'Confusing addition with subtraction. If true, u + v and u − v would be the same vector, so walking along v and walking back along v would land in the same place.', R('vectors', 'example', 'Study this in more detail: u + v and u − v computed side by side.')),
  no('(−2, 2)', 'These are the entry-wise products (2·(−1), 1·2), not the sum.', 'Thinking vector addition multiplies entries. If true, adding the zero vector would wipe out every vector instead of leaving it unchanged.', R('vectors', 'formal', 'Study this in more detail: (u + v)ᵢ = uᵢ + vᵢ.')),
  no('(1, 1)', 'The first entry is right but 1 + 2 = 3, not 1.', 'Adding only some entries. If true, sums of vectors would depend on which coordinate you looked at first.', R('vectors', 'intuition', 'Study this in more detail: tip-to-tail addition in the playground.')),
], verify="assert np.allclose(np.array([2,1])+np.array([-1,2]),[1,3])")
mc('vectors', 'q2', 'conceptual', 'What does multiplying a vector by −2 do geometrically?', [
  ok('Doubles its length and reverses its direction', 'The length is multiplied by |−2| = 2 and the negative sign flips the arrow to point the opposite way.'),
  no('Rotates it by 90°', 'Scaling never changes the line an arrow lies on; it only stretches or flips along it.', 'Mixing up scaling and rotation. If true, multiplying (1, 0) by a number could produce (0, 1), which no single number times (1, 0) can.', R('vectors', 'intuition', 'Study this in more detail: scaling stretches and flips along the same line.')),
  no('Halves its length', 'Halving would be multiplying by ½ (or −½); |−2| = 2 doubles the length.', 'Reading −2 as “divide by 2”. If true, repeated scaling by −2 would shrink vectors toward zero instead of growing them.', R('vectors', 'formal', 'Study this in more detail: (c·u)ᵢ = c·uᵢ and ‖c·u‖ = |c|·‖u‖.')),
  no('Keeps the direction and doubles the length', 'That is multiplying by +2; the minus sign reverses the direction.', 'Ignoring the sign of the scalar. If true, u and −u would point the same way and u + (−u) could not be 0.', R('vectors', 'intuition', 'Study this in more detail: move the scalar slider to a negative value.')),
])
num('vectors', 'n1', 'Compute the length ‖u‖ of u = (6, 8).', [10], '√(6² + 8²) = √100 = 10.', "ans=np.linalg.norm([6,8])",
  [wr([14], 'added entries', 'You added 6 + 8. Length uses Pythagoras: square, add, square-root.', R('vectors', 'formal', 'Study this in more detail: the norm formula.')),
   wr([100], 'forgot the square root', '100 is ‖u‖²; take the square root to get the length.', R('vectors', 'example', 'Study this in more detail: ‖(3,4)‖ = 5 in the worked example.'))],
  {'feedback': 'Use ‖u‖ = √(u₁² + u₂²) with u₁ = 6 and u₂ = 8.', 'review': R('vectors', 'formal', 'Study this in more detail: the definition of the norm.')}, tol=1e-6)

# ---------------- dot ----------------
mc('dot', 'q1', 'computational', '(1, 2, 3) · (4, −5, 6) = ?', [
  ok('12', '1·4 + 2·(−5) + 3·6 = 4 − 10 + 18 = 12.'),
  no('32', '32 is what you get if you ignore the minus sign: 4 + 10 + 18.', 'Dropping signs of entries. If true, every dot product would be non-negative, so no two vectors could ever point in opposing directions.', R('dot', 'example', 'Study this in more detail: the same computation in the worked example.')),
  no('(4, −10, 18)', 'That is the entry-wise product; the dot product then adds those entries to give one number.', 'Thinking the dot product returns a vector. If true, you could not compare it with 0 to test whether two vectors are perpendicular.', R('dot', 'formal', 'Study this in more detail: a·b = Σ aᵢbᵢ is a single number.')),
  no('0', 'Zero would mean the vectors are orthogonal; here the products do not cancel (4 − 10 + 18 = 12).', 'Assuming vectors with mixed signs are perpendicular. If true, (1, −1) and (2, −1) would be at right angles, but their dot product is 3.', R('dot', 'intuition', 'Study this in more detail: positive, zero and negative dot products in the playground.')),
], verify="assert np.dot([1,2,3],[4,-5,6])==12")
mc('dot', 'q2', 'conceptual', 'Two embeddings have cosine similarity −1. What does this say?', [
  ok('They point in exactly opposite directions', 'cos θ = −1 means θ = 180°: one vector is a negative multiple of the other.'),
  no('They are unrelated (perpendicular)', 'Perpendicular vectors have cosine 0, not −1.', 'Treating −1 as “no relation”. If true, cosine similarity could not distinguish “opposite” from “unrelated”, and a search engine would rank antonym-like matches as neutral.', R('dot', 'intuition', 'Study this in more detail: drag b to point opposite a and watch cos θ.')),
  no('One of them must be the zero vector', 'The cosine is undefined for a zero vector (you would divide by ‖0‖ = 0), so −1 implies both are non-zero.', 'Confusing a negative score with zero length. If true, the formula a·b/(‖a‖‖b‖) would divide by zero for every −1 result.', R('dot', 'formal', 'Study this in more detail: cos θ = a·b / (‖a‖‖b‖).')),
  no('They have different lengths', 'Cosine similarity ignores length entirely; (1, 0) and (−5, 0) also have cosine −1.', 'Thinking cosine measures size. If true, doubling a document vector would change how similar it is to a query, but scaling cancels in the formula.', R('dot', 'intuition', 'Study this in more detail: doubling b changes a·b but not cos θ.')),
])
num('dot', 'n1', 'Project b = (2, 4) onto the direction of a = (1, 0). Enter the projected vector (two numbers).', [2, 0],
  'a·b/(a·a) = 2/1 = 2, so the projection is 2·(1, 0) = (2, 0) — the shadow of b on the x-axis.', "a=np.array([1,0.]);b=np.array([2,4.]);ans=(a@b)/(a@a)*a",
  [wr([0, 4], 'projected onto the other axis', 'You kept the component perpendicular to a. The projection keeps the part along a = (1, 0).', R('dot', 'formal', 'Study this in more detail: the projection formula (aᵀb / aᵀa)·a.')),
   wr([2], 'gave a number, not a vector', '2 is the scalar coefficient aᵀb/aᵀa; multiply it by a to get the projected vector.', R('dot', 'formal', 'Study this in more detail: the projection is a vector along a.'))],
  {'feedback': 'Compute the coefficient (a·b)/(a·a), then multiply the vector a by it.', 'review': R('dot', 'intuition', 'Study this in more detail: the green shadow in the playground.')}, tol=1e-6)
