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

  const feature = document.querySelector('.feature');
  if (feature) {
    const books = JSON.parse(document.getElementById('feature-books').textContent);
    const controls = feature.querySelector('.feature-controls');
    const art = feature.querySelector('.feature-art img');
    const announcement = feature.querySelector('[data-feature-announcement]');
    let requested = 0;
    let shown = 0;
    let sequence = 0;

    async function turn(direction) {
      requested = (requested + direction + books.length) % books.length;
      const target = requested;
      const ticket = ++sequence;
      const book = books[target];
      const next = new Image();
      next.sizes = art.sizes;
      next.srcset = book.srcset;
      next.src = book.image;
      try {
        await next.decode();
      } catch {
        if (sequence === ticket) {
          requested = shown;
          announcement.textContent = 'The artwork could not load. You can explore every book on the shelf below.';
        }
        return;
      }
      if (sequence !== ticket) return;
      shown = target;
      art.srcset = book.srcset;
      art.src = book.image;
      art.alt = book.alt;
      art.width = book.width;
      art.height = book.height;
      for (const field of ['title', 'series', 'category', 'pitch']) {
        feature.querySelector('[data-feature-' + field + ']').textContent = book[field];
      }
      feature.querySelector('.feature-link').href = book.url;
      feature.querySelector('[data-counter]').textContent = String(target + 1).padStart(2, '0');
      announcement.textContent = book.title + ', ' + book.series;
    }
    controls.hidden = books.length < 2;
    controls.addEventListener('click', event => {
      const button = event.target.closest('[data-step]');
      if (button) turn(Number(button.dataset.step));
    });
  }

  const filters = document.querySelector('.filter-bar');
  if (filters) {
    const entries = [...document.querySelectorAll('.directory-entry')];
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
      if (entry?.matches('.directory-entry[hidden]')) {
        select('All collections');
        entry.scrollIntoView();
      }
    });
  }
})();
