# ---------------- svd ----------------
mc('svd', 'q1', 'conceptual', 'A has singular values 5, 3, 1 (Frobenius norm √35). What is ‖A − A₁‖_F for the best rank-1 approximation A₁?', [
  ok('√10 ≈ 3.16', 'Eckart–Young: the error is the root-sum-square of the discarded singular values, √(3² + 1²) = √10.'),
  no('4', '3 + 1 adds the discarded singular values; the Frobenius error adds their squares and takes a square root.', 'Adding singular values directly. If true, errors would not follow Pythagoras, contradicting ‖A‖_F² = Σσᵢ².', R('svd', 'formal', 'Study this in more detail: ‖A − A_k‖_F = √(Σ_{i>k} σᵢ²).')),
  no('3', '3 = σ₂ is the spectral-norm (2-norm) error, not the Frobenius error.', 'Mixing the two norms. If true, ‖A − A₁‖_F and ‖A − A₁‖₂ would be equal, which happens only if one singular value is discarded.', R('svd', 'formal', 'Study this in more detail: ‖A − A_k‖₂ = σ_{k+1}.')),
  no('√25 = 5', '5 = σ₁ is what A₁ captures, not what it leaves out.', 'Reporting the kept part as the error. If true, keeping more would make the error grow.', R('svd', 'intuition', 'Study this in more detail: raise k in the image demo and watch the error fall.')),
], verify="import math;assert abs(math.sqrt(9+1)-3.1623)<1e-3")
mc('svd', 'q2', 'conceptual', 'How are the singular values of A related to AᵀA?', [
  ok('σᵢ² are the eigenvalues of AᵀA', 'AᵀA = VΣᵀΣVᵀ, a spectral decomposition with eigenvalues σᵢ².'),
  no('σᵢ are the eigenvalues of A', 'For non-symmetric or non-square A this fails; e.g. A = [[3,0],[4,5]] has eigenvalues 3, 5 but σ ≈ 6.71, 2.24.', 'Equating singular values with eigenvalues. If true, a 2×3 matrix (which has no eigenvalues) could not have singular values.', R('svd', 'example', 'Study this in more detail: the worked example A = [[3,0],[4,5]].')),
  no('σᵢ are the diagonal entries of A', 'Diagonal entries are basis-dependent; singular values are not.', 'Reading structure off the diagonal. If true, a rotation [[0,−1],[1,0]] would have singular values 0, but both are 1.', R('svd', 'formal', 'Study this in more detail: σᵢ² = eigenvalues of AᵀA.')),
  no('σᵢ = eigenvalues of AᵀA (no square)', 'AᵀA multiplies two copies of A, so its eigenvalues are squares.', 'Missing the square. If true, scaling A by 2 would scale AᵀA’s eigenvalues by 2, but it scales them by 4.', R('svd', 'example', 'Study this in more detail: σ₁ = √45 in the worked example.')),
])
num('svd', 'n1', 'Compute the singular values of A = [[3, 0], [4, 5]], larger first.', [45**0.5, 5**0.5], 'AᵀA = [[25, 20], [20, 25]] has eigenvalues 45 and 5, so σ = √45 ≈ 6.708 and √5 ≈ 2.236.', "ans=np.linalg.svd(np.array([[3,0],[4,5.]]),compute_uv=False)",
  [wr([45, 5], 'forgot the square root', '45 and 5 are the eigenvalues of AᵀA; singular values are their square roots.', R('svd', 'example', 'Study this in more detail: σᵢ = √(eigenvalues of AᵀA).')),
   wr([5, 3], 'gave the eigenvalues of A', 'A is triangular with eigenvalues 3 and 5, but singular values come from AᵀA.', R('svd', 'formal', 'Study this in more detail: singular values versus eigenvalues.'))],
  {'feedback': 'Form AᵀA, find its eigenvalues, and take square roots.', 'review': R('svd', 'example', 'Study this in more detail: the worked example uses this matrix.')}, tol=1e-3)

