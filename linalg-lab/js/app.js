/* App shell: routing, sidebar, lesson rendering, quizzes, progress, concept map, sandbox. */
(function (LA) {
  const el = LA.el; const $ = (s) => document.querySelector(s);
  const byId = Object.fromEntries(LA.LESSONS.map((l, i) => [l.id, Object.assign(l, { index: i })]));
  const KEY = 'linalg-lab-progress-v1';
  const prog = (() => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } })();
  prog.visited = prog.visited || {}; prog.quiz = prog.quiz || {}; prog.ex = prog.ex || {}; prog.done = prog.done || {};
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(prog)); } catch (e) {} renderSidebar(); };
  const isDone = (id) => !!prog.done[id];
  const ready = (l) => l.prereqs.every(isDone);

  LA.app = { markExercise(id) { prog.ex[id] = true; save(); }, progress: prog };

  // ---------- ML application nodes for the concept map ----------
  const ML_NODES = [
    { id: 'm-reg', title: 'Linear / ridge regression', from: ['least-squares', 'ml-regression', 'inverse', 'calculus'] },
    { id: 'm-pca', title: 'PCA & dimensionality reduction', from: ['pca', 'svd', 'spd'] },
    { id: 'm-compress', title: 'Compression, recommenders, LoRA', from: ['svd', 'subspaces'] },
    { id: 'm-opt', title: 'Gradient-based training', from: ['calculus', 'spd', 'eigen'] },
    { id: 'm-nn', title: 'Neural networks & backprop', from: ['ml-nn', 'matmul', 'calculus'] },
    { id: 'm-att', title: 'Transformers & attention', from: ['ml-attention', 'dot'] },
    { id: 'm-search', title: 'Embeddings & similarity search', from: ['dot', 'why', 'projection'] },
    { id: 'm-graph', title: 'PageRank & Markov chains', from: ['diagonalization', 'eigen'] },
  ];

  // ---------- sidebar ----------
  function renderSidebar(filter = $('#search') ? $('#search').value.toLowerCase() : '') {
    const nav = $('#nav'); nav.innerHTML = '';
    const done = LA.LESSONS.filter((l) => isDone(l.id)).length;
    $('#progressbar').style.setProperty('--p', (100 * done / LA.LESSONS.length) + '%'); $('#progresstext').textContent = `${done} / ${LA.LESSONS.length} lessons complete`;
    LA.PARTS.forEach((p) => {
      const ls = LA.LESSONS.filter((l) => l.part === p.id && (!filter || (l.title + ' ' + l.summary).toLowerCase().includes(filter)));
      if (!ls.length) return;
      nav.appendChild(el('div', { class: 'navpart' }, p.title));
      ls.forEach((l) => nav.appendChild(el('a', { href: '#/lesson/' + l.id, class: 'navitem' + ((location.hash + '/').startsWith('#/lesson/' + l.id + '/') ? ' active' : '') + (isDone(l.id) ? ' done' : '') }, el('span', { class: 'num' }, String(l.index + 1).padStart(2, '0')), el('span', { class: 'ttl' }, l.title), el('span', { class: 'chk', title: isDone(l.id) ? 'complete' : ready(l) ? 'ready: prerequisites complete' : 'prerequisites not complete yet' }, isDone(l.id) ? '✓' : ready(l) ? '•' : ''))));
    });
  }

  // ---------- pages ----------
  function home() {
    const main = $('#main'); main.innerHTML = '';
    const hero = el('section', { class: 'hero' });
    hero.innerHTML = `<div class="eyebrow">Interactive course · ${LA.LESSONS.length} lessons · Python in your browser</div>
      <h1>Linear Algebra Lab</h1>
      <p class="lead">From “why would anyone add two photos?” to the matrix products inside a transformer. Every idea comes with a playground you can drag, a runnable NumPy cell, and a self-check — sequenced to prepare you for machine learning.</p>
      <div class="btnrow"><a class="btn primary big" href="#/lesson/why">Start: Why linear algebra? →</a><a class="btn big" href="#/map">Explore the concept map</a><a class="btn big ghost" href="#/sandbox">Open the Python sandbox</a></div>`;
    main.appendChild(hero);
    const feats = el('section', { class: 'features', 'aria-labelledby': 'feat-h' }, el('h2', { class: 'sr-only', id: 'feat-h' }, 'What is inside'));
    [['🖼️', 'Data as vectors', 'Blend images, mix audio, do arithmetic on word vectors — the motivation for everything.'], ['🧭', 'Visual playgrounds', 'Drag vectors, morph the grid with a matrix, sweep for eigenvectors, compress images with SVD.'], ['🐍', 'Real Python', 'CPython + NumPy (and matplotlib) via Pyodide, running locally in your browser. Exercises are auto-checked.'], ['🕸️', 'Connected', 'A concept map links each topic to its prerequisites and to where it is used in ML.']].forEach(([i, t, d]) => feats.appendChild(el('div', { class: 'feat' }, el('div', { class: 'ico' }, i), el('h3', {}, t), el('p', {}, d))));
    main.appendChild(feats);
    main.appendChild(el('h2', {}, 'Curriculum'));
    const grid = el('section', { class: 'curr' });
    LA.PARTS.forEach((p, pi) => {
      const card = el('div', { class: 'part' }, el('div', { class: 'partnum' }, 'Part ' + pi), el('h3', {}, p.title));
      const ul = el('ol', { start: LA.LESSONS.find((l) => l.part === p.id).index + 1 });
      LA.LESSONS.filter((l) => l.part === p.id).forEach((l) => ul.appendChild(el('li', {}, el('a', { href: '#/lesson/' + l.id }, l.title), isDone(l.id) ? el('span', { class: 'chk' }, ' ✓') : null)));
      card.appendChild(ul); grid.appendChild(card);
    });
    main.appendChild(grid);
    main.appendChild(el('p', { class: 'note' }, el('span', { html: 'Curriculum sequencing is informed by MIT 18.06 (Strang), 3Blue1Brown’s <i>Essence of Linear Algebra</i>, Stanford CS229’s linear algebra review, <i>Mathematics for Machine Learning</i> (Deisenroth, Faisal, Ong), fast.ai’s <i>Computational Linear Algebra</i>, and Axler’s <i>Linear Algebra Done Right</i>. See <a href="#/research">Research notes</a>.' })));
  }

  // ---------- questions ----------
  // accepts "0.75, 0.25", "3/4 1/4", "√5", "sqrt(45)", "-2.5e-1" (equivalent forms of the same number)
  const parseNums = (s) => s.replace(/[\[\]()]/g, (c) => (c === '(' || c === ')' ? c : ' ')).split(/[,;\s]+/).filter(Boolean).map((t) => {
    let m = t.match(/^([+-]?)(?:sqrt\(|√)(\d*\.?\d+)\)?$/i); if (m) return (m[1] === '-' ? -1 : 1) * Math.sqrt(+m[2]);
    m = t.match(/^([+-]?\d*\.?\d+(?:e[+-]?\d+)?)\/(\d*\.?\d+)$/i); if (m) return +m[1] / +m[2];
    t = t.replace(/[()]/g, ''); return /^[+-]?\d*\.?\d+(?:e[+-]?\d+)?$/i.test(t) ? +t : NaN;
  }).filter((x) => !Number.isNaN(x));
  const close = (a, b, tol) => a.length === b.length && a.every((x, i) => Math.abs(x - b[i]) <= tol * Math.max(1, Math.abs(b[i])));
  function reviewLink(r) {
    if (!r) return null;
    const t = byId[r.lesson] ? byId[r.lesson].title : r.lesson;
    return el('div', { class: 'review' }, el('span', { class: 'lab' }, 'Review: '), el('a', { href: r.href }, `${t} → ${SECTION_NAMES[r.section] || r.section}`), el('span', { class: 'ptr' }, ' — ' + r.pointer));
  }
  function renderQuestions(id, host, onScore) {
    const qs = (window.LA_QUESTIONS || {})[id] || [];
    const state = {}; (prog.quiz[id] && prog.quiz[id].ok || []).forEach((k) => (state[k] = true));
    const report = () => { const ok = Object.keys(state).filter((k) => state[k]); prog.quiz[id] = { ok, n: qs.length }; onScore(ok.length, qs.length); save(); };
    qs.forEach((q, qi) => {
      const box = el('div', { class: 'q', id: 'q-' + q.id }, el('p', { class: 'qq' }, el('span', { class: 'qkind' }, q.kind === 'conceptual' ? 'Concept' : 'Compute'), ` ${qi + 1}. ${q.q}`));
      const fb = el('div', { class: 'fb', 'aria-live': 'polite' });
      const show = (good, parts) => { fb.innerHTML = ''; fb.className = 'fb ' + (good ? 'good' : 'bad'); parts.filter(Boolean).forEach((p) => fb.appendChild(p)); renderMath(fb); };
      if (q.type === 'mc') {
        const opts = el('div', { class: 'opts', role: 'group', 'aria-label': 'Answer options' });
        // deterministic shuffle per question so the correct answer is not always first
        let seed = [...q.id].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7);
        const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
        const order = q.options.slice(); for (let i = order.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [order[i], order[j]] = [order[j], order[i]]; }
        order.forEach((o) => opts.appendChild(el('button', { class: 'opt', onclick: (e) => {
          opts.querySelectorAll('.opt').forEach((b) => b.classList.remove('right', 'wrong'));
          e.currentTarget.classList.add(o.correct ? 'right' : 'wrong');
          if (o.correct) { state[q.id] = true; show(true, [el('p', {}, el('b', {}, '✓ Correct. '), 'Why: ' + o.why)]); }
          else { state[q.id] = false; show(false, [el('p', {}, el('b', {}, '✗ Why this is not right: '), o.why), el('p', {}, el('b', {}, 'What this answer assumes: '), o.misconception), reviewLink(o.review)]); }
          report();
        } }, o.text)));
        box.appendChild(opts);
      } else {
        const inp = el('input', { type: 'text', class: 'numin', 'aria-label': 'Your answer for question ' + (qi + 1), placeholder: q.answer.length > 1 ? `${q.answer.length} numbers, separated by commas` : 'a number' });
        const check = () => {
          const v = parseNums(inp.value); const a = q.answer; const tol = q.tol;
          if (!v.length) return show(false, [el('p', {}, 'Type a number (or several, separated by commas) before checking.')]);
          if (close(v, a, tol)) { state[q.id] = true; report(); return show(true, [el('p', {}, el('b', {}, '✓ Correct. '), q.why)]); }
          state[q.id] = false; report();
          const hit = q.wrong.find((w) => close(v, w.value, tol));
          if (hit) return show(false, [el('p', {}, el('b', {}, `✗ Looks like: ${hit.label}. `), hit.feedback), reviewLink(hit.review)]);
          if (v.length !== a.length) return show(false, [el('p', {}, el('b', {}, '✗ Wrong shape. '), `This answer needs ${a.length} number${a.length > 1 ? 's' : ''} but you entered ${v.length}. Check what kind of object the question asks for (a number, a vector, or a matrix written row by row).`), reviewLink(q.otherwise.review)]);
          if (close(v.map((x) => -x), a, tol)) return show(false, [el('p', {}, el('b', {}, '✗ Sign error. '), 'Every entry has the right size but the opposite sign. Recheck which term is subtracted from which.'), reviewLink(q.otherwise.review)]);
          if (a.length === 4 && close([v[0], v[2], v[1], v[3]], a, tol)) return show(false, [el('p', {}, el('b', {}, '✗ Transposed. '), 'You have the right entries but rows and columns are swapped. Enter row 1 first, then row 2.'), reviewLink(q.otherwise.review)]);
          if (a.length === 2 && close([v[1], v[0]], a, tol)) return show(false, [el('p', {}, el('b', {}, '✗ Order swapped. '), 'The two numbers are right but in the wrong order. Re-read which one the question lists first.'), reviewLink(q.otherwise.review)]);
          show(false, [el('p', {}, el('b', {}, '✗ Not yet. '), q.otherwise.feedback), reviewLink(q.otherwise.review)]);
        };
        inp.addEventListener('keydown', (e) => { if (e.key === 'Enter') check(); });
        box.appendChild(el('div', { class: 'numrow' }, inp, el('button', { class: 'btn', onclick: check }, 'Check')));
      }
      box.appendChild(fb); host.appendChild(box);
    });
    renderMath(host);
    return qs.length;
  }

  const SECTION_NAMES = { bridge: 'Builds on', motivation: 'Why this matters', intuition: 'Intuition & guided tour', example: 'Worked example', formal: 'Formal statement', python: 'Try it in Python', quiz: 'Check your understanding', unlocks: 'What this unlocks' };
  let currentLesson = null;
  function lesson(id, sec) {
    const L = byId[id]; if (!L) return home();
    currentLesson = id;
    prog.visited[id] = Date.now(); save();
    const C = (window.LA_CURRICULUM || {})[id] || {};
    const main = $('#main'); main.innerHTML = '';
    const part = LA.PARTS.find((p) => p.id === L.part);
    const S = (key, title, ...kids) => el('section', { class: 'lsec sec-' + key, id: id + '--' + key }, el('h2', {}, el('a', { class: 'anchor', href: `#/lesson/${id}/${key}`, 'aria-label': 'Link to ' + title }, '#'), title), ...kids);
    main.appendChild(el('header', { class: 'lhead' },
      el('div', { class: 'eyebrow' }, `${part.title} · Lesson ${L.index + 1} of ${LA.LESSONS.length} · ~${L.minutes} min`),
      el('h1', {}, L.title), el('p', { class: 'summary' }, L.summary),
      el('nav', { class: 'toc', 'aria-label': 'Sections of this lesson' }, ...['motivation', 'intuition', 'example', 'formal', 'python', 'quiz'].map((k) => el('a', { href: `#/lesson/${id}/${k}` }, SECTION_NAMES[k])))));
    // 1. Builds on
    main.appendChild(S('bridge', 'Builds on', el('div', { class: 'links' }, ...(L.prereqs.length ? L.prereqs.map((p) => el('a', { class: 'chip', href: '#/lesson/' + p }, `${byId[p].index + 1}. ${byId[p].title}`)) : [el('span', { class: 'chip muted' }, 'nothing — start here')])), el('p', { html: C.bridge || '' })));
    // 2. Motivation
    main.appendChild(S('motivation', 'Why this matters', el('p', { html: C.motivation || '' })));
    // 3. Intuition + guided tour + playgrounds
    prog.tour = prog.tour || {}; const tour = prog.tour[id] = prog.tour[id] || {};
    const ol = el('ol', { class: 'tour' });
    (C.tour || []).forEach((t, i) => { const cb = el('input', { type: 'checkbox', id: `tour-${id}-${i}` }); cb.checked = !!tour[i]; cb.addEventListener('change', () => { tour[i] = cb.checked; save(); });
      ol.appendChild(el('li', {}, cb, el('label', { for: `tour-${id}-${i}`, html: t }))); });
    const body = el('article', { class: 'lbody', html: L.body }); renderMath(body);
    // forward-looking notes in the body (class "ahead") move to the closing "What this unlocks" section
    const ahead = [...body.querySelectorAll('.ahead')]; ahead.forEach((e) => e.remove());
    main.appendChild(S('intuition', 'Intuition & guided tour', el('p', { class: 'intuit', html: C.intuition || '' }),
      el('div', { class: 'tourbox' }, el('h3', {}, 'Guided tour — do these steps in the playground below'), ol), body));
    body.querySelectorAll('[data-widget]').forEach((host) => {
      host.classList.add('widget'); const name = host.dataset.widget;
      try { const r = LA.W[name](host); if (r && r.catch) r.catch((e) => { host.appendChild(el('div', { class: 'warn' }, 'Widget error: ' + e.message)); console.error(e); }); } catch (e) { host.appendChild(el('div', { class: 'warn' }, 'Widget error: ' + e.message)); console.error(e); }
    });
    body.querySelectorAll('select:not([aria-label])').forEach((s) => s.setAttribute('aria-label', 'Choose an option'));
    body.querySelectorAll('canvas').forEach((c) => { c.setAttribute('role', 'img'); c.setAttribute('aria-label', 'Interactive diagram (' + c.closest('[data-widget]').dataset.widget + '). Use the controls next to it to change values.'); });
    // 4. Worked example, 5. Formal
    main.appendChild(S('example', 'Worked example', el('div', { class: 'example', html: C.example || '' })));
    main.appendChild(S('formal', 'Formal statement', el('div', { class: 'formal', html: C.formal || '' })));
    // 6. Python
    const py = S('python', 'Try it in Python', el('p', { class: 'note' }, 'Real CPython + NumPy running in your browser (Pyodide). Cells in this lesson share variables. Where there is a prediction box, write your guess before running.'));
    py.classList.add('pysec');
    L.cells.forEach((c) => LA.codeCell(py, c, 'lesson-' + id)); main.appendChild(py); renderMath(py);
    // 7. Questions
    const qz = S('quiz', 'Check your understanding'); qz.classList.add('quiz');
    const status = el('p', { class: 'note qstatus', 'aria-live': 'polite' });
    const doneBtn = el('button', { class: 'btn', onclick: () => { prog.done[id] = !prog.done[id]; doneBtn.textContent = prog.done[id] ? '✓ Lesson complete' : 'Mark lesson complete'; save(); } }, isDone(id) ? '✓ Lesson complete' : 'Mark lesson complete');
    const onScore = (k, n) => { status.textContent = `${k} of ${n} answered correctly.` + (k === n ? ' Lesson complete — the next node on the concept map is unlocked.' : ' Answer all correctly to complete the lesson and unlock the next concept-map node.'); if (k === n && n) { prog.done[id] = true; doneBtn.textContent = '✓ Lesson complete'; } };
    const n = renderQuestions(id, qz, onScore);
    const k0 = (prog.quiz[id] && prog.quiz[id].ok || []).length; onScore(k0, n);
    qz.appendChild(el('div', { class: 'btnrow' }, doneBtn, status));
    main.appendChild(qz);
    // 8. Unlocks (forward-looking: excluded from the no-forward-terms check)
    const next = LA.LESSONS.filter((m) => m.prereqs.includes(id));
    const un = S('unlocks', 'What this unlocks', el('p', { html: C.unlocks || '' }));
    un.classList.add('fwd');
    if (next.length) un.appendChild(el('div', { class: 'links' }, el('span', { class: 'lab' }, 'Next sections that build on this: '), ...next.map((m) => el('a', { class: 'chip', href: '#/lesson/' + m.id }, `${m.index + 1}. ${m.title}`))));
    if (ahead.length) { const box = el('div', { class: 'aheadbox' }, el('h3', {}, 'Looking ahead — where this is used later (uses terms from later sections)')); ahead.forEach((e) => box.appendChild(e)); un.appendChild(box); }
    if (L.ml && L.ml.length) un.appendChild(el('div', { class: 'links' }, el('span', { class: 'lab' }, 'Looking ahead — used in ML for: '), ...L.ml.map((m) => el('span', { class: 'chip ml' }, m))));
    main.appendChild(un);
    main.querySelectorAll('.sec-bridge, .sec-motivation, .intuit, .tourbox, .sec-example, .sec-formal, .sec-unlocks').forEach(renderMath);
    const prev = LA.LESSONS[L.index - 1], nx = LA.LESSONS[L.index + 1];
    main.appendChild(el('nav', { class: 'pager fwd', 'aria-label': 'Previous and next lesson' }, prev ? el('a', { class: 'btn', href: '#/lesson/' + prev.id }, '← ' + prev.title) : el('span'), nx ? el('a', { class: 'btn primary', href: '#/lesson/' + nx.id }, nx.title + ' →') : el('a', { class: 'btn primary', href: '#/map' }, 'See the concept map →')));
    const io = new IntersectionObserver((ents) => { if (ents.some((e) => e.isIntersecting)) { io.disconnect(); LA.py.load().catch(() => {}); } }, { rootMargin: '200px' });
    io.observe(py);
  }

  function conceptMap(focusId) {
    const main = $('#main'); main.innerHTML = '';
    main.appendChild(el('header', { class: 'lhead' }, el('h1', {}, 'Concept map'), el('p', { class: 'summary' }, 'Every lesson, its prerequisites (arrows), and where it is used in machine learning (right). Hover a node to highlight what it depends on and what it unlocks; click to open it.')));
    const depth = {}; const d = (id) => depth[id] ?? (depth[id] = byId[id].prereqs.length ? 1 + Math.max(...byId[id].prereqs.map(d)) : 0);
    LA.LESSONS.forEach((l) => d(l.id));
    const cols = {}; LA.LESSONS.forEach((l) => (cols[depth[l.id]] = cols[depth[l.id]] || []).push(l));
    const ncol = Math.max(...Object.keys(cols).map(Number)) + 1; const NW = 150, NH = 44, GX = 40, GY = 16;
    const maxRows = Math.max(...Object.values(cols).map((c) => c.length), ML_NODES.length);
    const W = (ncol + 1) * (NW + GX) + 40, H = maxRows * (NH + GY) + 40;
    const pos = {};
    Object.entries(cols).forEach(([c, ls]) => ls.forEach((l, i) => { pos[l.id] = [20 + c * (NW + GX), 20 + (i + (maxRows - ls.length) / 2) * (NH + GY)]; }));
    ML_NODES.forEach((m, i) => { pos[m.id] = [20 + ncol * (NW + GX) + 10, 20 + (i + (maxRows - ML_NODES.length) / 2) * (NH + GY)]; });
    const ns = 'http://www.w3.org/2000/svg'; const svg = document.createElementNS(ns, 'svg'); svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.setAttribute('class', 'cmap');
    const edges = [];
    const edge = (a, b, cls) => { const [x1, y1] = pos[a], [x2, y2] = pos[b]; const p = document.createElementNS(ns, 'path'); const sx = x1 + NW, sy = y1 + NH / 2, ex = x2, ey = y2 + NH / 2, mx = (sx + ex) / 2; p.setAttribute('d', `M${sx},${sy} C${mx},${sy} ${mx},${ey} ${ex},${ey}`); p.setAttribute('class', 'edge ' + cls); p.dataset.a = a; p.dataset.b = b; svg.appendChild(p); edges.push(p); };
    LA.LESSONS.forEach((l) => l.prereqs.forEach((p) => edge(p, l.id, 'pre'))); ML_NODES.forEach((m) => m.from.forEach((f) => edge(f, m.id, 'ml')));
    const nodes = {};
    const node = (id, title, cls, href) => { const [x, y] = pos[id]; const g = document.createElementNS(ns, 'g'); g.setAttribute('class', 'node ' + cls + (isDone(id) ? ' done' : byId[id] && ready(byId[id]) ? ' ready' : '')); g.setAttribute('transform', `translate(${x},${y})`); g.dataset.id = id; g.setAttribute('id', 'map-' + id);
      const r = document.createElementNS(ns, 'rect'); r.setAttribute('width', NW); r.setAttribute('height', NH); r.setAttribute('rx', 10); g.appendChild(r);
      const fo = document.createElementNS(ns, 'foreignObject'); fo.setAttribute('width', NW); fo.setAttribute('height', NH); const div = document.createElement('div'); div.className = 'ntext'; div.textContent = title; fo.appendChild(div); g.appendChild(fo);
      if (href) { g.addEventListener('click', () => (location.hash = href)); g.setAttribute('tabindex', '0'); g.setAttribute('role', 'link'); g.setAttribute('aria-label', title); g.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); location.hash = href; } }); g.addEventListener('focus', () => hi(id)); g.addEventListener('blur', () => hi(null)); } g.addEventListener('mouseenter', () => hi(id)); g.addEventListener('mouseleave', () => hi(null)); svg.appendChild(g); nodes[id] = g; };
    LA.LESSONS.forEach((l) => node(l.id, `${l.index + 1}. ${l.title}`, 'lesson', '#/lesson/' + l.id)); ML_NODES.forEach((m) => node(m.id, m.title, 'mlnode'));
    const up = (id, s = new Set()) => { (byId[id] ? byId[id].prereqs : ML_NODES.find((m) => m.id === id).from).forEach((p) => { if (!s.has(p)) { s.add(p); up(p, s); } }); return s; };
    const down = (id, s = new Set()) => { LA.LESSONS.filter((l) => l.prereqs.includes(id)).forEach((l) => { if (!s.has(l.id)) { s.add(l.id); down(l.id, s); } }); ML_NODES.filter((m) => m.from.includes(id)).forEach((m) => s.add(m.id)); return s; };
    function hi(id) { if (!id) { svg.classList.remove('focus'); Object.values(nodes).forEach((g) => g.classList.remove('on')); edges.forEach((e) => e.classList.remove('on')); return; }
      const s = new Set([id, ...up(id), ...down(id)]); svg.classList.add('focus'); Object.entries(nodes).forEach(([k, g]) => g.classList.toggle('on', s.has(k))); edges.forEach((e) => e.classList.toggle('on', s.has(e.dataset.a) && s.has(e.dataset.b))); }
    main.appendChild(el('div', { class: 'cmapwrap' }, svg));
    if (focusId && nodes[focusId]) requestAnimationFrame(() => { hi(focusId); nodes[focusId].scrollIntoView({ block: 'center', inline: 'center' }); });
    main.appendChild(el('div', { class: 'legend' }, el('span', { class: 'lg lesson' }, 'lesson'), el('span', { class: 'lg mlnode' }, 'ML application'), el('span', { class: 'lg ready' }, 'unlocked (prerequisites complete)'), el('span', { class: 'lg done' }, 'completed')));
  }

  function sandbox() {
    const main = $('#main'); main.innerHTML = '';
    main.appendChild(el('header', { class: 'lhead' }, el('h1', {}, 'Python sandbox'), el('p', { class: 'summary', html: 'A scratchpad with NumPy preloaded. <code>import matplotlib.pyplot as plt</code> works too (downloaded on first use); figures appear below the output.' })));
    const sec = el('section', { class: 'pysec' }); main.appendChild(sec);
    LA.codeCell(sec, { title: 'Scratchpad', code: String.raw`import numpy as np
A = np.array([[2., 1.], [1., 3.]])
print("A =\n", A)
print("det:", np.linalg.det(A))
print("eigenvalues:", np.linalg.eigvalsh(A))
U, s, Vt = np.linalg.svd(A); print("singular values:", s)` }, 'sandbox');
    LA.codeCell(sec, { title: 'Plotting', code: String.raw`import numpy as np
import matplotlib.pyplot as plt
t = np.linspace(0, 2 * np.pi, 200)
circle = np.vstack([np.cos(t), np.sin(t)])
A = np.array([[1.5, 1.0], [0.3, 1.2]])
ell = A @ circle
plt.figure(figsize=(4, 4)); plt.plot(*circle, label="unit circle"); plt.plot(*ell, label="A @ circle")
plt.axis("equal"); plt.legend(); plt.title("A maps circles to ellipses")` }, 'sandbox');
  }

  async function research() {
    const main = $('#main'); main.innerHTML = '';
    const art = el('article', { class: 'lbody research' }); main.appendChild(art);
    try { const t = await (await fetch('RESEARCH.md')).text(); art.innerHTML = mdToHtml(t); } catch (e) { art.textContent = 'Could not load RESEARCH.md'; }
  }
  function mdToHtml(md) {
    const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
    const inline = (s) => esc(s).replace(/\[([^\]]+)\]\((https?:[^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>').replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>').replace(/\*([^*]+)\*/g, '<i>$1</i>').replace(/`([^`]+)`/g, '<code>$1</code>');
    let html = '', inList = false, inTable = false;
    md.split('\n').forEach((line) => {
      if (/^\|/.test(line)) { if (/^\|\s*-/.test(line)) return; const cells = line.split('|').slice(1, -1).map((c) => inline(c.trim())); if (!inTable) { html += '<table class="tbl"><tr>' + cells.map((c) => `<th>${c}</th>`).join('') + '</tr>'; inTable = true; } else html += '<tr>' + cells.map((c) => `<td>${c}</td>`).join('') + '</tr>'; return; }
      if (inTable) { html += '</table>'; inTable = false; }
      if (/^\s*[-*] /.test(line)) { if (!inList) { html += '<ul>'; inList = true; } html += '<li>' + inline(line.replace(/^\s*[-*] /, '')) + '</li>'; return; }
      if (inList) { html += '</ul>'; inList = false; }
      const h = line.match(/^(#{1,3}) (.*)/); if (h) { html += `<h${h[1].length}>${inline(h[2])}</h${h[1].length}>`; return; }
      if (line.trim()) html += '<p>' + inline(line) + '</p>';
    });
    if (inList) html += '</ul>'; if (inTable) html += '</table>';
    return html;
  }

  function renderMath(node) { if (window.renderMathInElement) renderMathInElement(node, { delimiters: [{ left: '$$', right: '$$', display: true }, { left: '$', right: '$', display: false }], throwOnError: false }); }

  // ---------- router ----------
  function scrollToId(eid) { const t = document.getElementById(eid); if (t) { t.scrollIntoView({ block: 'start' }); t.classList.add('flash'); setTimeout(() => t.classList.remove('flash'), 1600); } }
  function route() {
    const h = location.hash || '#/'; const [, page, arg, sec] = h.split('/');
    document.body.classList.remove('navopen');
    if (page === 'lesson' && arg === currentLesson && $('#main .lsec')) { renderSidebar(); if (sec) scrollToId(arg + '--' + sec); else window.scrollTo(0, 0); return; }
    if (page !== 'lesson') currentLesson = null;
    if (page === 'lesson') lesson(arg, sec); else if (page === 'map') conceptMap(arg); else if (page === 'sandbox') sandbox(); else if (page === 'research') research(); else home();
    renderSidebar(); window.scrollTo(0, 0);
    if (page === 'lesson' && sec) requestAnimationFrame(() => scrollToId(arg + '--' + sec));
    document.title = (page === 'lesson' && byId[arg] ? byId[arg].title + ' · ' : '') + 'Linear Algebra Lab';
  }
  window.addEventListener('hashchange', route);
  document.addEventListener('DOMContentLoaded', () => {
    const theme = localStorage.getItem('linalg-lab-theme') || (matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark');
    document.documentElement.dataset.theme = theme;
    $('#theme').addEventListener('click', () => { const t = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark'; document.documentElement.dataset.theme = t; localStorage.setItem('linalg-lab-theme', t); route(); });
    $('#search').addEventListener('input', (e) => renderSidebar(e.target.value.toLowerCase()));
    $('#menu').addEventListener('click', () => document.body.classList.toggle('navopen'));
    $('#reset').addEventListener('click', () => { if (confirm('Reset all saved progress in this browser?')) { localStorage.removeItem(KEY); location.reload(); } });
    route();
  });
})(window.LA);
