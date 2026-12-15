// Load the official Busuanzi site-wide unique-visitor counter.
// If a third-party resource is blocked or unavailable, show a clear status.
(function () {
  'use strict';
  function init() {
    const count = document.getElementById('busuanzi_site_uv');
    if (!count) return;
    const endpoint = 'https://cdn.busuanzi.cc/busuanzi/3.6.9/busuanzi.min.js';
    let finished = false;
    const isCount = () => /^\d[\d,]*$/.test((count.textContent || '').trim());
    let timeout;
    const observer = new MutationObserver(() => {
      if (isCount() && !finished) {
        finished = true;
        clearTimeout(timeout);
        observer.disconnect();
        count.title = 'Approximate site-wide unique visitors';
      }
    });
    observer.observe(count, {childList: true, characterData: true, subtree: true});
    const fail = reason => {
      if (finished) return;
      finished = true;
      clearTimeout(timeout);
      observer.disconnect();
      count.textContent = 'Unavailable';
      count.title = 'External visitor counter could not load';
      console.warn('Visitor counter:', reason);
    };
    timeout = setTimeout(() => fail('No visitor count was returned'), 12000);
    const script = document.createElement('script');
    script.src = endpoint;
    script.async = true;
    script.onerror = () => fail('Failed to load the counting service');
    document.head.appendChild(script);
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init, {once:true});
  } else {
    init();
  }
})();
