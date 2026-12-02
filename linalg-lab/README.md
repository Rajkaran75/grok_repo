# Linear Algebra Lab

An interactive, browser-only course that starts from one question, **“how do we do arithmetic on photos, sound and words?”**, and builds up the linear algebra you need for machine learning. It has 29 lessons, 37 interactive playgrounds, 66 runnable Python cells (NumPy, SciPy, scikit-learn and matplotlib run in the browser through Pyodide), 87 graded questions, a concept map and a Python sandbox.

Everything is static files. There is no backend, no build step and no account. Progress is saved in your browser's `localStorage`.

## Run it

```bash
git clone https://github.com/Rajkaran75/linalg-lab.git
cd linalg-lab
python3 -m http.server 8765
# open http://localhost:8765/
```

You can use any static file server. Opening `index.html` straight from disk also works, but the Research page needs a server because it fetches `RESEARCH.md`. The site uses relative paths, so it also runs from a sub-path such as GitHub Pages.

Python loads lazily from the jsDelivr CDN. It starts when a Python cell scrolls near the screen or when you press **Run**. The pinned versions are Pyodide **v314.0.8** (`js/python.js`, `PYODIDE_URL`) and KaTeX **0.19.1** (`index.html`). The first run downloads about 10 MB, and the browser caches it after that. Without a network, every playground, question and the concept map still work. Python cells show a clear message saying they cannot start.

## Course structure

Every lesson has the same eight sections, in the same order:

1. **Builds on.** Links to the lessons it depends on, and why you need this one next.
2. **Why this matters.** The motivation.
3. **Intuition & guided tour.** A playground plus a step-by-step checklist.
4. **Worked example.** Each one is verified with NumPy at build time.
5. **Formal statement.** Definitions and theorems.
6. **Try it in Python.** Predict-before-run demos and auto-checked exercises.
7. **Check your understanding.** Conceptual multiple-choice and computational numeric questions. Every wrong answer explains why it is wrong, what misconception it reveals and where to review.
8. **What this unlocks.** The next lessons, plus a clearly labelled “Looking ahead” box for forward references.

| # | Lesson | Playgrounds |
|---|--------|-------------|
| 1 | Why do we need linear algebra? | image blend / brightness, audio mixer, image-as-vector, word-vector analogies & similarity |
| 2 | Vectors: arrows and lists | drag-the-vectors addition & scaling |
| 3 | Dot products, norms & orthogonality | dot product / angle / projection shadow |
| 4 | Fields, vector spaces and the axioms | axiom checker (ℝ², polynomials, traps: shifted line, positive vectors, 8-bit pixels, “weird” scaling) |
| 5 | Linear combinations and span | span in 2D and 3D |
| 6 | Independence, basis and dimension | coordinates in a draggable basis |
| 7 | Matrices as linear transformations | 2D transform playground with draggable î/ĵ; linearity tester |
| 8 | Matrix multiplication = composition | compose two maps |
| 9 | Systems & Gaussian elimination | row-reduction stepper that builds L and U |
| 10 | Determinants: volume scaling | area / orientation of the transformed square |
| 11 | Inverse matrices | undo a transformation |
| 12 | Numerical reality | condition number, `solve` vs `inv`, floating point |
| 13 | Rank and the four fundamental subspaces | the “big picture” of the four subspaces; null-space explorer |
| 14 | Projections | project onto a line or plane |
| 15 | Least squares | draggable points with the residual ⟂ column space; 3D view |
| 16 | Gram–Schmidt and QR | step-by-step orthogonalisation |
| 17 | Change of basis | find the stretch-only basis |
| 18 | Eigenvalues and eigenvectors | sweep a vector, see where it stays on its line (complex case = rotation) |
| 19 | Diagonalisation and powers | power iteration; PageRank |
| 20 | Symmetric matrices & positive definiteness | quadratic-form surface |
| 21 | The Singular Value Decomposition | SVD geometry (rotate–stretch–rotate); rank-k image compression with exact error |
| 22 | Centering and covariance | draggable point cloud → covariance ellipse |
| 23 | Principal Component Analysis | PCA on a draggable cloud (plus a scikit-learn `load_digits` Python cell — not a playground) |
| 24 | Gradients, Jacobians & the chain rule (in shapes) | shape-checker for chain-rule products |
| 25 | Matrix calculus & gradient descent | gradient descent on a quadratic bowl |
| 26 | Capstone: linear regression | fit, regularise, compare |
| 27 | Batches, shapes & broadcasting | broadcasting visualiser (plus a fix-the-shape-bug exercise — not a playground) |
| 28 | Capstone: a neural-network layer | one `nnLayer` widget, in two modes: stacked linear layers collapse; ReLU folds the plane |
| 29 | Capstone: embeddings & attention | editable query/key attention heatmap |

