(() => {
  const menu = document.querySelector('.menu-btn');
  const nav = document.querySelector('.main-nav');
  if (menu && nav) {
    document.documentElement.classList.add('has-menu');
    const setOpen = open => {
      nav.classList.toggle('open', open);
      menu.setAttribute('aria-expanded', String(open));
    };
    menu.addEventListener('click', () => setOpen(menu.getAttribute('aria-expanded') !== 'true'));
    nav.addEventListener('click', event => { if (event.target.closest('a')) setOpen(false); });
    document.addEventListener('click', event => { if (!nav.contains(event.target) && !menu.contains(event.target)) setOpen(false); });
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && nav.classList.contains('open')) { setOpen(false); menu.focus(); }
    });
    window.matchMedia('(min-width: 761px)').addEventListener('change', () => setOpen(false));
  }

  document.querySelectorAll('[data-collection-browser]').forEach(browser => {
    const filters = browser.querySelector('.filter-bar');
    if (!filters) return;
    const entries = [...browser.querySelectorAll('[data-readers]')];
    const buttons = [...filters.querySelectorAll('[data-group]')];
    function select(group) {
      let visible = 0;
      for (const entry of entries) {
        entry.hidden = group !== 'All collections' && !entry.dataset.readers.split('|').includes(group);
        if (!entry.hidden) visible++;
      }
      for (const button of buttons) button.setAttribute('aria-pressed', String(button.dataset.group === group));
      filters.querySelector('[data-results]').textContent = visible + (visible === 1 ? ' collection' : ' collections');
    }
    filters.hidden = false;
    filters.addEventListener('click', event => {
      const button = event.target.closest('[data-group]');
      if (button) select(button.dataset.group);
    });
    window.addEventListener('hashchange', () => {
      const entry = document.getElementById(location.hash.slice(1));
      if (entry && browser.contains(entry) && entry.matches('[data-readers][hidden]')) {
        select('All collections');
        entry.scrollIntoView();
      }
    });
  });
})();
