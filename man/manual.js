// Make wide diagrams reachable by keyboard before Mermaid replaces its source.
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('main table').forEach((table) => {
    if ((table.rows[0]?.cells.length || 0) < 5) return;
    if (table.closest('.manual-wide-table')) return;
    const region = document.createElement('div');
    region.className = 'manual-wide-table';
    region.tabIndex = 0;
    region.setAttribute('role', 'region');
    region.setAttribute('aria-label', '比較表。幅が足りない場合は横にスクロールできます。');
    table.before(region);
    region.append(table);
  });
  document.querySelectorAll('img.screen-capture').forEach((image) => {
    if (image.closest('a')) return;
    const link = document.createElement('a');
    link.href = image.getAttribute('src');
    link.className = 'screen-capture-link';
    link.setAttribute('aria-label', `${image.alt.replace(/。$/, '')}。画像を拡大して開く`);
    image.before(link);
    link.append(image);
  });
  document.querySelectorAll('.quarto-figure .figure > div').forEach((region) => {
    if (!region.querySelector('.mermaid, svg')) return;
    region.tabIndex = 0;
    region.setAttribute('role', 'region');
    const caption = region.closest('figure')?.querySelector('figcaption')?.textContent.trim();
    region.setAttribute('aria-label', `${(caption || '模式図').replace(/。$/, '')}。幅が足りない場合は横にスクロールできます。`);
  });
});

// Print technical details, then restore the reader's open/closed state.
let closedBeforePrint = [];
window.addEventListener('beforeprint', () => {
  closedBeforePrint = Array.from(document.querySelectorAll('main details:not([open])'));
  closedBeforePrint.forEach((detail) => { detail.open = true; });
});
window.addEventListener('afterprint', () => {
  closedBeforePrint.forEach((detail) => { detail.open = false; });
  closedBeforePrint = [];
});
