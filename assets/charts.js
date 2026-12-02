// Enhance the exported Table 2 SVGs; static images remain if loading fails.
(() => {
  const root = document.querySelector('.results-comparison');
  if (!root) return;
  const ns = 'http://www.w3.org/2000/svg';
  const legends = [...root.querySelectorAll('.chart-legend-item')];
  const tip = document.createElement('div');
  tip.className = 'chart-tooltip';
  tip.setAttribute('role', 'tooltip');
  tip.hidden = true;
  const tipName = document.createElement('strong');
  const tipValue = document.createElement('span');
  tip.append(tipName, tipValue);
  document.body.append(tip);
  let pinned = null;
  let active = null;

  function highlight(method) {
    active = method;
    root.querySelectorAll('.chart-series, .chart-legend-item').forEach(el => {
      el.classList.toggle('is-muted', method !== null && el.dataset.method !== method);
    });
    legends.forEach(el => el.setAttribute('aria-pressed', String(el.dataset.method === pinned)));
  }
  function restore() {
    tip.hidden = true;
    highlight(pinned);
  }
  function clear() {
    pinned = null;
    restore();
  }
  function toggle(method) {
    pinned = pinned === method ? null : method;
    restore();
  }
  legends.forEach(button => {
    button.addEventListener('pointerenter', e => {
      if (e.pointerType !== 'touch') highlight(button.dataset.method);
    });
    button.addEventListener('pointerleave', restore);
    button.addEventListener('focus', () => highlight(button.dataset.method));
    button.addEventListener('blur', restore);
    button.addEventListener('click', () => toggle(button.dataset.method));
  });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') clear(); });
  document.addEventListener('click', e => { if (!root.contains(e.target)) clear(); });
  window.addEventListener('scroll', () => { tip.hidden = true; }, { passive: true });
  window.addEventListener('resize', restore);

  function showTip(e, task, method, stage, methods) {
    tipName.textContent = methods[method];
    tipValue.textContent = `${task.stages[stage]}: ${task.rates[method][stage]}%`;
    tip.hidden = false;
    const { width, height } = tip.getBoundingClientRect();
    tip.style.left = `${Math.max(12, Math.min(innerWidth - width - 12, e.clientX - width / 2))}px`;
    const above = e.clientY - height - 15;
    tip.style.top = `${above >= 12 ? above : Math.min(innerHeight - height - 12, e.clientY + 18)}px`;
  }

  // Matplotlib reuses glyph and clip IDs in each file. Inline charts need unique IDs.
  function namespaceIds(svg, prefix) {
    const ids = new Map([...svg.querySelectorAll('[id]')].map(el => [el.id, `${prefix}-${el.id}`]));
    svg.querySelectorAll('*').forEach(el => {
      for (const attr of [...el.attributes]) {
        let value = attr.value;
        if (attr.name === 'id') value = ids.get(value);
        else if ((attr.localName === 'href') && value.startsWith('#')) value = `#${ids.get(value.slice(1)) || value.slice(1)}`;
        else value = value.replace(/url\(#([^)]+)\)/g, (_, id) => `url(#${ids.get(id) || id})`);
        if (value !== attr.value) el.setAttributeNS(attr.namespaceURI, attr.name, value);
      }
    });
  }

  async function enhance(img, data) {
    const response = await fetch(img.src);
    if (!response.ok) throw new Error('Chart unavailable');
    const doc = new DOMParser().parseFromString(await response.text(), 'image/svg+xml');
    if (doc.querySelector('parsererror') || doc.documentElement.localName !== 'svg') throw new Error('Invalid chart');
    const svg = document.importNode(doc.documentElement, true);
    const chart = img.dataset.chart;
    const [taskId, kind] = chart.split('-');
    const task = data.tasks.find(t => t.id === taskId);
    if (!task) throw new Error('Unknown chart task');
    const series = [...svg.querySelectorAll('[id^="series-"]')];
    if (!series.length) throw new Error('Static chart version');
    series.forEach(el => {
      el.dataset.method = el.id.split('-')[1];
      el.classList.add('chart-series');
    });
    namespaceIds(svg, chart);
    svg.classList.add(img.className, 'interactive-chart');
    svg.dataset.chart = chart;
    svg.setAttribute('role', 'img');
    svg.setAttribute('aria-label', img.alt);
    svg.removeAttribute('width');
    svg.removeAttribute('height');
    // Scope the export's universal stroke rule to charts, preserving page icons.
    svg.querySelectorAll('style').forEach(style => {
      style.textContent = style.textContent.replace(/\*\s*\{/g, '.interactive-chart *{');
    });

    // Temporarily attach to measure the actual exported bar geometry. Roll back on failure.
    img.after(svg);
    try {
      const layer = document.createElementNS(ns, 'g');
      layer.setAttribute('aria-hidden', 'true');
      svg.append(layer);
      function hit(tag, attrs, method, stage) {
        const el = document.createElementNS(ns, tag);
        Object.entries(attrs).forEach(([key, value]) => el.setAttribute(key, value));
        el.classList.add('chart-hit');
        el.dataset.method = method;
        if (stage !== undefined) el.dataset.stage = stage;
        layer.append(el);
        return el;
      }
      const points = new Map();
      if (kind === 'stages') {
        series.filter(el => el.id.endsWith('-line')).forEach(group => {
          const method = group.dataset.method;
          const path = group.querySelector(':scope > path');
          const markers = [...group.querySelectorAll('use[x][y]')].map(el => ({ x: +el.getAttribute('x'), y: +el.getAttribute('y') }));
          if (!path || markers.length !== task.stages.length) throw new Error('Missing line geometry');
          points.set(method, markers);
          hit('path', { d: path.getAttribute('d'), fill: 'none', stroke: 'transparent', 'stroke-width': 12, 'pointer-events': 'stroke' }, method);
          markers.forEach((pt, stage) => hit('circle', { cx: pt.x, cy: pt.y, r: 7, fill: 'transparent', 'pointer-events': 'all' }, method, stage));
        });
      } else {
        const plot = svg.querySelector('clipPath rect');
        if (!plot) throw new Error('Missing plot bounds');
        series.filter(el => el.id.endsWith('-bar')).forEach(group => {
          const box = group.getBBox();
          hit('rect', { x: box.x - 4, y: +plot.getAttribute('y'), width: box.width + 8, height: +plot.getAttribute('height') + 12, fill: 'transparent', 'pointer-events': 'all' }, group.dataset.method, 4);
        });
      }
      function inspect(e) {
        const target = e.target.closest('.chart-hit');
        if (!target) { restore(); return; }
        const method = target.dataset.method;
        let stage = Number(target.dataset.stage);
        if (!Number.isInteger(stage)) {
          const point = new DOMPoint(e.clientX, e.clientY).matrixTransform(svg.getScreenCTM().inverse());
          stage = points.get(method).reduce((best, p, i, arr) => Math.abs(p.x - point.x) < Math.abs(arr[best].x - point.x) ? i : best, 0);
        }
        highlight(method);
        showTip(e, task, method, stage, data.methods);
      }
      svg.addEventListener('pointermove', e => { if (e.pointerType !== 'touch') inspect(e); });
      svg.addEventListener('pointerleave', restore);
      svg.addEventListener('click', e => {
        const target = e.target.closest('.chart-hit');
        if (!target) { clear(); return; }
        toggle(target.dataset.method);
        if (pinned !== null) inspect(e);
      });
      svg.parentElement.addEventListener('scroll', () => { tip.hidden = true; }, { passive: true });
      img.remove();
      highlight(active);
    } catch (error) {
      svg.remove();
      throw error;
    }
  }
  fetch('assets/charts/table2-stage-success.json')
    .then(response => { if (!response.ok) throw new Error('Chart data unavailable'); return response.json(); })
    .then(data => Promise.allSettled([...root.querySelectorAll('img[data-chart]')].map(img => enhance(img, data))))
    .catch(() => { /* Keep the four static charts and the exact-value tables. */ });
})();
