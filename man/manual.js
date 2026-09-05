// Make wide diagrams reachable by keyboard before Mermaid replaces its source.
document.addEventListener('DOMContentLoaded', () => {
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
