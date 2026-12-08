/* In-browser Python (Pyodide) and runnable code cells with messaged exercise checks. */
(function (AL) {
  const PYODIDE_URL = 'https://cdn.jsdelivr.net/pyodide/v314.0.8/full/';
  const PYODIDE_SRI = 'sha384-0Tw0jFeRF+UzB1HbzjzDi5ZNMyMclQPHmYkEquv9V+lAj/rZBHxu1c35Uq28kDPo';
  const PRELUDE = `
class LabCheck(Exception):
    """Raised by exercise checks with a message that names the likely mistake."""
def expect(cond, msg):
    if not cond:
        raise LabCheck(msg)

import ast as _ast
def uses_call(name, src=None):
    """True if the learner's code really calls name (as f(...) or x.f(...)); comments and strings do not count."""
    try:
        tree = _ast.parse(src if src is not None else _src)
    except SyntaxError:
        return False
    for n in _ast.walk(tree):
        if isinstance(n, _ast.Call):
            f = n.func
            if (isinstance(f, _ast.Name) and f.id == name) or (isinstance(f, _ast.Attribute) and f.attr == name):
                return True
    return False
`;
  let readyPromise = null;
  const status = (s, cls) => { const p = document.getElementById('pystatus'); if (p) { p.textContent = s; p.className = 'pill ' + (cls || ''); } };
  AL.py = {
    load() {
      if (readyPromise) return readyPromise;
      status('Python: loading…', 'busy');
      readyPromise = (async () => {
        if (!window.loadPyodide) await new Promise((res, rej) => { const s = document.createElement('script'); s.src = PYODIDE_URL + 'pyodide.js'; s.integrity = PYODIDE_SRI; s.crossOrigin = 'anonymous'; s.onload = res; s.onerror = () => rej(new Error('Could not load Python (Pyodide) from cdn.jsdelivr.net. Are you offline or is a content blocker on? Every simulator and question still works without it.')); document.head.appendChild(s); });
        const py = await loadPyodide({ indexURL: PYODIDE_URL });
        await py.runPythonAsync(PRELUDE);
        status('Python ready · ' + py.runPython('import sys; sys.version.split()[0]'), 'ok');
        AL.py.instance = py; return py;
      })().catch((e) => { status('Python failed to load', 'bad'); readyPromise = null; throw e; });
      return readyPromise;
    },
    async newNs(extra) {
      const py = await AL.py.load(); const ns = py.globals.get('dict')();
      ns.set('LabCheck', py.globals.get('LabCheck')); ns.set('expect', py.globals.get('expect'));
      if (extra) for (const [k, v] of Object.entries(extra)) ns.set(k, v);
      return ns;
    },
    async exec(code, ns) {
      const py = await AL.py.load();
      let out = ''; py.setStdout({ batched: (s) => (out += s + '\n') }); py.setStderr({ batched: (s) => (out += s + '\n') });
      let error = null, kind = null;
      const quiet = { messageCallback: () => {}, errorCallback: (m) => (out += m + '\n') };
      try {
        await py.loadPackagesFromImports(code, quiet);
        const r = await py.runPythonAsync(code, { globals: ns });
        if (r !== undefined && r !== null) { out += String(r) + '\n'; if (r.destroy) r.destroy(); }
      } catch (e) {
        const msg = String(e.message || e);
        const lines = msg.split('\n').filter((l) => l.trim());
        const last = lines[lines.length - 1] || msg;
        kind = (last.match(/^(\w+(?:\.\w+)*):/) || [])[1] || 'Error';
        if (/LabCheck$/.test(kind)) { kind = 'LabCheck'; error = last.replace(/^[\w.]*LabCheck:\s*/, ''); }
        else { const ln = [...msg.matchAll(/File "<exec>", line (\d+)/g)].map((m) => m[1]).pop(); error = last + (ln ? ` (line ${ln})` : ''); }
      }
      return { out, error, kind };
    },
    // demos share one namespace per lesson; exercises get a fresh namespace each run
    async run(code, nsKey) {
      AL.py.ns = AL.py.ns || {};
      if (!AL.py.ns[nsKey]) AL.py.ns[nsKey] = await AL.py.newNs();
      return AL.py.exec(code, AL.py.ns[nsKey]);
    },
    // finding A14: the check runs in a copy of the learner's namespace with fresh, protected expect/LabCheck/uses_call,
    // so redefining expect (or LabCheck) in the learner's code cannot make a check pass
    async runExercise(src, check) {
      const ns = await AL.py.newNs({ _src: src });
      const r = await AL.py.exec(src, ns);
      if (r.error) return Object.assign(r, { stage: 'code' });
      // Re-create expect/LabCheck/uses_call from PRELUDE inside the check's namespace for every run (retest B2): taking
      // them from py.globals is not enough, because learner code can `import __main__` and replace or patch them there.
      const cns = ns.copy();
      const pre = await AL.py.exec(PRELUDE, cns);
      if (pre.error) return { out: r.out + pre.out, error: pre.error, kind: pre.kind, stage: 'check' };
      cns.set('_src', src);
      const c = await AL.py.exec(check, cns);
      return { out: r.out + c.out, error: c.error, kind: c.kind, stage: 'check' };
    },
  };

  const link = (r) => AL.reviewLink(r);

  // A code cell. cell = {title, prompt, predict, code} or exercise {id, title, prompt, starter, solution, check, hints, review}
  AL.codeCell = (host, cell, nsKey) => {
    const isEx = !!cell.check;
    const box = AL.el('div', { class: 'cell' + (isEx ? ' exercise' : ''), 'data-cell': cell.id || '' });
    box.appendChild(AL.el('div', { class: 'cell-head' }, AL.el('span', { class: 'cell-tag' }, isEx ? '🧪 Exercise' : '🐍 Python'), AL.el('span', { class: 'cell-title' }, cell.title || '')));
    if (cell.prompt) box.appendChild(AL.el('div', { class: 'cell-prompt', html: cell.prompt }));
    let predIn = null;
    if (cell.predict) { predIn = AL.el('input', { type: 'text', placeholder: 'Type your prediction, then run…', 'aria-label': 'Your prediction' }); box.appendChild(AL.el('div', { class: 'predict' }, AL.el('strong', {}, '🤔 Predict first: '), AL.el('span', {}, cell.predict), predIn)); }
    const ta = AL.el('textarea', { class: 'code', spellcheck: 'false', 'aria-label': 'Python code for ' + (cell.title || 'cell') + '. Tab indents; press Escape then Tab to leave the editor.' });
    ta.value = isEx ? cell.starter : cell.code;
    ta.rows = Math.min(26, ta.value.split('\n').length + 1);
    let escaped = false; ta.addEventListener('blur', () => { escaped = false; });
    ta.addEventListener('keydown', (e) => { if (e.key === 'Escape') { escaped = true; return; } if (e.key === 'Tab' && !e.shiftKey && !escaped) { e.preventDefault(); const s = ta.selectionStart; ta.setRangeText('    ', s, ta.selectionEnd, 'end'); } if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); runBtn.click(); } });
    box.appendChild(ta);
    const out = AL.el('pre', { class: 'cell-out', 'aria-live': 'polite' });
    const fb = AL.el('div', { class: 'feedback', 'aria-live': 'polite' });
    const runBtn = AL.el('button', { class: 'btn primary small' }, isEx ? '▶ Run & check' : '▶ Run');
    const resetBtn = AL.el('button', { class: 'btn small ghost' }, '↺ Reset code');
    const actions = AL.el('div', { class: 'cell-actions' }, runBtn, resetBtn);
    let hintList = null, hintBtn = null, shown = 0;
    if (isEx && cell.hints && cell.hints.length) {
      hintList = AL.el('ol', { class: 'hints' });
      hintBtn = AL.el('button', { class: 'btn small' }, `💡 Hint 1 of ${cell.hints.length}`);
      hintBtn.addEventListener('click', () => { if (shown < cell.hints.length) { hintList.appendChild(AL.el('li', { html: cell.hints[shown] })); shown++; } hintBtn.textContent = shown < cell.hints.length ? `💡 Hint ${shown + 1} of ${cell.hints.length}` : 'All hints shown'; hintBtn.disabled = shown >= cell.hints.length; });
      actions.appendChild(hintBtn);
    }
    box.appendChild(actions); box.appendChild(out); box.appendChild(fb);
    if (hintList) box.appendChild(hintList);
    if (isEx) { // non-destructive solution: shown below, never overwrites the learner's code
      const det = AL.el('details', { class: 'solution' }, AL.el('summary', {}, 'Show a reference solution (your code stays as it is)'), AL.el('pre', {}, cell.solution));
      box.appendChild(det);
    }
    resetBtn.addEventListener('click', () => { ta.value = isEx ? cell.starter : cell.code; out.textContent = ''; fb.textContent = ''; fb.className = 'feedback'; });
    runBtn.addEventListener('click', async () => {
      runBtn.disabled = true; out.textContent = 'Running…'; fb.textContent = ''; fb.className = 'feedback';
      try {
        let r;
        if (isEx) {
          r = await AL.py.runExercise(ta.value, cell.check);
        } else r = await AL.py.run(ta.value, nsKey);
        out.textContent = (predIn && predIn.value ? `Your prediction: ${predIn.value}\n---\n` : '') + (r.out || (r.error ? '' : '(no output)'));
        if (isEx) {
          if (!r.error) { fb.className = 'feedback pass'; fb.innerHTML = '✓ <strong>Passed.</strong> ' + (cell.success || 'Every check passed.'); if (AL.app) AL.app.markExercise(cell.id); }
          else if (r.kind === 'LabCheck' && r.stage === 'check') { fb.className = 'feedback fail'; fb.innerHTML = '✗ <strong>Not yet:</strong> ' + AL.esc(r.error) + '<br>' + link(cell.review) + (hintBtn && shown === 0 ? '<br>Stuck? Press 💡 Hint.' : ''); }
          else { fb.className = 'feedback fail'; fb.innerHTML = (r.stage === 'check' ? '✗ <strong>The checks could not run because something your code should define is missing or has the wrong type:</strong> ' : '✗ <strong>Your code raised an error before the checks ran:</strong> ') + ' <code>' + AL.esc(r.error) + '</code><br>Fix that first (look at the line number), then run again.'; }
        } else if (r.error) { out.textContent += '\n' + r.error; }
      } catch (e) { out.textContent = String(e.message || e); }
      runBtn.disabled = false;
    });
    // lazy-start Python when a cell comes near the viewport
    if ('IntersectionObserver' in window) { const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { io.disconnect(); AL.py.load().catch(() => {}); } }, { rootMargin: '300px' }); io.observe(box); }
    host.appendChild(box);
    return box;
  };
})(window.AL);
