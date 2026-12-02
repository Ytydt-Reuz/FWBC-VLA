(() => {
  const root = document.querySelector('.paradigm-grid');
  if (!root) return;
  const panels = [...root.querySelectorAll('.paradigm-panel')];
  let pinned = null;
  function highlight(selected) {
    panels.forEach(panel => {
      panel.classList.toggle('is-muted', selected !== null && panel !== selected);
      panel.setAttribute('aria-pressed', String(panel === pinned));
    });
  }
  function restore() { highlight(pinned); }
  function clear() { pinned = null; restore(); }
  function toggle(panel) { pinned = pinned === panel ? null : panel; restore(); }
  panels.forEach(panel => {
    panel.addEventListener('pointerenter', e => { if (e.pointerType !== 'touch') highlight(panel); });
    panel.addEventListener('pointerleave', restore);
    panel.addEventListener('focus', () => highlight(panel));
    panel.addEventListener('blur', restore);
    panel.addEventListener('click', () => toggle(panel));
    panel.addEventListener('keydown', e => {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(panel); }
    });
  });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') clear(); });
  document.addEventListener('click', e => { if (!root.contains(e.target)) clear(); });
})();