There are also a **concept map** (`#/map`), where completing a lesson's checks unlocks the nodes that depend on it, a **Python sandbox** (`#/sandbox`) and the **research notes** (`#/research`, from [RESEARCH.md](RESEARCH.md)).

## Repository layout

```
index.html            app shell (loads KaTeX from CDN, then the scripts below)
css/style.css         styles (light/dark, responsive down to 320px)
js/util.js            small matrix library (SVD, symmetric eigen, solve, lstsq …) used by the playgrounds
js/plot.js            2D/3D canvas helpers (mouse, touch and keyboard dragging)
js/widgets{1,2,3}.js  the interactive playgrounds
js/lessons{1,2,3}.js  lesson bodies, Python cells (demos, exercises, checks)
js/python.js          Pyodide loader + code cells
js/app.js             router, lesson layout, questions, progress, concept map
data/*.js(on)         generated: curriculum sections, questions, glossary
tools/                Python sources that generate data/ (numbers verified with NumPy)
tests/                automated checks (see below)
assets/               two original test images
RESEARCH.md           sources consulted and design decisions
REVIEW_LOG.md         every review item and how it was handled, with test results
```

To edit content, change `tools/content_*.py`, `tools/questions_*.py` or `tools/glossary.py`, then run `python3 tools/content.py && python3 tools/questions.py`.

## Tests

```bash
cd tests && npm install && npx playwright install chromium && cd ..
python3 -m http.server 8765 --bind 127.0.0.1 &      # serve the app
tests/run_all.sh                                     # or: tests/run_all.sh https://rajkaran75.github.io/grok_repo/
```

| Check | What it verifies |
|-------|------------------|
| `tools/content.py`, `tools/questions.py` | every worked example and every computational answer is recomputed with NumPy |
| `tests/check_questions.py` | each question has conceptual + computational items; every wrong option has a why / misconception (“If true, …”) / review link + “study this in more detail” pointer; no duplicates or generic text; anchors resolve to an earlier-or-same section |
| `tests/check_glossary.py` | “no term before it is introduced”: 93 glossary terms, each with the lesson that introduces it; scans rendered prose, cell prompts and code |
| `tests/smoke.mjs` | every lesson loads, every playground renders, no KaTeX or console errors |
| `tests/python_cells.mjs` | every Python cell runs headless in Pyodide; exercise starters fail their check and solutions pass; equivalent answers (different null-space basis, scaled eigenvector) pass and near-misses fail; printed claims match the text |
| `tests/widgets_math.mjs` | JS SVD / eigen / solve / lstsq vs NumPy; SVD image error = √(Σ discarded σ²)/‖A‖ (Eckart–Young); axiom-checker and linearity-tester verdicts; attention rows sum to 1; PageRank; elimination; question feedback (sign / order / shape errors, fractions); progress persists and resets |
| `tests/structure.mjs` | 8 sections in order for every lesson, tours, prerequisites linked; concept map is a DAG in teaching order, all reachable, no orphans, nodes open their lessons, completing checks unlocks the next node; all 93 review links resolve |
| `tests/ux.mjs` | cold load of every route with no 404s or console errors; Pyodide not loaded on the home page; works with Pyodide blocked; no horizontal scrolling at 375px; touch drag; keyboard-only use (no keyboard trap) |

## Credits and licence

The course design was informed by the public curricula listed in [RESEARCH.md](RESEARCH.md): MIT 18.06/18.065 (Strang), Stanford CS229's linear-algebra review, *Mathematics for Machine Learning* (Deisenroth, Faisal & Ong), fast.ai's *Computational Linear Algebra*, Axler's *Linear Algebra Done Right*, Immersive Math and 3Blue1Brown's *Essence of Linear Algebra*. All text, figures, playgrounds and questions here are original. No text or visuals were copied.

Runtime libraries come from CDNs under their own licences: [Pyodide](https://pyodide.org) (MPL-2.0) with NumPy, SciPy, scikit-learn and matplotlib, and [KaTeX](https://katex.org) (MIT).

Code and content: MIT licence, see [LICENSE](LICENSE).
