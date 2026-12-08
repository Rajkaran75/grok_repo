/* Small DOM helpers shared by every script. */
(function () {
  const AL = (window.AL = window.AL || {});
  AL.el = function el(tag, attrs, ...kids) {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v === null || v === undefined || v === false) continue;
      if (k === 'html') n.innerHTML = v;
      else if (k === 'text') n.textContent = v;
      else if (k.startsWith('on') && typeof v === 'function') n.addEventListener(k.slice(2), v);
      else if (k === 'class') n.className = v;
      else n.setAttribute(k, v === true ? '' : v);
    }
    for (const c of kids.flat()) if (c !== null && c !== undefined && c !== false) n.appendChild(typeof c === 'string' ? document.createTextNode(c) : c);
    return n;
  };
  AL.esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  AL.widgets = AL.widgets || {};
  // a labelled range slider that calls onChange(value)
  AL.slider = (label, min, max, step, value, onChange, fmt) => {
    const id = 'r' + Math.random().toString(36).slice(2, 9);
    const out = AL.el('output', { for: id, class: 'mono' });
    const inp = AL.el('input', { type: 'range', id, min, max, step, value, 'aria-label': label });
    const show = () => { out.textContent = fmt ? fmt(+inp.value) : inp.value; };
    inp.addEventListener('input', () => { show(); onChange(+inp.value); });
    show();
    const wrap = AL.el('div', { class: 'wrow' }, AL.el('label', { for: id }, label + ': '), inp, out);
    wrap.input = inp; wrap.set = (v) => { inp.value = v; show(); };
    return wrap;
  };
  AL.select = (label, options, value, onChange) => {
    const id = 's' + Math.random().toString(36).slice(2, 9);
    const s = AL.el('select', { id, 'aria-label': label }, options.map(([v, t]) => AL.el('option', { value: v, selected: v === value }, t)));
    s.addEventListener('change', () => onChange(s.value));
    const wrap = AL.el('div', { class: 'wrow' }, AL.el('label', { for: id }, label + ': '), s); wrap.sel = s; return wrap;
  };
  AL.check = (label, checked, onChange) => {
    const id = 'c' + Math.random().toString(36).slice(2, 9);
    const c = AL.el('input', { type: 'checkbox', id, checked });
    c.addEventListener('change', () => onChange(c.checked));
    const l = AL.el('label', { for: id, class: 'chk' }, c, AL.el('span', {}, label)); l.box = c; return l;
  };
  AL.bar = (label, frac, valText, cls) => AL.el('div', { class: 'barrow' }, AL.el('span', {}, label), AL.el('div', { class: 'track' }, AL.el('div', { class: 'fill ' + (cls || ''), style: `width:${Math.max(0, Math.min(1, frac)) * 100}%` })), AL.el('span', { class: 'mono' }, valText));
})();
