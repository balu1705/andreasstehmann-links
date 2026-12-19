(() => {
  const grid = document.getElementById('product-grid');
  if (!grid) return;
  const cards = Array.from(grid.querySelectorAll('article.product-card'));
  if (!cards.length) return;
  const normalize = s => s.toLocaleLowerCase('de').replace(/ß/g,'ss').normalize('NFD').replace(/[\u0300-\u036f]/g,'');
  const searchable = cards.map(c => normalize(c.textContent));
  const controls = document.createElement('div');
  controls.className = 'kaufhilfe-filter';
  const label = document.createElement('label');
  label.textContent = 'Produktideen filtern';
  const input = document.createElement('input');
  input.type = 'search';
  input.placeholder = 'Suchbegriff eingeben';
  label.append(input);
  const status = document.createElement('span');
  status.className = 'kaufhilfe-status';
  status.setAttribute('role','status');
  status.setAttribute('aria-live','polite');
  controls.append(label,status);
  grid.before(controls);
  const more = document.createElement('button');
  more.type = 'button';
  more.className = 'kaufhilfe-more';
  grid.after(more);
  const linkedCard = location.hash.startsWith('#produkt-') ? document.getElementById(location.hash.slice(1)) : null;
  let expanded = Boolean(linkedCard && grid.contains(linkedCard));
  function render() {
    const terms = normalize(input.value.trim()).split(/\s+/).filter(Boolean);
    let matches = 0, visible = 0;
    cards.forEach((card,i) => {
      const match = terms.every(t => searchable[i].includes(t));
      if (match) matches++;
      const show = match && (expanded || visible < 6);
      if (show) visible++;
      card.hidden = !show;
    });
    status.textContent = visible + ' von ' + matches + ' Produktideen';
    more.hidden = matches <= 6;
    more.textContent = expanded ? 'Weniger anzeigen' : 'Alle ' + matches + ' anzeigen';
    more.setAttribute('aria-expanded',String(expanded));
  }
  input.addEventListener('input', () => { expanded = false; render(); });
  more.addEventListener('click', () => { expanded = !expanded; render(); });
  render();
  if (expanded) linkedCard.scrollIntoView({block:'start'});
})();
