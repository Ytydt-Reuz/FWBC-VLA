// Explore the paper figure without redrawing or changing its original pixels.
(() => {
  const viewer = document.getElementById('method-diagram');
  if (!viewer) return;
  const canvas = viewer.querySelector('.method-canvas');
  const base = viewer.querySelector('.method-base');
  const title = viewer.querySelector('#method-selection-title');
  const description = viewer.querySelector('#method-description');
  const defaultTitle = title.textContent;
  const defaultDescription = description.textContent;
  const ns = 'http://www.w3.org/2000/svg';

  function element(tag, attrs = {}) {
    const el = document.createElementNS(ns, tag);
    Object.entries(attrs).forEach(([key, value]) => el.setAttribute(key, value));
    return el;
  }
  fetch('assets/method-diagram.json')
    .then(response => { if (!response.ok) throw new Error('Method data unavailable'); return response.json(); })
    .then(data => {
      const items = [...data.nodes, ...data.edges];
      const byId = new Map(items.map(item => [item.id, item]));
      if (byId.size !== items.length || data.edges.some(e => !byId.has(e.from_id) || !byId.has(e.to_id))) throw new Error('Invalid figure references');
      const svg = element('svg', { viewBox: `0 0 ${data.width} ${data.height}`, class: 'method-overlay', 'aria-label': 'Explore FWBC-VLA modules and signal connections' });
      const defs = element('defs');
      const mask = element('mask', { id: 'method-color-mask', maskUnits: 'userSpaceOnUse', x: 0, y: 0, width: data.width, height: data.height, 'style': 'mask-type:alpha' });
      defs.append(mask);
      svg.append(defs);
      const color = element('image', { href: base.getAttribute('src'), width: data.width, height: data.height, mask: 'url(#method-color-mask)', class: 'method-color', 'aria-hidden': 'true' });
      svg.append(color);
      const buttons = new Map();
      let pinned = null;
      let active = null;

      function region(item, forMask) {
        const group = element('g', forMask ? { 'data-region': item.id } : {});
        item.geometry.forEach(shape => {
          const isPath = shape.tag === 'path';
          const attrs = { ...shape.attrs };
          attrs.fill = isPath ? 'none' : (forMask ? 'white' : 'transparent');
          if (isPath) {
            attrs.stroke = forMask ? 'white' : 'transparent';
            if (!forMask) attrs['pointer-events'] = 'stroke';
          } else if (!forMask) attrs['pointer-events'] = 'all';
          const el = element(shape.tag, attrs);
          if (!forMask) el.classList.add('method-hit-shape');
          group.append(el);
        });
        return group;
      }

      function highlight(id) {
        if (active === id) return;
        active = id;
        viewer.dataset.active = id || '';
        mask.replaceChildren();
        if (id === null) {
          title.textContent = defaultTitle;
          description.textContent = defaultDescription;
        } else {
          const item = byId.get(id);
          const selected = new Set([id]);
          if (item.from_id) {
            selected.add(item.from_id);
            selected.add(item.to_id);
          } else {
            const members = item.overview ? new Set(data.nodes.filter(n => n.group === item.group).map(n => n.id)) : new Set([id]);
            data.edges.forEach(edge => {
              if (members.has(edge.from_id) || members.has(edge.to_id)) selected.add(edge.id);
            });
          }
          selected.forEach(key => mask.append(region(byId.get(key), true)));
          title.textContent = item.title;
          description.textContent = item.description;
        }
      }
      function restore() { highlight(pinned); }
      function toggle(id) {
        pinned = pinned === id ? null : id;
        buttons.forEach((button, key) => button.setAttribute('aria-pressed', String(key === pinned)));
        restore();
      }
      function clear() {
        pinned = null;
        buttons.forEach(button => button.setAttribute('aria-pressed', 'false'));
        highlight(null);
      }

      // Broad panels sit behind the fine-grained modules and arrow hit areas.
      const ordered = [...data.nodes.filter(n => n.overview), ...data.nodes.filter(n => !n.overview), ...data.edges];
      ordered.forEach(item => {
        const button = region(item, false);
        button.classList.add('method-hit');
        button.dataset.methodId = item.id;
        button.setAttribute('role', 'button');
        button.setAttribute('tabindex', '0');
        button.setAttribute('aria-label', item.title);
        button.setAttribute('aria-describedby', 'method-description');
        button.setAttribute('aria-pressed', 'false');
        button.addEventListener('focus', () => highlight(item.id));
        button.addEventListener('blur', restore);
        button.addEventListener('keydown', e => {
          if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(item.id); }
          if (e.key === 'Escape') { e.preventDefault(); clear(); }
        });
        buttons.set(item.id, button);
        svg.append(button);
      });
      svg.addEventListener('pointermove', e => {
        if (e.pointerType === 'touch') return;
        const button = e.target.closest('.method-hit');
        if (button) highlight(button.dataset.methodId);
        else restore();
      });
      svg.addEventListener('pointerleave', restore);
      svg.addEventListener('click', e => {
        const button = e.target.closest('.method-hit');
        if (button) toggle(button.dataset.methodId);
        else clear();
      });
      document.addEventListener('click', e => { if (!viewer.contains(e.target)) clear(); });
      document.addEventListener('keydown', e => { if (e.key === 'Escape') clear(); });
      canvas.append(svg);
      viewer.dataset.active = '';
      viewer.classList.add('is-enhanced');
    })
    .catch(() => { /* Keep the original paper figure and caption as the fallback. */ });
})();
