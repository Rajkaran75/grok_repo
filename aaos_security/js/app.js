/* App shell: routing, sidebar, lesson pages, questions, progress, concept map, TARA, glossary, sandbox, sources. */
(function (AL) {
  const el = AL.el; const $ = (s) => document.querySelector(s);
  const C = AL.COURSE; AL.TARA = C.tara;
  const LESSONS = C.lessons; const byId = Object.fromEntries(LESSONS.map((l, i) => [l.id, Object.assign(l, { index: i })]));
  const KEY = 'aaos-security-lab-progress-v1';
  const prog = (() => { try { const p = JSON.parse(localStorage.getItem(KEY)); return p && typeof p === 'object' ? p : {}; } catch (e) { return {}; } })();
  ['quiz', 'first', 'ex', 'done', 'tour'].forEach((k) => { if (!prog[k] || typeof prog[k] !== 'object') prog[k] = {}; });
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(prog)); } catch (e) {} renderSidebar(); };
  const isDone = (id) => !!prog.done[id];
  const ready = (l) => l.prereqs.every(isDone);
  AL.app = { markExercise(id) { prog.ex[id] = true; save(); }, progress: prog };
  const SECTIONS = [['bridge', 'Builds on'], ['motivation', 'Why it matters'], ['intuition', 'Intuition & simulator'], ['example', 'Worked examples'], ['formal', 'Formal statement & standards'], ['cost', 'Cost to features & UX'], ['python', 'Python lab'], ['check', 'Check your understanding'], ['unlocks', 'What this unlocks']];
  AL.SECTIONS = SECTIONS;

  function renderSidebar(filter) {
    filter = filter === undefined ? ($('#search') ? $('#search').value.toLowerCase() : '') : filter;
    const nav = $('#nav'); nav.innerHTML = '';
    const done = LESSONS.filter((l) => isDone(l.id)).length;
    $('#progressbar').style.setProperty('--p', (100 * done / LESSONS.length) + '%'); $('#progresstext').textContent = `${done} / ${LESSONS.length} lessons complete`;
    C.parts.forEach((p) => {
      const ls = LESSONS.filter((l) => l.part === p.id && (!filter || (l.title + ' ' + l.summary).toLowerCase().includes(filter)));
      if (!ls.length) return;
      nav.appendChild(el('div', { class: 'navpart' }, p.title));
      ls.forEach((l) => nav.appendChild(el('a', { href: '#/lesson/' + l.id, class: 'navitem' + ((location.hash + '/').startsWith('#/lesson/' + l.id + '/') ? ' active' : '') + (isDone(l.id) ? ' done' : ''), 'aria-current': (location.hash + '/').startsWith('#/lesson/' + l.id + '/') ? 'page' : null }, el('span', { class: 'num' }, String(l.index + 1).padStart(2, '0')), el('span', { class: 'ttl' }, l.title), el('span', { class: 'chk', title: isDone(l.id) ? 'complete' : ready(l) ? 'ready: prerequisites complete' : 'prerequisites not complete yet' }, isDone(l.id) ? '✓' : ready(l) ? '•' : ''))));
    });
    if (filter && !nav.children.length) nav.appendChild(el('p', { class: 'note', role: 'status' }, 'No lessons match.'));
  }

  const lessonHref = (id, section = '') => '#/lesson/' + id + (section ? '/' + section : '');
  const twoDigits = (n) => String(n).padStart(2, '0');
  function home() {
    const main = $('#main'); main.innerHTML = '';
    const next = LESSONS.find((l) => !isDone(l.id));
    const resume = (byId[prog.lastLesson] && !isDone(prog.lastLesson) && byId[prog.lastLesson]) || next || LESSONS[0];
    const started = !!prog.lastLesson || LESSONS.some((l) => isDone(l.id));
    const hero = el('header', { class: 'course-intro' },
      el('p', { class: 'kicker' }, 'FIELD GUIDE / ANDROID AUTOMOTIVE'),
      el('h1', {}, 'AAOS Security Lab'),
      el('p', { class: 'course-lede' }, 'Start with a map on the dashboard. What does the app need to know, what may it change, and how would you prove the boundaries hold?'),
      el('div', { class: 'btnrow' },
        el('a', { class: 'btn primary big', href: lessonHref(resume.id) }, started && next ? 'Resume: ' + resume.title : 'Start with the head unit'),
        el('a', { class: 'btn big ghost', href: '#/map' }, 'See how lessons connect')),
      el('p', { class: 'note' }, 'Follow one sample infotainment system from its first boundary diagram to a defensible engineering review.'),
      el('div', { class: 'system-strip', 'aria-label': 'Example system boundaries' },
        ...[['01 / FEATURE', 'Map app'], ['02 / PLATFORM', 'Android head unit'], ['03 / VEHICLE', 'Gateway and controllers']].map(([label, title]) =>
          el('div', {}, el('span', { class: 'kicker' }, label), el('strong', {}, title)))));
    main.appendChild(hero);
    const routeList = el('ol', { class: 'course-route' });
    C.parts.forEach((p, i) => {
      const ls = LESSONS.filter((l) => l.part === p.id);
      const [title, goal] = AL.FIELD_PARTS[i];
      const completed = ls.filter((l) => isDone(l.id)).length;
      const more = el('details', { class: 'chapter-lessons' }, el('summary', {}, 'Browse ' + ls.length + ' lessons' + (completed ? ' · ' + completed + ' complete' : '')),
        el('ul', {}, ls.map((l) => el('li', {}, el('a', { href: lessonHref(l.id) }, l.title), isDone(l.id) ? ' ✓' : ''))));
      routeList.appendChild(el('li', { class: 'chapter' }, el('span', { class: 'chapter-no', 'aria-hidden': 'true' }, twoDigits(i + 1)),
        el('div', {}, el('h3', {}, title), el('p', {}, goal),
          el('a', { class: 'chapter-start', href: lessonHref(ls[0].id) }, 'Open first lesson'), more)));
    });
    main.appendChild(el('section', { class: 'curriculum', 'aria-labelledby': 'curriculum-title' },
      el('h2', { id: 'curriculum-title' }, 'The learning path'),
      el('p', { class: 'note' }, 'Read the short brief first. Use the simulator, worked examples, and source material when you need to test an idea or check a detail.'),
      routeList));
    main.appendChild(el('section', { class: 'course-references', 'aria-labelledby': 'reference-title' },
      el('h2', { id: 'reference-title' }, 'Keep these handy'),
      el('div', { class: 'btnrow' }, [['config', 'Config and permissions index'], ['tara', 'Example threat model'], ['glossary', 'Glossary'], ['sandbox', 'Python sandbox'], ['research', 'Sources']].map(([id, title]) => el('a', { class: 'btn ghost', href: '#/' + id }, title)))));
  }

  function configIndex() {
    const main = $('#main'); main.innerHTML = '';
    main.append(el('p', { class: 'kicker' }, 'REFERENCE / VERIFY A BUILD'),
      el('h1', {}, 'Config and permissions index'),
      el('p', { class: 'summary' }, 'Use these starting points when reviewing a build. A source file shows intent; the installed or built artifact shows what shipped. Record which one you reviewed.'),
      el('div', { class: 'btnrow' }, el('a', { class: 'btn primary', href: lessonHref('sandbox', 'evidence') }, 'Try the manifest check')));
    const entries = [
      ['App manifest and effective grants', 'AndroidManifest.xml, the built or merged manifest, and the package permission inventory.', 'sandbox'],
      ['Privileged permission allowlists', 'privapp-permissions-*.xml on the same partition as the app installation.', 'sandbox'],
      ['Service access', 'The interface definition, caller permission, and enforcement point for the operation.', 'binder'],
      ['Vehicle property access', 'VehiclePropConfig, the property and area inventory, and the client permission policy.', 'vhal'],
      ['SELinux domains and labels', 'Policy .te files, file_contexts and seapp_contexts, and the effective policy for the reviewed build.', 'selinux'],
      ['Boot trust and rollback', 'Product AVB configuration, including the relevant BoardConfig.mk or included makefiles, and the release vbmeta image.', 'avb'],
      ['Gateway configuration', 'Approved signal, direction, and ownership matrix. The configuration filename is product-specific.', 'can-gateway'],
      ['Update configuration', 'Signed update metadata, approved versions, and recorded recovery behavior.', 'ota-uptane'],
    ];
    const list = el('ol', { class: 'course-route' });
    entries.forEach(([name, files, id], i) => list.appendChild(el('li', { class: 'chapter' },
      el('span', { class: 'chapter-no', 'aria-hidden': 'true' }, twoDigits(i + 1)),
      el('div', {}, el('h2', {}, name), el('p', {}, files),
        el('a', { class: 'chapter-start', href: lessonHref(id, 'evidence') }, 'Evidence check: ' + byId[id].title)))));
    main.append(list);
  }

  function fieldBrief(l) {
    const [title, scenario, idea, question, answer] = AL.FIELD_GUIDE[l.id];
    const check = AL.FIELD_CHECKS[l.id];
    return el('section', { class: 'field-brief', id: l.id + '--brief', 'aria-labelledby': l.id + '--brief-h' },
      el('p', { class: 'kicker' }, 'THE BUILDING BLOCK'),
      el('h2', { id: l.id + '--brief-h' }, title), el('p', {}, scenario),
      el('p', {}, idea),
      el('div', { class: 'field-question' }, el('h3', {}, 'Try it on paper'), el('p', {}, question),
        el('details', {}, el('summary', {}, 'Compare your reasoning'), el('p', {}, answer))),
      check && evidenceCheck(l, check),
      el('div', { class: 'btnrow' },
        el('a', { class: 'btn primary', href: lessonHref(l.id, 'intuition') }, 'Open the simulator'),
        el('a', { class: 'btn ghost', href: lessonHref(l.id, 'check') }, 'Practice questions')));
  }

  function artifactPractice(example) {
    const panel = el('div', { class: 'artifact-practice' });
    const output = el('p', { class: 'artifact-result', role: 'status' });
    panel.append(el('h4', {}, example.title), el('p', { class: 'note' }, 'Sample artifact / ' + example.file),
      el('pre', { tabindex: '0', 'aria-label': example.file }, example.config), el('p', {}, example.prompt),
      el('div', { class: 'artifact-options', role: 'group', 'aria-label': example.title }, example.options.map((option, i) =>
        el('button', { class: 'btn', type: 'button', onclick: () => {
          output.textContent = (i === example.correct ? 'Correct. ' : 'Not quite. ') + example.reason;
        } }, option))), output,
      example.source ? el('a', { href: example.source, rel: 'noopener', target: '_blank' }, 'Official reference for the sample') : '');
    return panel;
  }

  function manifestAudit() {
    const key = 'sample-manifest';
    const label = el('label', { for: key }, 'Editable sample AndroidManifest.xml');
    const edit = el('textarea', { id: key, class: 'code manifest-input', rows: '6', spellcheck: 'false' });
    edit.value = AL.PERMISSION_FIXTURES[0].config.replace('</manifest>', '  <uses-permission android:name="android.permission.READ_CONTACTS" />\n</manifest>');
    const result = el('p', { class: 'artifact-result', role: 'status' });
    const verify = () => {
      const xml = new DOMParser().parseFromString(edit.value, 'application/xml');
      if (xml.querySelector('parsererror') || xml.documentElement.localName !== 'manifest') {
        result.textContent = 'Not verified: use well-formed XML with a manifest root.';
        return;
      }
      const approved = 'android.permission.ACCESS_FINE_LOCATION';
      const android = 'http://schemas.android.com/apk/res/android';
      const declarations = Array.from(xml.documentElement.children).filter((node) => /^uses-permission(?:-sdk-(?:23|m))?$/.test(node.localName));
      const names = declarations.map((node) => node.getAttributeNS(android, 'name'));
      if (names.some((name) => !name)) {
        result.textContent = 'Not verified: every permission declaration needs an Android name.';
        return;
      }
      const unexpected = [...new Set(names.filter((name) => name !== approved))];
      const missing = !names.includes(approved);
      const findings = [...(unexpected.length ? ['Unexpected: ' + unexpected.join(', ') + '.'] : []),
        ...(missing ? ['Missing: ' + approved + '.'] : [])];
      result.textContent = findings.length ? 'Fail. ' + findings.join(' ') : 'Pass for the sample policy: the approved permission is declared and no unexpected permissions were found. Effective grants have not been verified.';
    };
    return el('div', { class: 'artifact-practice' }, el('h4', {}, 'Review a manifest against a policy'),
      el('p', {}, 'For this exercise, only fine location is approved. Run the check, change the sample to match the policy, then run it again. This checks the source declaration, not permissions on a device.'),
      label, edit, el('button', { class: 'btn primary', type: 'button', onclick: verify }, 'Check declared permissions'), result);
  }

  function evidenceCheck(l, check) {
    const [artifact, claim, requirements, evidence, source] = check;
    const fixtures = l.id === 'sandbox' ? AL.PERMISSION_FIXTURES.slice(0, 2) : l.id === 'vhal' ? AL.PERMISSION_FIXTURES.slice(2) : [];
    return el('section', { class: 'evidence', id: l.id + '--evidence', 'aria-label': 'Evidence check' },
      el('h3', {}, 'Evidence check'), el('p', {}, claim),
      el('dl', {}, el('dt', {}, 'Inspect'), el('dd', {}, artifact),
        el('dt', {}, 'Pass when'), el('dd', {}, requirements),
        el('dt', {}, 'Record'), el('dd', {}, evidence)),
      source && el('a', { href: source, rel: 'noopener', target: '_blank' }, 'Official reference'),
      ...fixtures.map(artifactPractice), l.id === 'sandbox' && manifestAudit());
  }

  function chipsFor(ids) { return el('div', { class: 'chips' }, ids.map((id) => el('a', { class: 'chip', href: '#/lesson/' + id }, `${byId[id].index + 1}. ${byId[id].title}` + (isDone(id) ? ' ✓' : '')))); }
  function tsChips(ids) { return el('div', { class: 'chips' }, ids.map((id) => { const t = C.tara.rows.find((r) => r.id === id); return el('a', { class: 'chip ts', href: '#/tara', title: t.title }, `${id}: ${t.title} (risk ${t.risk})`); })); }

  function section(l, key, title, n, ...kids) { return el('section', { class: 'lsec', id: `${l.id}--${key}`, 'aria-labelledby': `${l.id}--${key}-h` }, el('h2', { id: `${l.id}--${key}-h` }, el('span', { class: 'secn' }, n + '.'), title), ...kids); }

  function lesson(id) {
    const l = byId[id]; const main = $('#main'); main.innerHTML = '';
    if (!l) { main.appendChild(el('p', {}, 'No such lesson. ', el('a', { href: '#/' }, 'Go home'))); return; }
    prog.lastLesson = l.id; try { localStorage.setItem(KEY, JSON.stringify(prog)); } catch (e) {}
    main.appendChild(el('div', { class: 'eyebrow' }, `Lesson ${l.index + 1} of ${LESSONS.length} · ${C.parts.find((p) => p.id === l.part).title}`));
    main.appendChild(el('h1', {}, l.title)); main.appendChild(el('p', { class: 'summary' }, l.summary));
    main.appendChild(fieldBrief(l));
    const toc = el('nav', { class: 'chips', 'aria-label': 'Sections of this lesson' }, SECTIONS.filter(([k]) => k !== 'cost' || l.cost).map(([k, t]) => el('a', { class: 'chip', href: `#/lesson/${l.id}/${k}` }, t)));
    main.appendChild(el('div', { class: 'reference-divider' }, el('p', { class: 'kicker' }, 'REFERENCE / PRACTICE'), el('p', { class: 'note' }, 'Go deeper with the original diagrams, simulator, standards, and scored questions.')));
    main.appendChild(el('details', { class: 'lesson-index' }, el('summary', {}, 'Jump to a detailed section'), toc));
    let n = 1;
    // 1 builds on
    main.appendChild(section(l, 'bridge', 'Builds on', n++, l.prereqs.length ? chipsFor(l.prereqs) : el('p', { class: 'note' }, 'Nothing: this is the starting point.'), el('div', { html: l.bridge }), l.tara.length ? el('div', {}, el('h3', {}, l.index < byId.tara.index ? 'Threats this lesson treats, from the course\'s running example (Aurora IVI)' : 'Threat scenarios from the running TARA that this lesson treats'), tsChips(l.tara)) : null));
    main.appendChild(section(l, 'motivation', 'Why it matters', n++, el('div', { class: 'lbody', html: l.motivation })));
    const intu = section(l, 'intuition', 'Intuition & simulator', n++, el('div', { class: 'lbody', html: l.intuition }));
    const wh = el('div', {}); intu.appendChild(wh);
    (l.widgets || []).forEach((w) => { const d = el('div', { 'data-widget': w }); wh.appendChild(d); try { AL.widgets[w](d); } catch (e) { d.appendChild(el('p', { class: 'bad werr' }, 'Simulator failed to start: ' + e.message)); console.error(e); } });
    if (l.tour && l.tour.length) {
      const tk = (i) => `${l.id}:${i}`;
      intu.appendChild(el('h3', {}, 'Guided tour'));
      intu.appendChild(el('ol', { class: 'tour' }, l.tour.map((t, i) => { const c = el('input', { type: 'checkbox', checked: !!prog.tour[tk(i)], 'aria-label': 'Tour step ' + (i + 1) + ' done' }); c.addEventListener('change', () => { prog.tour[tk(i)] = c.checked; save(); }); return el('li', {}, c, el('span', { html: t })); })));
    }
    if (l.selfcheck) intu.appendChild(el('div', { class: 'callout selfcheck', html: '<b>Check yourself (not scored):</b> ' + l.selfcheck }));
    main.appendChild(intu);
    main.appendChild(section(l, 'example', 'Worked examples', n++, ...l.examples.map((e) => el('div', { class: 'card', style: 'margin:12px 0' }, el('h3', { html: e.title }), el('div', { class: 'lbody', html: e.html }))), l.mistakes ? el('div', { class: 'callout mistakes', html: '<b>Common mistakes.</b> ' + l.mistakes }) : null));
    main.appendChild(section(l, 'formal', 'Formal statement & standards', n++, el('div', { class: 'lbody', html: l.formal })));
    if (l.cost) main.appendChild(section(l, 'cost', 'Cost to features & UX', n++, el('div', { class: 'callout cost lbody', html: l.cost })));
    const py = section(l, 'python', 'Python lab', n++, el('p', { class: 'note' }, 'Python runs in your browser (Pyodide). It starts when this section scrolls into view. Press Ctrl+Enter in a cell to run it.'));
    l.cells.forEach((c) => AL.codeCell(py, c, l.id));
    main.appendChild(py);
    const chk = section(l, 'check', 'Check your understanding', n++);
    const qs = C.questions[l.id] || []; const scoreEl = el('p', { class: 'note', 'aria-live': 'polite' }); chk.appendChild(scoreEl);
    const refresh = () => { const right = qs.filter((q) => prog.quiz[q.id]).length; const first = qs.filter((q) => prog.first[q.id] === true).length; scoreEl.textContent = `${right} of ${qs.length} answered correctly (${first} on the first try).` + (right === qs.length ? ' Lesson complete.' : ' Answer all correctly to complete the lesson.'); if (right === qs.length && !prog.done[l.id]) { prog.done[l.id] = true; save(); } };
    qs.forEach((q, i) => chk.appendChild(question(q, i, refresh))); refresh();
    main.appendChild(chk);
    main.appendChild(section(l, 'unlocks', 'What this unlocks', n++, el('p', { class: 'note' }, 'This section looks ahead: it may name ideas that the linked lessons teach.'), el('div', { class: 'fwd', html: l.unlocksText }), l.unlocks.length ? chipsFor(l.unlocks) : null, l.ahead ? el('div', { class: 'callout ahead', html: '<b>Looking ahead.</b> ' + l.ahead }) : null,
      el('h3', {}, 'Sources for this lesson'), el('ul', {}, l.sources.map((s) => { const S = C.sources[s]; return el('li', {}, el('a', { href: S.url, rel: 'noopener', target: '_blank' }, S.t), ` (${S.pub}; ${S.ver})`); })),
      el('div', { class: 'btnrow' }, l.index > 0 ? el('a', { class: 'btn', href: '#/lesson/' + LESSONS[l.index - 1].id }, '← ' + LESSONS[l.index - 1].title) : null, l.index < LESSONS.length - 1 ? el('a', { class: 'btn primary', href: '#/lesson/' + LESSONS[l.index + 1].id }, LESSONS[l.index + 1].title + ' →') : null)));
  }

  // Review links name the lesson and section only (finding A9): the target passage itself may contain the answer.
  AL.reviewLabel = (r) => {
    const i = C.lessons.findIndex((x) => x.id === r.lesson), l = C.lessons[i], s = SECTIONS.find(([k]) => k === r.section);
    return `Review: lesson ${i + 1}, ${l ? l.title : r.lesson}, section “${s ? s[1] : r.section}”`;
  };
  AL.reviewLink = (r) => r ? `<a class="review" href="#/lesson/${r.lesson}/${r.section}">${AL.esc(AL.reviewLabel(r))}</a>` : '';
  const reviewLink = AL.reviewLink;
  // numeric parser: 65,536 · 6.5e4 · 2^16 · 2**-24 · 1/256 · 12% (when the unit is %)
  AL.parseNumber = (s) => {
    let t = String(s).trim().replace(/\s+/g, '').replace(/(\d),(?=\d{3}\b)/g, '$1').replace(/[−–]/g, '-').replace(/×/g, '*');
    let pct = false; if (/%$/.test(t)) { pct = true; t = t.slice(0, -1); }
    if (!t || !/^[0-9eE+\-*/.^()]+$/.test(t) || /[eE]{2}/.test(t)) return { ok: false };
    t = t.replace(/\^/g, '**');
    try { const v = Function('"use strict"; return (' + t + ')')(); if (typeof v !== 'number' || !isFinite(v)) return { ok: false }; return { ok: true, value: v, pct }; } catch (e) { return { ok: false }; }
  };
  const close = (a, b, tol) => Math.abs(a - b) <= tol * Math.max(1, Math.abs(b)) || Math.abs(a - b) <= tol;

  function question(q, i, refresh) {
    const box = el('div', { class: 'q', id: 'q-' + q.id, 'data-qid': q.id });
    box.appendChild(el('div', { class: 'qhead' }, el('span', { class: 'tag' }, `Q${i + 1}`), el('span', { class: 'tag' }, q.kind), q.type === 'numeric' ? el('span', { class: 'tag' }, 'numeric') : null));
    box.appendChild(el('div', { class: 'qstem', html: q.stem }));
    const fb = el('div', { class: 'fb', 'aria-live': 'polite' });
    const record = (ok) => { if (prog.first[q.id] === undefined) prog.first[q.id] = ok; if (ok) prog.quiz[q.id] = true; save(); refresh(); };
    if (q.type === 'mc') {
      const opts = el('div', { class: 'opts', role: 'group', 'aria-label': 'Answer options' });
      q.options.forEach((o, k) => { const b = el('button', { class: 'btn opt', 'data-k': k }, String.fromCharCode(65 + k) + '. ', el('span', { html: o.text })); b.addEventListener('click', () => {
        opts.querySelectorAll('.opt').forEach((x) => x.classList.remove('right', 'wrong'));
        b.classList.add(o.correct ? 'right' : 'wrong');
        fb.innerHTML = o.correct ? `<span class="lab good">Correct.</span> ${o.why}` : `<span class="lab bad">Not quite.</span> ${o.why}<br><b>The misconception:</b> ${o.mis}<br>${reviewLink(o.review)}`;
        record(!!o.correct);
      }); opts.appendChild(b); });
      box.appendChild(opts);
      if (prog.quiz[q.id]) fb.innerHTML = '<span class="lab good">Answered correctly earlier.</span> Pick again to review the explanations.';
    } else {
      const inp = el('input', { type: 'text', inputmode: 'decimal', 'aria-label': 'Your numeric answer' + (q.unit ? ' in ' + q.unit : ''), placeholder: q.placeholder || 'e.g. 4096 or 2^12' });
      const btn = el('button', { class: 'btn primary small' }, 'Check');
      const go = () => {
        const p = AL.parseNumber(inp.value);
        if (!p.ok) { fb.innerHTML = '<span class="lab">Check the input format.</span> Type a number such as <code>4096</code>, <code>4.1e3</code>, <code>2^12</code> or <code>1/256</code>. This attempt was not counted.'; return; }
        const v = p.value;
        if (close(v, q.answer, q.tol)) { fb.innerHTML = `<span class="lab good">Correct.</span> ${q.why}`; record(true); return; }
        const w = (q.wrong || []).find((x) => close(v, x.value, q.tol));
        const mis = (x) => (x.mis ? `<br><b>The likely misconception:</b> ${x.mis}` : '');
        fb.innerHTML = w ? `<span class="lab bad">Not quite.</span> ${w.feedback}${mis(w)}<br>${reviewLink(w.review)}` : `<span class="lab bad">Not quite.</span> ${q.otherwise.feedback}${mis(q.otherwise)}<br>${reviewLink(q.otherwise.review)}`;
        record(false);
      };
      btn.addEventListener('click', go); inp.addEventListener('keydown', (e) => { if (e.key === 'Enter') go(); });
      box.appendChild(el('div', { class: 'numrow' }, inp, q.unit ? el('span', {}, q.unit) : null, btn));
      if (prog.quiz[q.id]) fb.innerHTML = '<span class="lab good">Answered correctly earlier.</span>';
    }
    box.appendChild(fb);
    return box;
  }

  // ---------- concept map: one row band per part, drawn at natural size (13px labels), scrolls horizontally ----------
  function conceptMap() {
    const main = $('#main'); main.innerHTML = '';
    main.appendChild(el('h1', {}, 'Concept map'));
    main.appendChild(el('p', { class: 'summary' }, 'Every lesson and the lessons it builds on. Green border: complete. Blue border: ready (all prerequisites complete). Hover or focus a lesson to highlight its connections; click or press Enter to open it.'));
    // finding A17: the map wraps each part into rows that fit the window (no sideways scroll at 1280 px), shows short titles
    // on up to 4 lines with the full title as a tooltip, and draws edges faintly with an option to show only the focused lesson's
    const NW = 196, NH = 80, GX = 22, GY = 56, PADX = 16, PADY = 36, ROWG = 28;
    const cs = getComputedStyle(main); const avail = Math.max(300, (main.clientWidth || 1000) - parseFloat(cs.paddingLeft || 0) - parseFloat(cs.paddingRight || 0) - 6);
    const cols = Math.max(1, Math.floor((avail - 2 * PADX + GX) / (NW + GX)));
    const pos = {}; const partY = []; let y = PADY;
    C.parts.forEach((p, pi) => { const ls = LESSONS.filter((l) => l.part === p.id); partY[pi] = y; y += 20; ls.forEach((l, k) => { const r = Math.floor(k / cols), c = k % cols; pos[l.id] = { x: PADX + c * (NW + GX), y: y + r * (NH + ROWG) }; }); y += Math.ceil(ls.length / cols) * (NH + ROWG) - ROWG + GY; });
    const Wd = PADX * 2 + Math.min(cols, Math.max(...C.parts.map((p) => LESSONS.filter((l) => l.part === p.id).length))) * (NW + GX) - GX, Ht = y - GY + 24;
    const NS = 'http://www.w3.org/2000/svg'; const mk = (t, a) => { const n = document.createElementNS(NS, t); for (const k in a) n.setAttribute(k, a[k]); return n; };
    const svg = mk('svg', { class: 'cmap', width: Wd, height: Ht, viewBox: `0 0 ${Wd} ${Ht}`, role: 'group', 'aria-label': 'Concept map of lessons' }); svg.style.width = Wd + 'px';
    C.parts.forEach((p, pi) => { const t = mk('text', { x: PADX, y: partY[pi] + 10, class: 'parttitle' }); t.textContent = p.title; svg.appendChild(t); });
    const edges = [];
    LESSONS.forEach((l) => l.prereqs.forEach((pr) => { const a = pos[pr], b = pos[l.id]; const x1 = a.x + NW / 2, y1 = a.y + NH, x2 = b.x + NW / 2, y2 = b.y; const sameRow = a.y === b.y; const d = sameRow ? `M${a.x + NW},${a.y + NH / 2} L${b.x},${b.y + NH / 2}` : `M${x1},${y1} C${x1},${y1 + 34} ${x2},${y2 - 34} ${x2},${y2}`; const e = mk('path', { d, class: 'e', 'data-from': pr, 'data-to': l.id }); svg.appendChild(e); edges.push(e); }));
    LESSONS.forEach((l) => {
      const g = mk('g', { class: 'n' + (isDone(l.id) ? ' done' : ready(l) ? ' ready' : ''), tabindex: 0, role: 'link', 'aria-label': `${l.index + 1}. ${l.title}${isDone(l.id) ? ', complete' : ''}. Builds on: ${l.prereqs.map((p) => byId[p].title).join(', ') || 'nothing'}`, 'data-id': l.id, transform: `translate(${pos[l.id].x},${pos[l.id].y})` });
      g.appendChild(mk('rect', { width: NW, height: NH, rx: 10 }));
      const tip = mk('title', {}); tip.textContent = `${l.index + 1}. ${l.title}`; g.appendChild(tip);
      const short = `${l.index + 1}. ${l.title.replace(/\s*\([^)]*\)\s*/g, ' ').trim()}`;
      const words = short.split(' '); let line = '', lines = []; words.forEach((w) => { if ((line + ' ' + w).trim().length > 23) { lines.push(line.trim()); line = w; } else line += ' ' + w; }); lines.push(line.trim());
      if (lines.length > 4) { lines = lines.slice(0, 4); lines[3] = lines[3].replace(/\s*\S*$/, '') + ' …'; }
      lines.forEach((t, i) => { const tx = mk('text', { x: 10, y: 20 + i * 16 }); tx.textContent = t; g.appendChild(tx); });
      const hl = (on) => edges.forEach((e) => e.classList.toggle('hl', on && (e.dataset.from === l.id || e.dataset.to === l.id)));
      g.addEventListener('mouseenter', () => hl(true)); g.addEventListener('mouseleave', () => hl(false)); g.addEventListener('focus', () => hl(true)); g.addEventListener('blur', () => hl(false));
      g.addEventListener('click', () => { location.hash = '#/lesson/' + l.id; }); g.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); location.hash = '#/lesson/' + l.id; } });
      svg.appendChild(g);
    });
    main.appendChild(AL.check('Show only the connections of the lesson under the pointer or keyboard focus', false, (v) => svg.classList.toggle('focusonly', v)));
    main.appendChild(el('div', { class: 'cmapwrap', tabindex: 0, 'aria-label': 'Concept map, scrollable' }, svg));
    if (!AL._mapResize) { AL._mapResize = true; let t; window.addEventListener('resize', () => { clearTimeout(t); t = setTimeout(() => { if (location.hash.startsWith('#/map')) conceptMap(); }, 200); }); }
    main.appendChild(el('h2', {}, 'The same map as a list'));
    main.appendChild(el('ul', {}, LESSONS.map((l) => el('li', {}, el('a', { href: '#/lesson/' + l.id }, `${l.index + 1}. ${l.title}`), l.prereqs.length ? ' builds on ' + l.prereqs.map((p) => byId[p].index + 1 + '. ' + byId[p].title).join(', ') : ' (start)'))));
  }

  function taraPage() {
    const main = $('#main'); main.innerHTML = '';
    main.appendChild(el('h1', {}, 'The running TARA: Aurora IVI'));
    main.appendChild(el('p', { class: 'summary' }, C.tara.item));
    main.appendChild(el('p', { class: 'note', html: 'Built in <a href="#/lesson/tara">lesson 6</a>, treated control by control, and closed in the <a href="#/lesson/capstone">capstone</a>. Ratings are the course\'s worked example, not data about any real product.' }));
    main.appendChild(el('h2', {}, 'Assets'));
    main.appendChild(el('div', { class: 'tablewrap' }, el('table', { class: 'tbl' }, el('tr', {}, el('th', {}, 'ID'), el('th', {}, 'Asset'), el('th', {}, 'Properties to protect')), ...Object.entries(C.tara.assets).map(([k, [n, p]]) => el('tr', {}, el('td', {}, k), el('td', {}, n), el('td', {}, p))))));
    main.appendChild(el('h2', {}, 'Risk matrix used in this course'));
    main.appendChild(el('div', { class: 'tablewrap' }, el('table', { class: 'tbl' }, el('tr', {}, el('th', {}, 'Impact \\ feasibility'), ...AL.logic.FEAS.map((f) => el('th', {}, f))), ...AL.logic.IMPACT.map((imp, i) => el('tr', {}, el('th', {}, imp), ...AL.logic.MATRIX[i].map((v) => el('td', {}, String(v))))))));
    main.appendChild(el('h2', {}, 'Threat scenarios'));
    main.appendChild(el('div', { class: 'tablewrap' }, el('table', { class: 'tbl' }, el('tr', {}, ...['ID', 'Threat scenario', 'Asset', 'STRIDE', 'Damage', 'Impact', 'Feasibility', 'Risk', 'Treated in'].map((h) => el('th', {}, h))), ...C.tara.rows.map((r) => el('tr', { id: 'ts-' + r.id }, el('td', {}, r.id), el('td', {}, r.title), el('td', {}, r.asset), el('td', {}, r.stride), el('td', {}, `${r.damage} (${r.category})`), el('td', {}, r.impact), el('td', {}, r.feas), el('td', {}, String(r.risk)), el('td', {}, ...r.lessons.concat(['capstone']).map((id) => el('a', { class: 'chip', href: '#/lesson/' + id }, byId[id].index + 1 + '. ' + byId[id].title))))))));
  }

  function glossary() {
    const main = $('#main'); main.innerHTML = '';
    main.appendChild(el('h1', {}, 'Glossary')); main.appendChild(el('p', { class: 'summary' }, 'Every term, the lesson that first teaches it, and a one-line definition. The course is checked automatically so that no lesson uses a term before the lesson that teaches it.'));
    const g = [...C.glossary].sort((a, b) => a.term.localeCompare(b.term));
    main.appendChild(el('div', { class: 'tablewrap' }, el('table', { class: 'tbl' }, el('tr', {}, el('th', {}, 'Term'), el('th', {}, 'Meaning'), el('th', {}, 'Taught in')), ...g.map((t) => el('tr', {}, el('td', {}, el('b', {}, t.term)), el('td', {}, t.def), el('td', {}, el('a', { href: `#/lesson/${t.lesson}` }, `${byId[t.lesson].index + 1}. ${byId[t.lesson].title}`)))))));
  }

  function sandbox() {
    const main = $('#main'); main.innerHTML = '';
    main.appendChild(el('h1', {}, 'Python sandbox')); main.appendChild(el('p', { class: 'summary' }, 'A free cell. The standard library (hashlib, hmac, json, xml) and the cryptography package are available.'));
    AL.codeCell(main, { title: 'Scratch', code: 'import hashlib, hmac\nkey = bytes(16)  # all-zero demo key: never do this outside a sandbox\ntag = hmac.new(key, b"unlock door 1", "sha256").hexdigest()\nprint(tag[:16])' }, 'sandbox');
  }

  function research() {
    const main = $('#main'); main.innerHTML = '';
    main.appendChild(el('h1', {}, 'Sources and research notes'));
    const tw = el('div', { class: 'tablewrap' }, el('table', { class: 'tbl' }, el('tr', {}, el('th', {}, 'Source'), el('th', {}, 'Version / date'), el('th', {}, 'Used for')), ...Object.entries(C.sources).map(([id, s]) => el('tr', { id: 'src-' + id }, el('td', {}, el('a', { href: s.url, rel: 'noopener', target: '_blank' }, s.t), el('br'), el('span', { class: 'note' }, s.pub)), el('td', {}, s.ver), el('td', {}, el('ul', {}, s.facts.map((f) => el('li', {}, f))))))));
    main.appendChild(el('p', { class: 'note', html: 'Every source was fetched on ' + C.checked + '. The full method notes are in <a href="RESEARCH.md">RESEARCH.md</a>.' }));
    main.appendChild(tw);
  }

  function scrollToId(eid) { const t = document.getElementById(eid); if (t) { t.scrollIntoView({ block: 'start' }); t.classList.add('flash'); setTimeout(() => t.classList.remove('flash'), 1600); } }
  let currentLesson = null;
  function route() {
    const h = location.hash || '#/'; const [, page, arg, sec] = h.split('/');
    setMenu(false);
    if (page === 'lesson' && arg === currentLesson && $('#main .lsec')) { renderSidebar(); if (sec) scrollToId(arg + '--' + sec); else window.scrollTo(0, 0); return; }
    currentLesson = page === 'lesson' ? arg : null;
    if (page === 'lesson') lesson(arg); else if (page === 'config') configIndex(); else if (page === 'map') conceptMap(); else if (page === 'tara') taraPage(); else if (page === 'glossary') glossary(); else if (page === 'sandbox') sandbox(); else if (page === 'research') research(); else home();
    renderSidebar(); window.scrollTo(0, 0);
    // wide tables scroll inside their own region, which must be reachable by keyboard
    const used = new Set(); // finding A19: each scrolling table region gets a unique name (axe landmark-unique)
    $('#main').querySelectorAll('table').forEach((t) => { let w = t.closest('.tablewrap'); if (!w) { w = el('div', { class: 'tablewrap' }); t.parentNode.insertBefore(w, t); w.appendChild(t); } w.tabIndex = 0; w.setAttribute('role', 'region'); if (!w.getAttribute('aria-label')) { let h = w.previousElementSibling; while (h && !/^H[1-6]$/.test(h.tagName)) h = h.previousElementSibling; const base = (h ? h.textContent.trim() + ': ' : '') + 'table (scrolls sideways on small screens)'; let lab = base, k = 2; while (used.has(lab)) lab = `${base}, ${k++}`; used.add(lab); w.setAttribute('aria-label', lab); } });
    $('#main').querySelectorAll('pre, .readout').forEach((p) => { if (p.tagName !== 'PRE' && !/auto|scroll/.test(getComputedStyle(p).overflowX)) return; if (!p.hasAttribute('tabindex')) { p.tabIndex = 0; if (!p.getAttribute('aria-label')) p.setAttribute('aria-label', p.tagName === 'PRE' ? 'Code or output (scrollable)' : 'Simulator readout'); if (p.tagName !== 'PRE' && !p.getAttribute('role')) p.setAttribute('role', 'group'); } });
    if (page === 'lesson' && sec) requestAnimationFrame(() => scrollToId(arg + '--' + sec));
    document.title = (page === 'lesson' && byId[arg] ? byId[arg].title + ' · ' : page === 'config' ? 'Config and permissions · ' : '') + 'AAOS Security Lab';
  }
  const compact = matchMedia('(max-width: 900px)');
  function setMenu(open) {
    const menu = $('#menu');
    const drawer = $('#lesson-drawer');
    const visible = compact.matches && open;
    if (!visible && compact.matches && drawer.contains(document.activeElement)) menu.focus();
    document.body.classList.toggle('navopen', visible);
    menu.setAttribute('aria-expanded', String(visible));
    drawer.inert = compact.matches && !visible;
  }
  window.addEventListener('hashchange', route);
  document.addEventListener('DOMContentLoaded', () => {
    let theme = 'dark'; try { theme = localStorage.getItem('aaos-security-lab-theme') || (matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark'); } catch (e) {}
    document.documentElement.dataset.theme = theme;
    $('#theme').addEventListener('click', () => { const t = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark'; document.documentElement.dataset.theme = t; try { localStorage.setItem('aaos-security-lab-theme', t); } catch (e) {} });
    $('#search').addEventListener('input', (e) => renderSidebar(e.target.value.toLowerCase()));
    $('#menu').addEventListener('click', () => {
      const open = !document.body.classList.contains('navopen');
      setMenu(open); if (open) $('#search').focus();
    });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && document.body.classList.contains('navopen')) setMenu(false); });
    compact.addEventListener('change', () => setMenu(false));
    $('#reset').addEventListener('click', () => { if (confirm('Reset all saved progress in this browser?')) { try { localStorage.removeItem(KEY); localStorage.removeItem('aaos-security-lab-tara-v1'); } catch (e) {} location.reload(); } });
    route();
  });
})(window.AL);
