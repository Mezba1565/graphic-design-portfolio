/*
 * Portfolio app: renders the profile (data/profile.js) and the gallery (data/gallery.js).
 * Plain JavaScript, no build step, no dependencies. Works from file:// and any static host.
 * All data is inserted with textContent, never innerHTML.
 */
(function () {
  'use strict';

  var PROFILE = window.PROFILE || {};
  var ITEMS = (Array.isArray(window.GALLERY) ? window.GALLERY : []).map(function (item, i) {
    return Object.assign({ order: i }, item);
  });

  // Featured work first, then the order in gallery.json.
  ITEMS.sort(function (a, b) {
    return (b.featured ? 1 : 0) - (a.featured ? 1 : 0) || a.order - b.order;
  });

  var $ = function (id) { return document.getElementById(id); };
  var state = { category: 'all', query: '', visible: [], lightboxIndex: -1, lastFocus: null };

  // ------------------------------------------------------------ helpers --
  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = text;
    return node;
  }

  var SOCIAL_LABELS = {
    behance: 'Behance', dribbble: 'Dribbble', instagram: 'Instagram', linkedin: 'LinkedIn',
    github: 'GitHub', facebook: 'Facebook', x: 'X', youtube: 'YouTube', website: 'Website'
  };

  function titleCase(slug) {
    return String(slug).split(/[-_]+/).map(function (w) { return w.charAt(0).toUpperCase() + w.slice(1); }).join(' ');
  }

  function categoryLabel(slug) {
    var labels = PROFILE.categoryLabels || {};
    return labels[slug] || titleCase(slug);
  }

  // File names may contain spaces or '#': encode each path segment. Full URLs pass through.
  function src(path) {
    if (!path) return '';
    if (/^([a-z]+:|\/\/)/i.test(path)) return path;
    return String(path).split('/').map(encodeURIComponent).join('/');
  }

  function initials(name) {
    return String(name || '').split(/\s+/).filter(Boolean).slice(0, 2).map(function (w) { return w.charAt(0); }).join('').toUpperCase() || '★';
  }

  // ------------------------------------------------------------ profile --
  function renderProfile() {
    var name = PROFILE.name || 'Your Name';
    if (PROFILE.accent) document.documentElement.style.setProperty('--accent', PROFILE.accent);
    document.title = name + ' · ' + (PROFILE.title || 'Graphic Design Portfolio');

    $('brand-mark').textContent = initials(name);
    $('brand-name').textContent = name;
    $('hero-name').textContent = name;
    $('hero-location').textContent = [PROFILE.title, PROFILE.location].filter(Boolean).join(' · ');
    $('hero-tagline').textContent = PROFILE.tagline || '';

    var about = $('about-text');
    (PROFILE.about || []).forEach(function (paragraph) { about.appendChild(el('p', null, paragraph)); });

    [['skills', PROFILE.skills], ['tools', PROFILE.tools]].forEach(function (pair) {
      var list = $(pair[0]);
      (pair[1] || []).forEach(function (s) { list.appendChild(el('li', null, s)); });
    });

    if (PROFILE.education) {
      $('education').textContent = PROFILE.education;
    } else {
      $('education').remove();
      $('education-heading').remove();
    }

    var email = $('email-link');
    if (PROFILE.email) {
      email.href = 'mailto:' + PROFILE.email;
      email.textContent = PROFILE.email;
    } else {
      email.remove();
    }
    if (PROFILE.contactText) $('contact-text').textContent = PROFILE.contactText;

    var social = $('social');
    var links = PROFILE.links || {};
    Object.keys(links).forEach(function (key) {
      if (!links[key]) return;
      var li = el('li');
      var a = el('a', null, (SOCIAL_LABELS[key] || titleCase(key)) + ' ↗');
      a.href = links[key];
      a.target = '_blank';
      a.rel = 'noopener';
      li.appendChild(a);
      social.appendChild(li);
    });

    $('footer-text').textContent = '© ' + new Date().getFullYear() + ' ' + name + '. All artwork is the property of its creator.';
  }

  // ------------------------------------------------------------ filters --
  function categories() {
    var counts = {};
    ITEMS.forEach(function (item) { counts[item.category] = (counts[item.category] || 0) + 1; });
    var order = PROFILE.categoryOrder || [];
    return Object.keys(counts).sort(function (a, b) {
      var ia = order.indexOf(a), ib = order.indexOf(b);
      if (ia === -1) ia = 999;
      if (ib === -1) ib = 999;
      return ia - ib || a.localeCompare(b);
    }).map(function (slug) { return { slug: slug, count: counts[slug] }; });
  }

  function renderFilters() {
    var bar = $('filters');
    var all = [{ slug: 'all', count: ITEMS.length }].concat(categories());
    all.forEach(function (c) {
      var btn = el('button', 'filter', c.slug === 'all' ? 'All' : categoryLabel(c.slug));
      btn.type = 'button';
      btn.dataset.category = c.slug;
      btn.setAttribute('aria-pressed', String(c.slug === state.category));
      btn.appendChild(el('span', 'count', String(c.count)));
      btn.addEventListener('click', function () {
        state.category = c.slug;
        bar.querySelectorAll('.filter').forEach(function (b) {
          b.setAttribute('aria-pressed', String(b.dataset.category === c.slug));
        });
        renderGrid();
      });
      bar.appendChild(btn);
    });
  }

  function matches(item) {
    if (state.category !== 'all' && item.category !== state.category) return false;
    if (!state.query) return true;
    var haystack = [item.title, item.description, item.client, item.year, categoryLabel(item.category)]
      .concat(item.tools || []).join(' ').toLowerCase();
    return state.query.split(/\s+/).every(function (word) { return haystack.indexOf(word) !== -1; });
  }

  // --------------------------------------------------------------- grid --
  function renderGrid() {
    var grid = $('grid');
    grid.replaceChildren();
    state.visible = ITEMS.filter(matches);
    $('empty').hidden = state.visible.length > 0;
    $('empty').textContent = ITEMS.length
      ? 'No projects match your search.'
      : 'No work yet: add images to images/<category>/ and run python tools/build_gallery.py.';

    state.visible.forEach(function (item, index) {
      var card = el('figure', 'card');
      var btn = el('button', 'card-btn');
      btn.type = 'button';
      btn.setAttribute('aria-label', 'Open ' + (item.title || 'project'));

      var media = el('div', 'card-media');
      var img = el('img');
      img.src = src(item.thumb || item.file);
      img.alt = item.alt || item.title || '';
      img.loading = 'lazy';
      img.decoding = 'async';
      if (item.width && item.height) {
        img.width = item.width;   // reserves the right space before the image loads
        img.height = item.height;
      }
      media.appendChild(img);
      if (item.featured) media.appendChild(el('span', 'badge', 'Featured'));

      var info = el('figcaption', 'card-info');
      info.appendChild(el('span', 'card-title', item.title || 'Untitled'));
      info.appendChild(el('span', 'card-cat', categoryLabel(item.category)));

      btn.appendChild(media);
      btn.appendChild(info);
      btn.addEventListener('click', function () { openLightbox(index); });
      card.appendChild(btn);
      grid.appendChild(card);
    });
  }

  // ----------------------------------------------------------- lightbox --
  function openLightbox(index) {
    state.lastFocus = document.activeElement;
    $('lightbox').hidden = false;
    document.body.classList.add('lb-open');
    showItem(index);
    $('lb-close').focus();
  }

  function closeLightbox() {
    $('lightbox').hidden = true;
    document.body.classList.remove('lb-open');
    state.lightboxIndex = -1;
    if (state.lastFocus) state.lastFocus.focus();
  }

  function showItem(index) {
    var n = state.visible.length;
    if (!n) return;
    index = (index + n) % n;
    state.lightboxIndex = index;
    var item = state.visible[index];

    var img = $('lb-img');
    img.src = src(item.file);
    img.alt = item.alt || item.title || '';
    $('lb-title').textContent = item.title || 'Untitled';
    $('lb-counter').textContent = (index + 1) + ' / ' + n;
    $('lb-category').textContent = categoryLabel(item.category);
    $('lb-desc').textContent = item.description || '';

    var meta = $('lb-meta');
    meta.replaceChildren();
    [['Client', item.client], ['Year', item.year], ['Tools', (item.tools || []).join(', ')]].forEach(function (row) {
      if (!row[1]) return;
      meta.appendChild(el('dt', null, row[0]));
      meta.appendChild(el('dd', null, String(row[1])));
    });
    $('lb-prev').hidden = $('lb-next').hidden = n < 2;
  }

  function bindLightbox() {
    var box = $('lightbox');
    $('lb-close').addEventListener('click', closeLightbox);
    $('lb-prev').addEventListener('click', function () { showItem(state.lightboxIndex - 1); });
    $('lb-next').addEventListener('click', function () { showItem(state.lightboxIndex + 1); });
    box.addEventListener('click', function (e) { if (e.target === box) closeLightbox(); });

    document.addEventListener('keydown', function (e) {
      if (box.hidden) return;
      if (e.key === 'Escape') closeLightbox();
      else if (e.key === 'ArrowLeft') showItem(state.lightboxIndex - 1);
      else if (e.key === 'ArrowRight') showItem(state.lightboxIndex + 1);
      else if (e.key === 'Tab') {
        // Keep keyboard focus inside the dialog.
        var focusable = Array.prototype.filter.call(box.querySelectorAll('button'), function (b) { return !b.hidden; });
        var first = focusable[0], last = focusable[focusable.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });

    // Swipe left/right on touch screens.
    var startX = null;
    box.addEventListener('touchstart', function (e) { startX = e.touches[0].clientX; }, { passive: true });
    box.addEventListener('touchend', function (e) {
      if (startX === null) return;
      var dx = e.changedTouches[0].clientX - startX;
      if (Math.abs(dx) > 50) showItem(state.lightboxIndex + (dx < 0 ? 1 : -1));
      startX = null;
    });
  }

  // -------------------------------------------------------------- theme --
  function bindTheme() {
    $('theme-toggle').addEventListener('click', function () {
      var next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
      document.documentElement.dataset.theme = next;
      try { localStorage.setItem('theme', next); } catch (e) { /* private mode */ }
    });
  }

  // --------------------------------------------------------------- init --
  renderProfile();
  renderFilters();
  renderGrid();
  bindLightbox();
  bindTheme();
  $('sample-note').hidden = !(ITEMS.length && ITEMS.every(function (i) { return i.sample; }));

  var search = $('search');
  search.addEventListener('input', function () {
    state.query = search.value.trim().toLowerCase();
    renderGrid();
  });
})();
