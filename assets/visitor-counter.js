// An approximate, site-wide unique-visitor count for the footer.
// Privacy note: the counting service sees the visitor's IP / browser info
// to deduplicate visits. We don't collect or store identifiers in this site.
(function () {
  'use strict';
  async function refreshVisitorCount() {
    const display = document.querySelector('[data-site-unique-visitors]');
    if (!display) return;
    try {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), 10000);
      let response;
      try {
        response = await fetch('https://bsz.saop.cc/api', {
          method: 'POST',
          mode: 'cors',
          credentials: 'include',
          cache: 'no-store',
          headers: { 'x-bsz-referer': location.href },
          signal: controller.signal
        });
      } finally {
        clearTimeout(timer);
      }
      if (!response.ok) throw new Error('Counter service returned ' + response.status);
      const result = await response.json();
      const value = Number(result && result.data && result.data.site_uv);
      if (result.success !== true || !Number.isFinite(value) || value < 0) {
        throw new Error('Counter service returned invalid visitor data');
      }
      display.textContent = value.toLocaleString('en-US');
      display.title = 'Approximate unique visitors to this website';
    } catch (error) {
      display.textContent = 'Unavailable';
      display.title = 'Visitor count is temporarily unavailable';
      console.warn('Visitor counter unavailable:', error);
    }
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', refreshVisitorCount, { once: true });
  } else {
    refreshVisitorCount();
  }
}());
