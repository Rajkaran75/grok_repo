/* In-browser Python (Pyodide + NumPy, matplotlib on demand) and runnable code cells. */
(function (LA) {
  const PYODIDE_URL = 'https://cdn.jsdelivr.net/pyodide/v314.0.8/full/';
  let readyPromise = null; const status = (s, cls) => { const p = document.getElementById('pystatus'); if (p) { p.textContent = s; p.className = 'pill ' + (cls || ''); } };
  LA.py = {
    load() {
      if (readyPromise) return readyPromise;
      status('Python: loading…', 'busy');
      readyPromise = (async () => {
        if (!window.loadPyodide) await new Promise((res, rej) => { const s = document.createElement('script'); s.src = PYODIDE_URL + 'pyodide.js'; s.onload = res; s.onerror = () => rej(new Error('Could not load Pyodide from CDN (are you offline?)')); document.head.appendChild(s); });
        const py = await loadPyodide({ indexURL: PYODIDE_URL });
        await py.loadPackage('numpy');
        await py.runPythonAsync(`
import sys, io, base64
def _lab_figs():
    if 'matplotlib.pyplot' not in sys.modules: return []
    import matplotlib.pyplot as plt
    out = []
    for n in plt.get_fignums():
        buf = io.BytesIO(); plt.figure(n).savefig(buf, format='png', dpi=90, bbox_inches='tight'); out.append(base64.b64encode(buf.getvalue()).decode())
    plt.close('all'); return out
`);
        status('Python ready · NumPy ' + py.runPython('import numpy; numpy.__version__'), 'ok');
        LA.py.instance = py; return py;
      })().catch((e) => { status('Python failed to load', 'bad'); readyPromise = null; throw e; });
      return readyPromise;
    },
    async run(code, nsKey = 'global') {
      const py = await LA.py.load();
      LA.py.ns = LA.py.ns || {}; if (!LA.py.ns[nsKey]) LA.py.ns[nsKey] = py.globals.get('dict')();
      const ns = LA.py.ns[nsKey]; let out = '';
      py.setStdout({ batched: (s) => (out += s + '\n') }); py.setStderr({ batched: (s) => (out += s + '\n') });
      let error = null, figs = []; const quiet = { messageCallback: () => {}, errorCallback: (m) => (out += m + '\n') };
      try {
        if (/matplotlib|pyplot/.test(code)) { await py.loadPackage('matplotlib', quiet); await py.runPythonAsync("import matplotlib\nmatplotlib.use('Agg')"); }
        await py.loadPackagesFromImports(code, quiet);
        const r = await py.runPythonAsync(code, { globals: ns });
        if (r !== undefined && r !== null) { out += String(r.toString ? r.toString() : r) + '\n'; if (r.destroy) r.destroy(); }
      } catch (e) { error = String(e.message || e).split('\n').filter((l) => !/^\s*File "\/lib\/python/.test(l)).join('\n'); }
      try { figs = py.globals.get('_lab_figs')().toJs(); } catch (e) { figs = []; }
      return { out, error, figs };
    },
  };

  // A code cell: editor + run/reset/check/solution
  LA.codeCell = (host, cell, nsKey) => {
    const box = LA.el('div', { class: 'cell' + (cell.check ? ' exercise' : '') });
    box.appendChild(LA.el('div', { class: 'cell-head' }, LA.el('span', { class: 'cell-tag' }, cell.check ? '🧪 Exercise' : '🐍 Python'), LA.el('span', { class: 'cell-title', html: cell.title || '' })));
    if (cell.prompt) box.appendChild(LA.el('div', { class: 'cell-prompt', html: cell.prompt }));
    let predIn = null;
    if (cell.predict) { predIn = LA.el('input', { type: 'text', class: 'predict-in', placeholder: 'Type your prediction, then run…', 'aria-label': 'Your prediction' }); box.appendChild(LA.el('div', { class: 'predict' }, LA.el('span', { class: 'predict-lab' }, '🤔 Predict before you run: '), LA.el('span', {}, cell.predict), predIn)); }
    const ta = LA.el('textarea', { class: 'code', spellcheck: 'false', 'aria-label': 'Python code editor' + (cell.title ? ': ' + cell.title.replace(/<[^>]+>/g, '') : '') + '. Tab indents; press Escape then Tab to leave the editor; Ctrl+Enter runs.', rows: Math.min(22, cell.code.split('\n').length + 1) }); ta.value = cell.code;
    ta.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') { ta.dataset.esc = '1'; return; }
      if (e.key === 'Tab' && !ta.dataset.esc && !e.shiftKey) { e.preventDefault(); const s = ta.selectionStart; ta.setRangeText('    ', s, ta.selectionEnd, 'end'); }
      if (e.key !== 'Shift') delete ta.dataset.esc;
      if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); runBtn.click(); }
    });
    box.appendChild(ta);
    const outEl = LA.el('pre', { class: 'cell-out', 'aria-live': 'polite' });
    const runBtn = LA.el('button', { class: 'btn primary', onclick: async () => {
      runBtn.disabled = true; outEl.textContent = LA.py.instance ? 'Running…' : 'Loading Python (first run downloads ~10 MB, then it is cached)…'; outEl.className = 'cell-out';
      try {
        const r = await LA.py.run(ta.value, nsKey); outEl.textContent = (r.out || '') + (r.error ? '\n' + r.error : ''); if (!r.out && !r.error && !r.figs.length) outEl.textContent = '(ran with no output)';
        if (r.error) outEl.classList.add('err');
        r.figs.forEach((b64) => outEl.appendChild(LA.el('img', { src: 'data:image/png;base64,' + b64, class: 'fig', alt: 'matplotlib figure produced by this cell' })));
        if (predIn && predIn.value.trim()) outEl.prepend(LA.el('div', { class: 'predict-echo' }, 'You predicted: ' + predIn.value.trim() + ' — compare with the output below.'));
        if (cell.check && !r.error) { const c = await LA.py.run(cell.check, nsKey); const ok = !c.error; outEl.appendChild(LA.el('div', { class: ok ? 'check ok' : 'check bad' }, ok ? '✓ Check passed — ' + (c.out.trim() || 'nice work!') : '✗ Not yet: ' + c.error.split('\n').filter(Boolean).slice(-1)[0])); if (ok) LA.app && LA.app.markExercise(cell.id); }
      } catch (e) { outEl.textContent = (LA.py.instance ? '' : 'Python could not start in this browser: ') + String(e.message || e) + (LA.py.instance ? '' : '\nEverything else on this page (playgrounds, questions, progress) still works. Check your connection and press Run again to retry; Pyodide needs a modern browser with WebAssembly.'); outEl.classList.add('err'); }
      runBtn.disabled = false;
    } }, '▶ Run');
    const btns = [runBtn, LA.el('button', { class: 'btn', onclick: () => { ta.value = cell.code; outEl.textContent = ''; } }, 'Reset')];
    if (cell.solution) btns.push(LA.el('button', { class: 'btn ghost', onclick: () => { ta.value = cell.solution; } }, 'Show solution'));
    box.appendChild(LA.el('div', { class: 'btnrow' }, ...btns, LA.el('span', { class: 'hint' }, 'Ctrl/⌘+Enter to run')));
    box.appendChild(outEl); host.appendChild(box);
    return { ta, run: () => runBtn.click(), out: outEl };
  };
})(window.LA);