# ---------------- covariance ----------------
mc('covariance', 'q1', 'conceptual', 'Why must data be centred before computing XᵀX as a covariance?', [
  ok('Otherwise XᵀX measures spread around the origin, mixing in the mean, instead of spread around the mean', 'Centring subtracts μ so that XcᵀXc/(n−1) measures how features vary together around their averages.'),
  no('To make all values positive', 'Centring creates negative values (below the mean); positivity is not the goal.', 'Confusing centring with shifting to positive values. If true, centred data would have no negative entries.', R('covariance', 'formal', 'Study this in more detail: Xc = X − 1μᵀ.')),
  no('It does not matter — covariance is the same either way', 'Uncentred XᵀX changes when you shift the data; covariance does not.', 'Thinking a constant offset has no effect on XᵀX. If true, measuring temperature in Kelvin instead of Celsius would leave XᵀX unchanged.', R('covariance', 'intuition', 'Study this in more detail: toggle centring in the playground.')),
  no('To make the variances equal to 1', 'That is standardisation (also dividing by the standard deviation), a separate step.', 'Mixing centring with scaling. If true, every centred feature would have unit variance.', R('covariance', 'example', 'Study this in more detail: centred rows in the worked example.')),
])
mc('covariance', 'q2', 'conceptual', 'A covariance matrix has a negative off-diagonal entry Σ₁₂. What does that mean?', [
  ok('When feature 1 is above its mean, feature 2 tends to be below its mean', 'Negative covariance: the cloud tilts downward.'),
  no('Feature 1 has negative variance', 'Variances are on the diagonal and are never negative.', 'Reading an off-diagonal entry as a variance. If true, Σ could fail to be positive semidefinite.', R('covariance', 'formal', 'Study this in more detail: variances on the diagonal.')),
  no('The features are unrelated', 'Unrelated (uncorrelated) features have Σ₁₂ = 0.', 'Treating negative as “none”. If true, a downward-sloping cloud would look like a round blob.', R('covariance', 'intuition', 'Study this in more detail: drag points into a downward line.')),
  no('The data were not centred', 'Centring does not determine the sign; the relationship between features does.', 'Blaming preprocessing for a real pattern. If true, every negative covariance would disappear after centring.', R('covariance', 'formal', 'Study this in more detail: covariance after centring.')),
])
num('covariance', 'n1', 'Points (1, 2), (2, 4), (3, 6). Enter the sample covariance matrix (divide by n − 1) row by row.', [1, 2, 2, 4], 'Centred rows (−1,−2), (0,0), (1,2); XcᵀXc = [[2,4],[4,8]]; divide by 2.', "X=np.array([[1,2],[2,4],[3,6.]]);ans=np.cov(X.T).ravel()",
  [wr([2, 4, 4, 8], 'forgot to divide', 'That is XcᵀXc; divide by n − 1 = 2.', R('covariance', 'formal', 'Study this in more detail: Σ = XcᵀXc/(n − 1).')),
   wr([2/3, 4/3, 4/3, 8/3], 'divided by n', 'Dividing by n = 3 gives the population covariance; the sample covariance divides by n − 1 = 2.', R('covariance', 'formal', 'Study this in more detail: why n − 1.')),
   wr([14, 28, 28, 56], 'did not centre', 'XᵀX without centring mixes in the mean. Subtract (2, 4) first.', R('covariance', 'example', 'Study this in more detail: centring step.'))],
  {'feedback': 'Subtract the mean (2, 4) from each point, compute XcᵀXc, then divide by n − 1.', 'review': R('covariance', 'example', 'Study this in more detail: the worked example.')}, tol=1e-3)

# ---------------- pca ----------------
mc('pca', 'q1', 'conceptual', 'What is the first principal component of a centred data cloud?', [
  ok('The unit direction along which the projected data has maximum variance', 'It is the top eigenvector of the covariance matrix.'),
  no('The direction of the mean', 'After centring the mean is 0; PCA looks at spread, not location.', 'Confusing location with spread. If true, every centred dataset would have no first component.', R('pca', 'formal', 'Study this in more detail: q₁ maximises wᵀΣw.')),
  no('The feature with the largest values', 'Principal components are combinations of features, not single features.', 'Thinking PCA selects a column. If true, rotating the cloud would not change PC1, but the playground shows PC1 follows the rotation.', R('pca', 'intuition', 'Study this in more detail: rotate the cloud with the angle slider.')),
  no('The direction of minimum variance', 'That is the last component — useful for spotting near-constant combinations, not for compression.', 'Reversing the order. If true, projecting onto PC1 would throw away most of the information.', R('pca', 'formal', 'Study this in more detail: eigenvalues in descending order.')),
])
mc('pca', 'q2', 'computational', 'Covariance eigenvalues are 6, 3, 1. What fraction of the variance do the first two components explain?', [
  ok('90%', '(6 + 3)/(6 + 3 + 1) = 9/10.'),
  no('60%', '6/10 = 60% is the share of PC1 alone; PC2 adds another 30%.', 'Counting only one component. If true, adding PC2 would explain nothing extra.', R('pca', 'formal', 'Study this in more detail: λᵢ is the variance along qᵢ.')),
  no('67%', '2/3 counts components (2 of 3), not variance.', 'Equating number of components with variance explained. If true, every component would carry equal variance.', R('pca', 'intuition', 'Study this in more detail: the explained-variance readout.')),
  no('9', '9 is the variance captured, not the fraction; divide by the total 10.', 'Forgetting to normalise. If true, explained variance could exceed 100%.', R('pca', 'example', 'Study this in more detail: “explains 100% of the variance”.')),
], verify="assert abs(9/10-0.9)<1e-12")
num('pca', 'n1', 'Centred data (−2, −1), (0, 0), (2, 1). Enter the unit vector of PC1 with a positive first entry.', [2/5**0.5, 1/5**0.5], 'Σ = [[4,2],[2,1]] has eigenvalues 5 and 0; the top eigenvector is (2, 1)/√5 ≈ (0.894, 0.447).', "X=np.array([[-2,-1],[0,0],[2,1.]]);w,V=np.linalg.eigh(np.cov(X.T));v=V[:,-1];ans=v*np.sign(v[0])",
  [wr([2, 1], 'not normalised', 'Right direction; divide by √5 so it has length 1.', R('pca', 'example', 'Study this in more detail: PC1 = (2, 1)/√5.')),
   wr([-0.4472, 0.8944], 'gave the other eigenvector', 'That direction has variance 0 — it is the last component.', R('pca', 'formal', 'Study this in more detail: the largest eigenvalue gives PC1.'))],
  {'feedback': 'Compute Σ, find its top eigenvector, normalise, and choose the sign with a positive first entry.', 'review': R('pca', 'example', 'Study this in more detail: the worked example.')}, tol=1e-3)
