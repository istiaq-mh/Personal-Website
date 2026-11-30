// Filter cards by category. This site does not host or execute third-party calculators.
document.addEventListener('DOMContentLoaded', () => {
  const filters = [...document.querySelectorAll('[data-resource-filter]')];
  const resources = [...document.querySelectorAll('[data-resource-category]')];
  for (const button of filters) {
    button.addEventListener('click', () => {
      const category = button.dataset.resourceFilter;
      for (const b of filters) {
        const active = b === button;
        b.classList.toggle('active', active);
        b.setAttribute('aria-pressed', String(active));
      }
      for (const card of resources) {
        card.hidden = category !== 'all' && card.dataset.resourceCategory !== category;
      }
    });
  }
});
