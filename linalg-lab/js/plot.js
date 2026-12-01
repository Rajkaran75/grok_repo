/* Canvas helpers: Plane2D (draggable 2D plane), View3D (rotatable 3D view), and small UI builders. */
(function (LA) {
  const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  LA.color = (k) => css('--' + k) || '#888';

  class Plane2D {
    constructor(host, opts = {}) {
      this.opts = Object.assign({ range: 5, height: 380, grid: true }, opts);
      this.canvas = document.createElement('canvas');
      this.canvas.className = 'plane';
      this.canvas.style.height = this.opts.height + 'px';
      host.appendChild(this.canvas);
      this.ctx = this.canvas.getContext('2d');
      this.handles = []; this.drag = null; this.onDraw = null; this.canvas._plane = this;
      this.resize = this.resize.bind(this);
      new ResizeObserver(this.resize).observe(this.canvas);
      this.canvas.addEventListener('pointerdown', (e) => this.down(e));
      this.canvas.addEventListener('pointermove', (e) => this.move(e));
      window.addEventListener('pointerup', () => { this.drag = null; });
      // keyboard access: Tab to the plot, Enter/Space picks the next draggable point, arrows move it (Shift = bigger steps)
      this.kbd = 0; this.canvas.tabIndex = 0; this.canvas.setAttribute('role', 'application');
      this.canvas.setAttribute('aria-label', (opts.label || 'Interactive plot') + '. Keyboard: Enter selects the next draggable point, arrow keys move it, Shift+arrow moves faster.');
      this.canvas.addEventListener('focus', () => this.draw()); this.canvas.addEventListener('blur', () => this.draw());
      this.canvas.addEventListener('keydown', (e) => {
        const hs = this.handles.filter((h) => h.visible !== false); if (!hs.length) return;
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); this.kbd = (this.kbd + 1) % hs.length; this.draw(); return; }
        const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[e.key]; if (!d) return;
        e.preventDefault(); const h = hs[this.kbd % hs.length], st = e.shiftKey ? 0.5 : 0.1, [x, y] = h.get();
        h.set(Math.round((x + d[0] * st) * 10) / 10, Math.round((y + d[1] * st) * 10) / 10); this.draw(); if (this.onChange) this.onChange();
      });
      this.resize();
    }
    resize() {
      const r = this.canvas.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
      this.w = Math.max(r.width, 50); this.h = Math.max(r.height, 50);
      this.canvas.width = this.w * dpr; this.canvas.height = this.h * dpr;
      this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      this.s = Math.min(this.w, this.h) / (2 * this.opts.range);
      this.cx = this.w / 2 + (this.opts.cx || 0) * this.s; this.cy = this.h / 2 + (this.opts.cy || 0) * this.s;
      this.draw();
    }
    toPx(x, y) { return [this.cx + x * this.s, this.cy - y * this.s]; }
    fromPx(px, py) { return [(px - this.cx) / this.s, (this.cy - py) / this.s]; }
    evt(e) { const r = this.canvas.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
    down(e) {
      const [px, py] = this.evt(e);
      let best = null, bd = 18;
      for (const h of this.handles) { const [hx, hy] = this.toPx(...h.get()); const d = Math.hypot(hx - px, hy - py); if (d < bd) { bd = d; best = h; } }
      if (best) { this.drag = best; this.canvas.setPointerCapture(e.pointerId); e.preventDefault(); }
      else if (this.onClick) this.onClick(...this.fromPx(px, py));
    }
    move(e) {
      const [px, py] = this.evt(e);
      if (this.drag) {
        let [x, y] = this.fromPx(px, py);
        if (this.drag.snap !== false) { x = Math.round(x * 10) / 10; y = Math.round(y * 10) / 10; }
        this.drag.set(x, y); this.draw(); if (this.onChange) this.onChange();
      } else {
        const over = this.handles.some((h) => { const [hx, hy] = this.toPx(...h.get()); return Math.hypot(hx - px, hy - py) < 18; });
        this.canvas.style.cursor = over ? 'grab' : (this.onClick ? 'crosshair' : 'default');
      }
    }
    addHandle(h) { this.handles.push(h); return h; }
    clear() { this.ctx.clearRect(0, 0, this.w, this.h); }
    gridLines(A = [[1, 0], [0, 1]], color, width = 1, extent) {
      const c = this.ctx, R = extent || Math.ceil(this.opts.range * 2.2);
      c.strokeStyle = color; c.lineWidth = width; c.beginPath();
      for (let k = -R; k <= R; k++) {
        const p1 = LA.M.apply2(A, [k, -R]), p2 = LA.M.apply2(A, [k, R]);
        const q1 = LA.M.apply2(A, [-R, k]), q2 = LA.M.apply2(A, [R, k]);
        c.moveTo(...this.toPx(...p1)); c.lineTo(...this.toPx(...p2));
        c.moveTo(...this.toPx(...q1)); c.lineTo(...this.toPx(...q2));
      }
      c.stroke();
    }
    axes() {
      const c = this.ctx; c.strokeStyle = LA.color('axis'); c.lineWidth = 1.5; c.beginPath();
      c.moveTo(0, this.cy); c.lineTo(this.w, this.cy); c.moveTo(this.cx, 0); c.lineTo(this.cx, this.h); c.stroke();
    }
    background() { this.clear(); if (this.opts.grid) this.gridLines(undefined, LA.color('grid'), 1); this.axes(); }
    arrow(from, to, color, label, width = 3) {
      const c = this.ctx, [x1, y1] = this.toPx(...from), [x2, y2] = this.toPx(...to);
      const ang = Math.atan2(y2 - y1, x2 - x1), L = Math.hypot(x2 - x1, y2 - y1), hl = Math.min(12, L * 0.4);
      c.strokeStyle = color; c.fillStyle = color; c.lineWidth = width; c.lineCap = 'round';
      c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2 - hl * 0.8 * Math.cos(ang), y2 - hl * 0.8 * Math.sin(ang)); c.stroke();
      if (L > 2) { c.beginPath(); c.moveTo(x2, y2); c.lineTo(x2 - hl * Math.cos(ang - 0.4), y2 - hl * Math.sin(ang - 0.4)); c.lineTo(x2 - hl * Math.cos(ang + 0.4), y2 - hl * Math.sin(ang + 0.4)); c.closePath(); c.fill(); }
      if (label) this.text(label, to[0], to[1], color, 8, -8);
    }
    seg(a, b, color, width = 1.5, dash) {
      const c = this.ctx; c.strokeStyle = color; c.lineWidth = width; c.setLineDash(dash || []);
      c.beginPath(); c.moveTo(...this.toPx(...a)); c.lineTo(...this.toPx(...b)); c.stroke(); c.setLineDash([]);
    }
    lineThrough(dir, color, width = 2, dash, through = [0, 0]) {
      const n = Math.hypot(dir[0], dir[1]); if (n < 1e-9) return; const R = this.opts.range * 4;
      this.seg([through[0] - dir[0] / n * R, through[1] - dir[1] / n * R], [through[0] + dir[0] / n * R, through[1] + dir[1] / n * R], color, width, dash);
    }
    dot(p, color, r = 4) { const c = this.ctx; c.fillStyle = color; c.beginPath(); c.arc(...this.toPx(...p), r, 0, 7); c.fill(); }
    poly(pts, fill, stroke) {
      const c = this.ctx; c.beginPath(); pts.forEach((p, i) => (i ? c.lineTo : c.moveTo).call(c, ...this.toPx(...p))); c.closePath();
      if (fill) { c.fillStyle = fill; c.fill(); } if (stroke) { c.strokeStyle = stroke; c.lineWidth = 1.5; c.stroke(); }
    }
    text(t, x, y, color, dx = 0, dy = 0, font = '600 14px Inter, system-ui, sans-serif') {
      const c = this.ctx, [px, py] = this.toPx(x, y); c.fillStyle = color || LA.color('fg'); c.font = font; c.fillText(t, px + dx, py + dy);
    }
    label(t, px, py, color) { const c = this.ctx; c.fillStyle = color || LA.color('fg'); c.font = '600 13px Inter, system-ui, sans-serif'; c.fillText(t, px, py); }
    draw() { if (!this.ctx) return; this.background(); if (this.onDraw) this.onDraw(this); for (const h of this.handles) if (h.visible !== false) { this.dot(h.get(), h.color || LA.color('fg'), 6); }
      const hs = this.handles.filter((h) => h.visible !== false);
      if (document.activeElement === this.canvas && hs.length) { const [px, py] = this.toPx(...hs[this.kbd % hs.length].get()); const c = this.ctx; c.strokeStyle = LA.color('accent') || '#3b82f6'; c.lineWidth = 2; c.setLineDash([3, 3]); c.beginPath(); c.arc(px, py, 13, 0, 2 * Math.PI); c.stroke(); c.setLineDash([]); } }
  }
  LA.Plane2D = Plane2D;

  class View3D {
    constructor(host, opts = {}) {
      this.opts = Object.assign({ range: 3, height: 380 }, opts);
      this.canvas = document.createElement('canvas'); this.canvas.className = 'plane'; this.canvas.style.height = this.opts.height + 'px';
      host.appendChild(this.canvas); this.ctx = this.canvas.getContext('2d');
      this.yaw = -0.7; this.pitch = 0.45; this.onDraw = null;
      new ResizeObserver(() => this.resize()).observe(this.canvas);
      let last = null;
      this.canvas.addEventListener('pointerdown', (e) => { last = [e.clientX, e.clientY]; this.canvas.setPointerCapture(e.pointerId); });
      this.canvas.addEventListener('pointermove', (e) => { if (!last) return; this.yaw += (e.clientX - last[0]) * 0.01; this.pitch = Math.max(-1.5, Math.min(1.5, this.pitch + (e.clientY - last[1]) * 0.01)); last = [e.clientX, e.clientY]; this.draw(); });
      this.canvas.addEventListener('pointerup', () => { last = null; });
      this.canvas.style.cursor = 'grab'; this.canvas.tabIndex = 0; this.canvas.setAttribute('role', 'application');
      this.canvas.setAttribute('aria-label', (opts.label || '3D view') + '. Drag or use the arrow keys to rotate.');
      this.canvas.addEventListener('keydown', (e) => { const d = { ArrowLeft: [-0.1, 0], ArrowRight: [0.1, 0], ArrowUp: [0, -0.1], ArrowDown: [0, 0.1] }[e.key]; if (!d) return; e.preventDefault(); this.yaw += d[0]; this.pitch = Math.max(-1.5, Math.min(1.5, this.pitch + d[1])); this.draw(); });
      this.resize();
    }
    resize() { const r = this.canvas.getBoundingClientRect(), dpr = window.devicePixelRatio || 1; this.w = Math.max(r.width, 50); this.h = Math.max(r.height, 50); this.canvas.width = this.w * dpr; this.canvas.height = this.h * dpr; this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0); this.s = Math.min(this.w, this.h) / (2.4 * this.opts.range); this.draw(); }
    proj([x, y, z]) {
      // math coords: z up. rotate around z by yaw, then tilt by pitch
      const cy = Math.cos(this.yaw), sy = Math.sin(this.yaw), cp = Math.cos(this.pitch), sp = Math.sin(this.pitch);
      const X = cy * x - sy * y, Y = sy * x + cy * y; // Y is depth
      const Z = cp * z - sp * Y, D = sp * z + cp * Y;
      return [this.w / 2 + X * this.s, this.h / 2 - Z * this.s, D];
    }
    seg(a, b, color, width = 1.5, dash) { const c = this.ctx, p = this.proj(a), q = this.proj(b); c.strokeStyle = color; c.lineWidth = width; c.setLineDash(dash || []); c.beginPath(); c.moveTo(p[0], p[1]); c.lineTo(q[0], q[1]); c.stroke(); c.setLineDash([]); }
    arrow(a, b, color, label, width = 3) {
      const c = this.ctx, p = this.proj(a), q = this.proj(b); const ang = Math.atan2(q[1] - p[1], q[0] - p[0]), L = Math.hypot(q[0] - p[0], q[1] - p[1]), hl = Math.min(11, L * 0.4);
      c.strokeStyle = color; c.fillStyle = color; c.lineWidth = width; c.lineCap = 'round'; c.beginPath(); c.moveTo(p[0], p[1]); c.lineTo(q[0], q[1]); c.stroke();
      if (L > 2) { c.beginPath(); c.moveTo(q[0], q[1]); c.lineTo(q[0] - hl * Math.cos(ang - 0.4), q[1] - hl * Math.sin(ang - 0.4)); c.lineTo(q[0] - hl * Math.cos(ang + 0.4), q[1] - hl * Math.sin(ang + 0.4)); c.closePath(); c.fill(); }
      if (label) { c.font = '600 14px Inter, system-ui, sans-serif'; c.fillText(label, q[0] + 6, q[1] - 6); }
    }
    quad(pts, fill) { const c = this.ctx; c.beginPath(); pts.forEach((p, i) => { const q = this.proj(p); i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]); }); c.closePath(); c.fillStyle = fill; c.fill(); }
    point(p, color, r = 3) { const c = this.ctx, q = this.proj(p); c.fillStyle = color; c.beginPath(); c.arc(q[0], q[1], r, 0, 7); c.fill(); }
    axes() { const R = this.opts.range; const ax = LA.color('axis'); this.seg([-R, 0, 0], [R, 0, 0], ax); this.seg([0, -R, 0], [0, R, 0], ax); this.seg([0, 0, -R], [0, 0, R], ax);
      const c = this.ctx; c.fillStyle = LA.color('muted'); c.font = '12px Inter, system-ui'; [['x', [R, 0, 0]], ['y', [0, R, 0]], ['z', [0, 0, R]]].forEach(([t, p]) => { const q = this.proj(p); c.fillText(t, q[0] + 4, q[1]); });
      const g = LA.color('grid'); for (let k = -R; k <= R; k++) { this.seg([k, -R, 0], [k, R, 0], g, 0.7); this.seg([-R, k, 0], [R, k, 0], g, 0.7); } }
    draw() { if (!this.ctx) return; this.ctx.clearRect(0, 0, this.w, this.h); this.axes(); if (this.onDraw) this.onDraw(this); }
  }
  LA.View3D = View3D;

  // ---------- UI builders ----------
  const el = (tag, attrs = {}, ...kids) => {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) { if (k === 'class') e.className = v; else if (k === 'html') e.innerHTML = v; else if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v); }
    for (const k of kids) if (k != null) e.append(k.nodeType ? k : document.createTextNode(k));
    return e;
  };
  LA.el = el;
  LA.slider = (host, label, min, max, step, value, onInput, fmtFn) => {
    const out = el('span', { class: 'sl-val' });
    const inp = el('input', { type: 'range', min, max, step, value });
    const f = fmtFn || ((v) => LA.M.fmt(+v, 2));
    out.textContent = f(value);
    inp.addEventListener('input', () => { out.textContent = f(inp.value); onInput(+inp.value); });
    const wrap = el('label', { class: 'slider' }, el('span', { class: 'sl-lab', html: label }), inp, out);
    host.appendChild(wrap);
    return { input: inp, set: (v) => { inp.value = v; out.textContent = f(v); } };
  };
  LA.matrixInput = (host, A, onChange, label) => {
    const wrap = el('div', { class: 'matin' });
    if (label) wrap.appendChild(el('span', { class: 'matin-lab', html: label }));
    const grid = el('div', { class: 'matin-grid', style: `grid-template-columns: repeat(${A[0].length}, 1fr)` });
    const inputs = [];
    A.forEach((row, i) => row.forEach((v, j) => {
      const inp = el('input', { type: 'number', step: '0.1', value: v, 'aria-label': `entry ${i + 1},${j + 1}` });
      inp.addEventListener('input', () => { const x = parseFloat(inp.value); if (!isNaN(x)) { A[i][j] = x; onChange(A); } });
      inputs.push([i, j, inp]); grid.appendChild(inp);
    }));
    wrap.appendChild(grid); host.appendChild(wrap);
    return { refresh: () => inputs.forEach(([i, j, inp]) => { if (document.activeElement !== inp) inp.value = Math.round(A[i][j] * 100) / 100; }) };
  };
  LA.buttons = (host, items) => { const row = el('div', { class: 'btnrow' }); items.forEach(([t, fn, cls]) => row.appendChild(el('button', { class: 'btn ' + (cls || ''), onclick: fn }, t))); host.appendChild(row); return row; };
  LA.tex = (node, s, display = false) => { try { katex.render(s, node, { throwOnError: false, displayMode: display }); } catch (e) { node.textContent = s; } };
  LA.readout = (host) => { const d = el('div', { class: 'readout' }); host.appendChild(d); return d; };
  LA.heat = (v, lo, hi) => { // diverging colormap: blue-white-orange
    const t = Math.max(0, Math.min(1, (v - lo) / (hi - lo || 1)));
    const a = [59, 130, 246], m = [240, 240, 245], b = [249, 115, 22];
    const mix = (p, q, u) => p.map((x, i) => Math.round(x + (q[i] - x) * u));
    const c = t < 0.5 ? mix(a, m, t * 2) : mix(m, b, (t - 0.5) * 2); return `rgb(${c[0]},${c[1]},${c[2]})`;
  };
})(window.LA);
