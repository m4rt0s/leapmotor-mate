/* Theme and sidebar choices, read before the page paints (this script loads in the head). */
(function () {
  const root = document.documentElement, system = matchMedia('(prefers-color-scheme: light)');
  /* The page arrives with Mate's own markup and is rearranged here once it is parsed. It stays unpainted
     until then, so the old one is never seen; the timer shows it anyway if something above fails. */
  root.classList.add('theme-loading');
  setTimeout(function () { root.classList.remove('theme-loading'); }, 1500);
  function read(key) { try { return localStorage.getItem(key); } catch (_) { return null; } }
  function write(key, value) { try { localStorage.setItem(key, value); } catch (_) {} }
  function apply() {
    const mode = read('theme-mode') || 'auto';
    root.dataset.theme = mode === 'auto' ? (system.matches ? 'light' : 'dark') : mode;
    document.querySelectorAll('.side-theme button').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.mode === mode); });
  }
  apply();
  system.addEventListener('change', apply);
  root.classList.toggle('side-min', read('side-min') === '1');
  function svg(d) { return '<svg viewBox="0 0 24 24" aria-hidden="true">' + d + '</svg>'; }
  document.addEventListener('DOMContentLoaded', function () {
    const bar = document.getElementById('sidebar'), last = bar && bar.querySelector('nav');
    if (!last) return;
    const es = root.lang !== 'en' && /Resumen/.test(bar.textContent);
    const modes = [['light', es ? 'Claro' : 'Light', '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.500 17.500 19 19M5 19l1.500-1.500M17.500 6.500 19 5"/>'],
                   ['dark', es ? 'Oscuro' : 'Dark', '<path d="M20 14.500A8 8 0 0 1 9.500 4 8 8 0 1 0 20 14.500z"/>'],
                   ['auto', es ? 'Automático' : 'Automatic', '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>']];
    const tools = document.createElement('div');
    tools.className = 'side-tools';
    tools.innerHTML = '<div class="side-theme" role="group" aria-label="' + (es ? 'Tema' : 'Theme') + '">' + modes.map(function (m) {
      return '<button type="button" data-mode="' + m[0] + '" title="' + m[1] + '" aria-label="' + m[1] + '">' + svg(m[2]) + '</button>';
    }).join('') + '</div><button type="button" class="side-fold">' + svg('<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9 4v16M16 10l-2 2 2 2"/>') + '</button>';
    last.after(tools);
    const fold = tools.querySelector('.side-fold'), theme = tools.querySelector('.side-theme');
    function label() {
      const min = root.classList.contains('side-min');
      fold.title = min ? (es ? 'Desplegar el menú' : 'Expand menu') : (es ? 'Plegar el menú' : 'Collapse menu');
      fold.setAttribute('aria-label', fold.title);
      bar.querySelectorAll('.nav-link').forEach(function (a) { a.title = min ? a.textContent.trim() : ''; });
    }
    fold.addEventListener('click', function () {
      write('side-min', root.classList.toggle('side-min') ? '1' : '0');
      label();
      window.dispatchEvent(new Event('resize'));
    });
    theme.addEventListener('click', function (e) {
      const b = e.target.closest('button');
      if (!b) return;
      // folded there is room for one button: it steps through the three
      const mode = root.classList.contains('side-min') && matchMedia('(min-width:768px)').matches
        ? modes[(modes.findIndex(function (m) { return m[0] === b.dataset.mode; }) + 1) % 3][0] : b.dataset.mode;
      write('theme-mode', mode);
      apply();
    });
    apply();
    label();
  });
})();

/* Extends Mate's own Tailwind config, so every slate-* utility picks up the new neutrals. */
(function () {
  const config = tailwind.config || {};
  const theme = (config.theme = config.theme || {});
  const extend = (theme.extend = theme.extend || {});
  extend.colors = Object.assign({}, extend.colors, {
    brand: '#2cc4b1',
    slate: {
      100: '#eff0f2', 200: '#e0e2e6', 300: '#c6cad1', 400: '#a6abb3', 500: '#a3a9b3',
      600: '#383b41', 700: '#40454f', 750: '#323640', 800: '#262930', 900: '#1f2229', 950: '#08090a'
    }
  });
  extend.fontFamily = Object.assign({}, extend.fontFamily, {
    sans: ['-apple-system', 'BlinkMacSystemFont', '"Segoe UI Variable Text"', '"Segoe UI"', 'Roboto', 'system-ui', 'sans-serif']
  });
  extend.fontSize = Object.assign({}, extend.fontSize, {
    xs: ['0.8125rem', { lineHeight: '1.15rem' }]
  });
  tailwind.config = config;
})();

/* No emoji anywhere: they arrive from templates, translations, Python strings and chart scripts,
   so they are cleaned where they all meet, in the page, including what HTMX swaps in later. */
(function () {
  const ICONS = {
    '📍': 'pin', '✏': 'edit', '✎': 'edit', '📝': 'edit', '🗑': 'trash', '🔍': 'search', '🔎': 'search', '🔄': 'refresh', '♻': 'refresh', '🔀': 'refresh',
    '⏳': 'wait', '⏱': 'clock', '🕒': 'clock', '⚠': 'warn', '⛔': 'warn', '🛑': 'warn', 'ℹ': 'info', '❓': 'info', '💡': 'info', '🔒': 'lock', '🔐': 'lock',
    '🔓': 'unlock', '➕': 'plus', '⚡': 'bolt', '🔌': 'plug', '🔋': 'battery', '⚙': 'gear', '🔧': 'gear', '🧰': 'gear', '📊': 'chart', '📈': 'chart',
    '🎯': 'target', '🗺': 'map', '🌍': 'map', '🧭': 'map', '🚗': 'car', '⛽': 'fuel', '🛢': 'fuel', '💶': 'wallet', '🧾': 'wallet', '🆓': 'wallet',
    '🌡': 'temp', '❄': 'snow', '🧊': 'snow', '🔥': 'fire', '🏠': 'home', '🔗': 'link', '🔑': 'key', '🔔': 'bell', '💾': 'save', '📒': 'doc',
    '📆': 'clock', '📅': 'clock', '☁': 'cloud', '📡': 'cloud', '🚀': 'bolt',
    '📦': 'box', '🚪': 'door', '🪟': 'window', '☀': 'sun', '📲': 'phone'
  };
  const DOTS = { '🔴': '#f87171', '🟢': '#4ade80', '🟠': '#fb923c', '🟡': '#facc15', '⚪': '#a3a9b3' };
  // Everything pictographic, keeping the typographic marks Mate uses as controls (✓ ✗ ✕ ◀ ▶)
  const EMOJI = /(?![✓✔✕✖✗✘★☆◀▶])(?:[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{2300}-\u{23FF}\u{2B00}-\u{2BFF}\u{2139}]|✎|[\u{25CB}\u{25CF}](?= \p{L}))[\u{FE0F}\u{200D}\u{20E3}]*/gu;

  function icon(name) {
    const i = document.createElement('i');
    i.className = 'mi mi-' + name;
    i.setAttribute('aria-hidden', 'true');
    return i;
  }

  function cleanText(node) {
    const text = node.nodeValue;
    EMOJI.lastIndex = 0;
    if (!EMOJI.test(text)) return;
    const el = node.parentElement;
    if (!el || el.closest('script, style, textarea, [contenteditable="true"]')) return;
    if (el.matches('.nav-link > span:first-child')) { node.nodeValue = ''; return; }
    EMOJI.lastIndex = 0;
    const found = (text.match(EMOJI) || []).map(function (e) { return e.replace(/[\u{FE0F}\u{200D}\u{20E3}]/gu, ''); });
    let rest = text.replace(EMOJI, '').replace(/^\s*\+\s*(?=\S)/, '').replace(/ {2,}/g, ' ');
    // calendar cells say how many: "2🚗" reads "×2"
    if (/^\s*\d+\s*$/.test(rest) && el.closest('.cal-day')) { node.nodeValue = '×' + rest.trim(); return; }
    // an <option> with no value submits its own text: keep what it submitted
    if (el.tagName === 'OPTION' && !el.hasAttribute('value')) el.setAttribute('value', el.textContent);
    let dot = DOTS[found[0]];
    // Mate gives locking and unlocking the same open padlock: close it on the locked rows
    const event = el.matches('.ev-ic') && el.closest('.event-row[data-kind="unlocked"]');
    if (event && /^(Bloqueado|Locked)/.test(event.querySelector('.ev-txt strong').textContent)) found[0] = '🔒';
    const svg = el.namespaceURI === 'http://www.w3.org/2000/svg';
    const alone = !rest.trim() && el.childNodes.length === 1;
    node.nodeValue = rest.trim() ? rest.replace(/^\s+/, el.firstChild === node ? '' : ' ') : '';
    if (svg || el.tagName === 'OPTION' || el.tagName === 'TITLE') return;
    if (dot) {
      const d = document.createElement('i');
      d.className = 'mi-dot'; d.style.background = dot;
      el.insertBefore(d, node);
    } else if (alone && ICONS[found[0]]) {
      el.insertBefore(icon(ICONS[found[0]]), node);
    }
  }

  function clean(root) {
    if (root.nodeType === 3) return cleanText(root);
    if (root.nodeType !== 1) return;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(cleanText);
    [root].concat(Array.from(root.querySelectorAll('[title], [placeholder], [aria-label], [data-tip]'))).forEach(function (el) {
      ['title', 'placeholder', 'aria-label', 'data-tip'].forEach(function (a) {
        const v = el.getAttribute(a);
        if (!v) return;
        EMOJI.lastIndex = 0;
        if (EMOJI.test(v)) el.setAttribute(a, v.replace(EMOJI, '').trim());
      });
    });
  }

  new MutationObserver(function (changes) {
    changes.forEach(function (c) {
      if (c.type === 'characterData') cleanText(c.target);
      else c.addedNodes.forEach(clean);
    });
  }).observe(document.documentElement, { childList: true, subtree: true, characterData: true });

  // Native dialogs (command confirmations) carry emoji too
  ['confirm', 'alert'].forEach(function (name) {
    const original = window[name];
    window[name] = function (message) { return original.call(window, String(message).replace(EMOJI, '').trim()); };
  });
  document.addEventListener('htmx:confirm', function (e) {
    if (e.detail.question) e.detail.question = e.detail.question.replace(EMOJI, '').trim();
  });

  document.addEventListener('DOMContentLoaded', function () {
    clean(document.body);
    document.title = document.title.replace(EMOJI, '').trim();
    navigation();
  });

  /* The whole menu stays in Mate's left sidebar (a drawer on phones), grouped under headings.
     The links are Mate's own, so they stay translated. */
  function navigation() {
    const nav = document.querySelector('#sidebar nav');
    if (!nav) return;
    const link = function (href) { return nav.querySelector('.nav-link[href="' + href + '"]'); };
    const es = link('trips') && link('trips').textContent.includes('Trayectos');
    const L = es ? { drive: 'Actividad', data: 'Análisis', car: 'Coche' } : { drive: 'Activity', data: 'Insights', car: 'Car' };
    ['.', 'trips', 'charges', 'statistics', 'commands', 'vehicle'].forEach(function (h) { const a = link(h); if (a) nav.appendChild(a); });
    [[L.drive, ['map', 'events', 'wallbox', 'reev', 'fuel']],
     [L.data, ['battery', 'report', 'costs']],
     [L.car, ['scheduling', 'prepare-car', 'navigation', 'maintenance']]].forEach(function (g) {
      const links = g[1].map(link).filter(Boolean);
      if (!links.length) return;
      const h = document.createElement('div'); h.className = 'group'; h.textContent = g[0]; nav.appendChild(h);
      links.forEach(function (a) { nav.appendChild(a); });
    });
    ['settings', 'logout'].forEach(function (h) { const a = link(h); if (a) nav.appendChild(a); });
  }
})();

/* Trips and Charges open on the list itself, grouped by day, as the rest of the page moves below it.
   The rows are Mate's own search results for the last 30 days, loaded through htmx. */
document.addEventListener('DOMContentLoaded', function () {
  const page = location.pathname.replace(/\/$/, '').split('/').pop();
  if (page !== 'trips' && page !== 'charges') return;
  const calendar = document.getElementById(page + '-calendar-month-wrap');
  // coming back from a trip adds ?highlight= or ?month=: only a real search keeps Mate's own view
  const searching = /[?&](q|drive_mode|km_|eff_|duration_|date_|station)/.test(location.search);
  if (!calendar || !window.htmx) return;
  const station = page === 'charges' && new URLSearchParams(location.search).get('station');
  if (searching && page !== 'trips' && !station) return;
  const es = document.documentElement.lang === 'es' || /Trayectos|Cargas/.test(document.title);
  const list = document.createElement('section');
  list.id = 'recent';
  const title = calendar.parentElement.querySelector('h1');
  if (!title) return;
  let header = title;
  while (header.parentElement && header.parentElement !== calendar.parentElement) header = header.parentElement;
  // the live panels stay on top: trips in progress, and the charging cards
  if (page === 'trips') (document.getElementById('trip-live-panel') || header).insertAdjacentElement('afterend', list);
  else calendar.insertAdjacentElement('beforebegin', list);
  // A card must exist once: when the calendar or a search shows charges of its own, ours goes
  // (its edit menus and htmx targets are found by id and would hit the upper copy).
  document.body.addEventListener('htmx:afterSwap', function (e) {
    const t = e.detail.target;
    if (page !== 'charges' || list.contains(t) || !t.querySelector || !t.querySelector('[data-charge-id]')) return;
    if (list.classList.contains('view-off')) list.replaceChildren();
    else t.querySelectorAll('[data-charge-id]').forEach(function (card) { card.remove(); });
  });
  list.addEventListener('htmx:afterSettle', group);
  let restore = function () { return false; };
  if (page === 'trips') views(header, list, calendar, es, searching);
  // local calendar day, not UTC: after midnight in Spain it is already today
  function daysAgo(n) { const d = new Date(Date.now() - n * 864e5); return new Date(d.getTime() - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 10); }
  if (page === 'charges') {
    const plain = function () { document.querySelectorAll('#charges-day-drawer .charge-card').forEach(plainType); };
    document.addEventListener('htmx:afterSettle', plain); plain();
    chargeViews(header, list, calendar, es); return;
  }
  paged(list);
  if (!restore()) window.htmx.ajax('GET', 'api/trips/search?date_from=' + daysAgo(30) + '&limit=25', { target: list, swap: 'innerHTML' });

  /* Trips: the totals stay at the top of the page, then one switch: the list, or search and calendar */
  function views(header, list, calendar, es, searching) {
    const main = calendar.parentElement;
    const hero = main.querySelector(':scope > .hero-wrap');
    if (hero) header.insertAdjacentElement('afterend', hero);
    const form = document.getElementById('trips-search-form');
    const search = form && form.parentElement;
    const years = main.querySelector(':scope > .flex button[hx-get^="api/trips/calendar?year="]');
    const energy = main.querySelector(':scope > [hx-get^="api/energy-period"]');
    const tabs = document.createElement('div');
    tabs.id = 'views';
    tabs.className = 'seg-row';
    const buttons = [['list', es ? 'Lista' : 'List'], ['calendar', es ? 'Calendario' : 'Calendar']].map(function (v) {
      const b = document.createElement('button');
      b.type = 'button'; b.dataset.view = v[0]; b.textContent = v[1];
      b.addEventListener('click', function () { localStorage.setItem('trips-view', v[0]); show(v[0]); });
      tabs.appendChild(b);
      return b;
    });
    list.before(tabs);
    // the list has search and filters of its own: the calendar shows Mate's only when opened from a search link
    if (search && !searching) search.hidden = true;
    [search, years && years.parentElement, calendar].forEach(function (el) { if (el) { el.dataset.in = 'calendar'; main.appendChild(el); } });
    list.dataset.in = 'list';
    // consumption goes under the totals, for both views
    // one summary panel: the totals, then where the energy went
    if (hero) {
      const panel = document.createElement('div');
      panel.id = 'summary';
      header.insertAdjacentElement('afterend', panel);
      panel.appendChild(hero);
      if (energy) {
        panel.appendChild(energy);
        // say what the lower half is, and keep the time at the wheel up with the distance
        const explain = function () {
          const title = energy.querySelector('.flex span');
          if (title) title.textContent = es ? 'En qué se ha gastado la energía' : 'Where the energy went';
          const time = energy.querySelector('.grid.grid-cols-2 > div:nth-child(2) .font-bold');
          const dist = hero.querySelector('.t-dist');
          if (!time || !dist) return;
          const note = dist.querySelector('.time') || dist.appendChild(document.createElement('div'));
          note.className = 'time';
          note.textContent = time.textContent.trim() + (es ? ' al volante' : ' at the wheel');
        };
        energy.addEventListener('htmx:afterSettle', explain);
        explain();
      }
      // how much of what was used came back from braking
      const num = function (sel) {
        const el = hero.querySelector(sel + ' .hero-val');
        const t = el ? el.childNodes[0].textContent.trim() : '';
        return parseFloat(es ? t.replace(/\./g, '').replace(',', '.') : t.replace(/,/g, '')) || 0;
      };
      const regen = hero.querySelector('.t-regen'), back = num('.t-regen'), used = num('.t-energy');
      if (regen && back && used) {
        const share = Math.round(back / used * 100);
        regen.style.setProperty('--share', Math.min(share, 100) + '%');
        const note = document.createElement('div');
        note.className = 'share';
        note.textContent = share + (es ? ' % de lo consumido' : '% of the energy used');
        regen.appendChild(note);
      }
    }
    function show(view) {
      main.querySelectorAll(':scope > [data-in]').forEach(function (el) { el.classList.toggle('view-off', el.dataset.in !== view); });
      buttons.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.view === view)); });
    }
    // filter of the list: a place or note, and how far back; Mate's own search endpoint answers
    const bar = document.createElement('div');
    bar.id = 'filter'; bar.dataset.in = 'list';
    const input = document.createElement('input');
    input.type = 'search';
    input.placeholder = es ? 'Buscar lugar o nota' : 'Search place or note';
    input.setAttribute('aria-label', input.placeholder);
    const chips = document.createElement('div');
    chips.className = 'chips';
    let since = daysAgo(30), until = '', wait;
    const memory = 'trips-list', back = new URLSearchParams(location.search).get('highlight');
    function remember(extra) {
      const fields = {};
      more.querySelectorAll('select, input').forEach(function (f) { if (f.value) fields[f.name] = f.value; });
      try { sessionStorage.setItem(memory, JSON.stringify(Object.assign({ since: since, until: until, q: input.value, fields: fields, label: custom.textContent }, extra))); } catch (_) {}
    }
    list.addEventListener('click', function (e) {
      if (e.target.closest('.trip-row')) remember({ rows: list.querySelectorAll('.trip-row').length });
    });
    restore = function () {
      let was = null;
      try { was = back && JSON.parse(sessionStorage.getItem(memory)); } catch (_) {}
      if (!was) return false;
      since = was.since; until = was.until; input.value = was.q || '';
      Object.keys(was.fields || {}).forEach(function (n) { const f = more.querySelector('[name="' + n + '"]'); if (f) f.value = was.fields[n]; });
      picker.set(since, was.label);
      list.addEventListener('htmx:afterSettle', function () {
        const row = list.querySelector('[data-trip-id="' + CSS.escape(back) + '"]');
        if (row) row.scrollIntoView({ block: 'center' });
      }, { once: true });
      load(Math.max(25, Math.ceil((was.rows || 25) / 25) * 25));
      return true;
    };
    function load(rows) {
      const q = input.value.trim();
      // one source element per filter: htmx then drops a slower answer to an earlier filter
      const query = new URLSearchParams({ date_from: since });
      if (until) query.set('date_to', until);
      if (q) query.set('q', q);
      let used = 0;
      more.querySelectorAll('select, input').forEach(function (f) { if (f.value) { query.set(f.name, f.value); used += 1; } });
      toggle.dataset.count = used || '';
      query.set('limit', String(rows > 25 ? rows : 25));
      window.htmx.ajax('GET', 'api/trips/search?' + query, { source: bar, target: list, swap: 'innerHTML' });
    }
    input.addEventListener('input', function () { clearTimeout(wait); wait = setTimeout(function () { load(); }, 300); });
    const picker = dates(es, function (from, to) { since = from; until = to; load(); });
    const custom = picker.button, pop = picker.pop;
    chips.appendChild(custom);
    // the rest of Mate's own search: drive mode, distance and duration
    const toggle = el('button', 'filters', es ? 'Filtros' : 'Filters');
    toggle.setAttribute('aria-expanded', 'false');
    const more = el('div', 'more-filters');
    more.hidden = true;
    function field(label, control, name) {
      const wrap = el('label', '', '');
      control.name = name;
      wrap.append(el('span', '', label), control);
      more.appendChild(wrap);
      control.addEventListener(control.tagName === 'SELECT' ? 'change' : 'input', function () { clearTimeout(wait); wait = setTimeout(function () { load(); }, 300); });
    }
    function number(step) { const n = document.createElement('input'); n.type = 'number'; n.min = '0'; n.step = step; n.inputMode = 'decimal'; return n; }
    const mode = document.createElement('select');
    // Mate's own options, in the page's language
    document.querySelectorAll('#trips-search-form select[name="drive_mode"] option').forEach(function (o) { const copy = o.cloneNode(true); if (!copy.value) copy.textContent = es ? 'Todos' : 'All'; mode.appendChild(copy); });
    field(es ? 'Modo de conducción' : 'Drive mode', mode, 'drive_mode');
    field(es ? 'Distancia mínima (km)' : 'Shortest (km)', number('0.1'), 'km_min');
    field(es ? 'Distancia máxima (km)' : 'Longest (km)', number('0.1'), 'km_max');
    field(es ? 'Duración mínima (min)' : 'At least (min)', number('1'), 'duration_min');
    const clear = el('button', 'clear', es ? 'Quitar filtros' : 'Clear filters');
    clear.addEventListener('click', function () { more.querySelectorAll('select, input').forEach(function (f) { f.value = ''; }); load(); });
    more.appendChild(clear);
    toggle.addEventListener('click', function () { more.hidden = !more.hidden; toggle.setAttribute('aria-expanded', String(!more.hidden)); });
    bar.append(input, toggle, chips, pop, more);
    list.before(bar);
    // three named blocks: what is happening now, the totals, the history
    const heading = function (text) { const h = document.createElement('h2'); h.className = 'section'; h.textContent = text; return h; };
    tabs.before(heading(es ? 'Historial' : 'History'));
    const summary = document.getElementById('summary');
    if (summary) summary.before(heading(es ? 'Resumen de todos los trayectos' : 'All trips at a glance'));
    const live = document.getElementById('trip-live-panel');
    if (live) {
      header.insertAdjacentElement('afterend', live);
      live.dataset.title = es ? 'Ahora' : 'Now';
      live.classList.toggle('charts', localStorage.getItem('trip-charts') === '1');
    }
    show(searching ? 'calendar' : localStorage.getItem('trips-view') === 'calendar' ? 'calendar' : 'list');
  }

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text) n.textContent = text;
    if (tag === 'button') n.type = 'button';
    return n;
  }

  /* A period: the usual ones, or any two days on a month */
  function dates(es, pick) {
    const year = new Date().getFullYear() + '-01-01';
    const presets = [[es ? 'Últimos 7 días' : 'Last 7 days', es ? '7 días' : '7 days', daysAgo(7)],
      [es ? 'Últimos 30 días' : 'Last 30 days', es ? '30 días' : '30 days', daysAgo(30)],
      [es ? 'Últimos 90 días' : 'Last 90 days', es ? '90 días' : '90 days', daysAgo(90)],
      [es ? 'Este año' : 'This year', es ? 'Este año' : 'This year', year],
      [es ? 'Todo' : 'All time', es ? 'Todo' : 'All', '2000-01-01']];
    let chosen = 1;
    // any range of dates: a month to tap the first and the last day on
    const locale = es ? 'es-ES' : 'en-GB';
    const short = function (v) { return new Date(v + 'T12:00').toLocaleDateString(locale, { day: 'numeric', month: 'short' }).replace('.', ''); };
    const custom = document.createElement('button');
    custom.type = 'button'; custom.className = 'dates';
    custom.setAttribute('aria-expanded', 'false');
    custom.textContent = presets[chosen][0];
    const pop = document.createElement('div');
    pop.className = 'cal'; pop.hidden = true;
    let month = new Date(), first = '', last = '';
    function open(state) { pop.hidden = !state; custom.setAttribute('aria-expanded', String(state)); if (state) draw(); }
    function draw() {
      const y = month.getFullYear(), m = month.getMonth(), today = daysAgo(0);
      const head = el('div', 'cal-head');
      const name = month.toLocaleDateString(locale, { month: 'long', year: 'numeric' }).replace(' de ', ' ');
      [['‹', -1], null, ['›', 1]].forEach(function (step) {
        if (!step) { head.appendChild(el('strong', '', name.charAt(0).toUpperCase() + name.slice(1))); return; }
        const arrow = el('button', 'cal-step', step[0]);
        arrow.setAttribute('aria-label', step[1] < 0 ? (es ? 'Mes anterior' : 'Previous month') : (es ? 'Mes siguiente' : 'Next month'));
        arrow.addEventListener('click', function () { month = new Date(y, m + step[1], 1); draw(); });
        if (step[1] > 0) arrow.disabled = y * 12 + m >= new Date().getFullYear() * 12 + new Date().getMonth();
        head.appendChild(arrow);
      });
      const grid = el('div', 'cal-grid');
      (es ? 'L M X J V S D' : 'M T W T F S S').split(' ').forEach(function (d) { grid.appendChild(el('span', 'cal-week', d)); });
      for (let i = (new Date(y, m, 1).getDay() + 6) % 7; i > 0; i--) grid.appendChild(el('span'));
      for (let d = 1; d <= new Date(y, m + 1, 0).getDate(); d++) {
        const v = y + '-' + String(m + 1).padStart(2, '0') + '-' + String(d).padStart(2, '0');
        const day = el('button', 'cal-day', String(d));
        day.dataset.day = v;
        day.disabled = v > today;
        if (v === today) day.classList.add('today');
        if (v === first || v === last) day.classList.add('end');
        if (first && last && first !== last && v >= first && v <= last) day.classList.add(v === first ? 'from' : v === last ? 'to' : 'in');
        day.addEventListener('click', function () {
          if (!first || last) { first = v; last = ''; }
          else if (v < first) { last = first; first = v; }
          else last = v;
          draw();
        });
        grid.appendChild(day);
      }
      const foot = el('div', 'cal-foot');
      const text = !first ? (es ? 'Elige el primer día' : 'Pick the first day')
        : !last ? short(first) + (es ? ' · elige el último' : ' · pick the last')
        : first === last ? short(first) : short(first) + ' → ' + short(last);
      const apply = el('button', 'cal-apply', es ? 'Aplicar' : 'Apply');
      apply.disabled = !first;
      apply.addEventListener('click', function () {
        const since = first, until = last || first;
        const num = function (v) { return +v.slice(8) + '/' + +v.slice(5, 7); };
        custom.textContent = since === until ? short(since) : since.slice(0, 7) === until.slice(0, 7) ? +since.slice(8) + '–' + short(until) : num(since) + '–' + num(until);
        chosen = -1; open(false); pick(since, until);
      });
      foot.append(el('span', '', text), apply);
      const quick = el('div', 'cal-presets');
      presets.forEach(function (p, i) {
        const b = el('button', 'cal-preset', p[1]);
        b.setAttribute('aria-pressed', String(i === chosen && !first));
        b.addEventListener('click', function () {
          chosen = i; first = last = ''; month = new Date();
          custom.textContent = p[0]; open(false); custom.focus(); pick(p[2], '');
        });
        quick.appendChild(b);
      });
      pop.replaceChildren(quick, head, grid, foot);
    }
    custom.addEventListener('click', function () { open(pop.hidden); });
    // a click anywhere else closes it; redrawn days are no longer in the page, so read the path
    document.addEventListener('click', function (e) { const path = e.composedPath(); if (path.indexOf(pop) < 0 && path.indexOf(custom) < 0) open(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !pop.hidden) { open(false); custom.focus(); } });
    return { set: function (from, label) { chosen = presets.findIndex(function (p) { return p[0] === label; }); custom.textContent = label; }, button: custom, pop: pop };
  }

  /* Charges, like Trips: what is happening now, the totals, then the history as list or calendar */
  function chargeViews(header, list, calendar, es) {
    const main = calendar.parentElement;
    const heading = function (text) { const h = document.createElement('h2'); h.className = 'section'; h.textContent = text; return h; };
    const form = document.getElementById('charges-search-form');
    const search = form && form.parentElement;
    const years = main.querySelector(':scope > .flex button[hx-get^="api/charges/calendar?year="]');
    const add = main.querySelector('#ch-add, #manual-charge-form');
    const live = main.querySelector(':scope > .grid');
    if (live && !document.getElementById('ch-now')) { live.id = 'ch-now'; live.before(heading(es ? 'Ahora' : 'Now')); }
    const summary = document.getElementById('ch-summary');
    const tabs = document.createElement('div');
    tabs.id = 'views';
    tabs.className = 'seg-row';
    const bar = document.createElement('div');
    bar.id = 'filter'; bar.dataset.in = 'list';
    const input = document.createElement('input');
    input.type = 'search';
    input.placeholder = es ? 'Buscar lugar o nota' : 'Search place or note';
    input.setAttribute('aria-label', input.placeholder);
    const chips = document.createElement('div');
    chips.className = 'chips';
    let since = station ? '2000-01-01' : daysAgo(30), until = '', wait;
    // Mate's own filters, copied into the list's bar
    const toggle = document.createElement('button');
    toggle.type = 'button'; toggle.className = 'filters'; toggle.textContent = es ? 'Filtros' : 'Filters';
    toggle.setAttribute('aria-expanded', 'false');
    const more = document.createElement('div');
    more.className = 'more-filters'; more.hidden = true;
    function load() {
      const query = new URLSearchParams({ date_from: since });
      if (until) query.set('date_to', until);
      if (station) query.set('station', station);
      if (input.value.trim()) query.set('q', input.value.trim());
      let used = 0;
      more.querySelectorAll('select, input').forEach(function (f) { if (f.value) { query.set(f.name, f.value); used += 1; } });
      toggle.dataset.count = used || '';
      window.htmx.ajax('GET', 'api/charges/search?' + query, { source: bar, target: list, swap: 'innerHTML' });
    }
    const later = function () { clearTimeout(wait); wait = setTimeout(load, 300); };
    if (form) form.querySelectorAll('select[name], input[type="number"]').forEach(function (f) {
      const label = document.createElement('label'), name = document.createElement('span'), control = f.cloneNode(true);
      name.textContent = f.placeholder || (es ? 'Tipo' : 'Type');
      control.removeAttribute('class'); control.removeAttribute('placeholder');
      label.append(name, control); more.appendChild(label);
      control.addEventListener(control.tagName === 'SELECT' ? 'change' : 'input', later);
    });
    const clear = document.createElement('button');
    clear.type = 'button'; clear.className = 'clear'; clear.textContent = es ? 'Quitar filtros' : 'Clear filters';
    clear.addEventListener('click', function () { more.querySelectorAll('select, input').forEach(function (f) { f.value = ''; }); load(); });
    more.appendChild(clear);
    toggle.addEventListener('click', function () { more.hidden = !more.hidden; toggle.setAttribute('aria-expanded', String(!more.hidden)); });
    input.addEventListener('input', later);
    const picker = dates(es, function (from, to) { since = from; until = to; load(); });
    chips.appendChild(picker.button);
    bar.append(input, toggle, chips, picker.pop, more);
    if (station) picker.set('', es ? 'Todo' : 'All time');
    // nothing found: say in which dates it was looked for, and offer the rest
    list.addEventListener('htmx:afterSettle', function () {
      if (list.querySelector('.charge-card') || !list.childElementCount) return;
      const asked = input.value.trim() || toggle.dataset.count, span = picker.button.textContent, all = since === '2000-01-01' && !until;
      const when = all ? '' : /^(Últimos|Last)/.test(span) ? (es ? ' en los ' : ' in the ') + span.toLowerCase() : /^(Este|This)/.test(span) ? ' ' + span.toLowerCase() : es ? ' en esas fechas' : ' on those dates';
      const box = document.createElement('div'), p = document.createElement('p');
      box.className = 'ch-none-found';
      p.textContent = (asked ? (es ? 'Ninguna carga coincide' : 'No charge matches') : (es ? 'No hay cargas' : 'No charges')) + when + '.';
      box.appendChild(p);
      if (!all) {
        const b = document.createElement('button');
        b.type = 'button'; b.textContent = asked ? (es ? 'Buscar en todas' : 'Search them all') : (es ? 'Ver todas' : 'See them all');
        b.addEventListener('click', function () { since = '2000-01-01'; until = ''; picker.set('', es ? 'Todo' : 'All time'); load(); });
        box.appendChild(b);
      }
      list.replaceChildren(box);
    });

    list.dataset.in = 'list';
    list.before(tabs, bar);
    tabs.before(heading(es ? 'Historial' : 'History'));
    if (summary) tabs.previousElementSibling.before(summary);
    if (search) search.hidden = true;
    [years && years.parentElement, calendar].forEach(function (el) { if (el) { el.dataset.in = 'calendar'; main.appendChild(el); } });
    // adding or importing past charges is the odd job: last, for both views
    if (add) main.appendChild(add.closest('.card'));
    // coming from the map for one place: its charges first, what the car is doing after them
    if (station) {
      const now = document.getElementById('ch-now'), title = now && now.previousElementSibling;
      if (title) { const last = add && add.closest('.card'); if (last) last.before(title, now); else main.append(title, now); }
    }

    const buttons = [['list', es ? 'Lista' : 'List'], ['calendar', es ? 'Calendario' : 'Calendar']].map(function (v) {
      const b = document.createElement('button');
      b.type = 'button'; b.dataset.view = v[0]; b.textContent = v[1];
      b.addEventListener('click', function () { localStorage.setItem('charges-view', v[0]); show(v[0]); });
      tabs.appendChild(b);
      return b;
    });
    let seen = false;
    function show(view) {
      main.querySelectorAll(':scope > [data-in]').forEach(function (el) { el.classList.toggle('view-off', el.dataset.in !== view); });
      buttons.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.view === view)); });
      // one card per charge on the page: each view draws its own when it comes up
      if (view === 'list') { calendar.querySelectorAll('[data-charge-id]').forEach(function (c) { c.remove(); }); load(); }
      else {
        list.replaceChildren();
        // coming from the list, the month is asked again: what was edited there changes its totals
        if (seen) window.htmx.ajax('GET', calendar.getAttribute('hx-get'), { target: calendar, swap: 'innerHTML' });
      }
      seen = true;
    }
    // the "to confirm" banner and the map's links point at a charge of the calendar
    show(/[?&](highlight|month)=/.test(location.search) || localStorage.getItem('charges-view') === 'calendar' ? 'calendar' : 'list');
  }

  function paged(list) {
    let url = '', offset = 0, more = false, busy = false, round = 0;
    const end = document.createElement('div');
    end.id = 'recent-end';
    end.setAttribute('role', 'status');
    let near = false;
    const watcher = new IntersectionObserver(function (entries) { near = entries[0].isIntersecting; if (near) next(); }, { rootMargin: '0px 0px 40px' });
    // a new first page: a filter changed, and what was still on its way belongs to the old one
    list.addEventListener('htmx:afterSwap', function (e) {
      if (e.detail.target !== list) return;
      url = e.detail.pathInfo.requestPath; offset = Math.max(25, +new URLSearchParams(url.split('?')[1]).get('limit') || 25); busy = false; round += 1;
      more = e.detail.xhr.getResponseHeader('X-More') === '1';
      place();
    });
    function place() {
      watcher.unobserve(end);
      end.textContent = '';
      end.className = more ? '' : 'done';
      if (!more) {
        // a long list says where it stops; a short one needs no telling
        const rows = list.querySelectorAll('.trip-row').length;
        if (rows <= 25) { end.remove(); return; }
        end.textContent = es ? 'No hay más trayectos' : 'No more trips';
        list.appendChild(end);
        return;
      }
      list.appendChild(end);
      watcher.observe(end);
    }
    // the shape of the cards to come, so the page does not jump when they land
    function waiting() {
      const say = document.createElement('span');
      say.className = 'sr-only';
      say.textContent = es ? 'Cargando más trayectos' : 'Loading more trips';
      end.replaceChildren(say);
      for (let i = 0; i < 3; i += 1) {
        const ghost = document.createElement('div');
        ghost.className = 'ghost';
        ghost.setAttribute('aria-hidden', 'true');
        ghost.innerHTML = '<i></i><b></b><b></b><b></b>';
        end.appendChild(ghost);
      }
    }
    function next() {
      if (!more || busy) return;
      busy = true;
      const mine = round;
      waiting();
      // long enough to be seen: an answer in a few ms would only flash
      const pause = new Promise(function (done) { setTimeout(done, 450); });
      Promise.all([fetch(url + '&offset=' + offset, { headers: { 'HX-Request': 'true' } }), pause]).then(function (got) {
        const r = got[0];
        if (!r.ok) throw new Error(r.status);
        const again = r.headers.get('X-More') === '1';
        return r.text().then(function (html) {
          if (mine !== round) return;
          const page = document.createElement('div');
          page.innerHTML = html;
          const rows = list.querySelector('.space-y-1');
          page.querySelectorAll(':scope > .space-y-1 > .trip-row').forEach(function (row, i) {
            row.classList.add('arrive');
            row.style.setProperty('--i', Math.min(i, 6));
            row.addEventListener('animationend', function () { row.classList.remove('arrive'); }, { once: true });
            rows.appendChild(row);
            window.htmx.process(row);
          });
          const extra = page.querySelector(':scope > details');
          if (extra) list.appendChild(extra);
          offset += 25; more = again; busy = false;
          place();
          list.dispatchEvent(new CustomEvent('htmx:afterSettle', { bubbles: true, detail: { target: list } }));
        });
      }).catch(function () {
        if (mine !== round) return;
        busy = false;
        end.textContent = '';
        const retry = document.createElement('button');
        retry.type = 'button';
        retry.textContent = es ? 'No se han podido cargar más. Reintentar' : 'Could not load more. Retry';
        retry.addEventListener('click', next);
        end.appendChild(retry);
      });
    }
  }

  /* In a row, the kind of charge is only read; it is changed on the charge's page. */
  function plainType(card) {
    const s = card.querySelector('summary .charge-type-selector');
    if (!s) return;
    const b = [...s.querySelectorAll('button')].find(function (x) { return /ct-menu/.test(x.getAttribute('onclick') || ''); });
    const said = b ? b.textContent.replace(/[▼❓✎⚡]/g, '').trim() : '';
    const names = { AC: 'Pública AC', DC: 'Pública DC', HPC: 'Ultrarrápida', Gratis: 'Pública gratis' };
    const p = document.createElement('p');
    p.className = 'ct-text' + (b && b.classList.contains('ct-unknown') ? ' ask' : '');
    p.textContent = (es ? names[said] || said : said) + (s.querySelector('[aria-pressed="true"]') ? (es ? ', gratis' : ', free') : '');
    s.replaceWith(p);
    // "gratis" is the price: 0,00 € beside it says it twice
    const cost = card.querySelector('summary [id^="cost-"]');
    if (cost && (/^(FREE|Gratis|Free)$/i.test(said) || /, (gratis|free)$/.test(p.textContent)) && !/[1-9]/.test((cost.firstChild || cost).textContent)) cost.remove();
  }
  function group() {
    let last = null, head = null, count = 0;
    list.querySelectorAll('h2.day').forEach(function (h) { h.remove(); });
    list.querySelectorAll(page === 'trips' ? '.trip-row' : '.charge-card').forEach(function (row) {
      const date = row.querySelector('.leading-tight');
      if (!date || !/\d{4}$/.test(date.textContent.trim())) return;
      const day = date.textContent.trim();
      if (page === 'charges') plainType(row);
      date.hidden = true;
      // "68,8→65,2% (−3,6%)" reads "68,8 → 65,2 %"; the change stays as a tooltip
      const soc = page === 'trips' && row.querySelector('.trip-soc > div:last-child:not(.soc-mini)');
      const parts = soc && soc.textContent.trim().match(/^([\d.,]+)→([\d.,]+)%\s*\((.+)\)$/);
      if (parts) { soc.textContent = parts[1] + ' → ' + parts[2] + ' %'; soc.title = parts[3]; }
      // a plain trip address: no "back to these search results" that would reopen another layout
      if (page === 'trips') row.setAttribute('href', 'trips/' + row.dataset.tripId);
      if (day !== last) {
        head = document.createElement('h2');
        head.className = 'day';
        row.parentElement.insertBefore(head, row);
        last = day; count = 0;
      }
      count += 1;
      const what = page === 'trips' ? (es ? ['trayecto', 'trayectos'] : ['trip', 'trips']) : (es ? ['carga', 'cargas'] : ['charge', 'charges']);
      head.textContent = day;
      if (count > 1) {
        const many = document.createElement('span');
        many.textContent = count + ' ' + what[1];
        head.append(' ', many);
      }
    });
  }
});
document.addEventListener('DOMContentLoaded', function () {
  document.body.dataset.page = location.pathname.replace(/\/$/, '').split('/').pop() || 'overview';
  if (document.querySelector('.nav-link[href="trips"]') && /Trayectos/.test(document.querySelector('.nav-link[href="trips"]').textContent)) document.body.dataset.es = '1';
});

/* Trip charts (the one of a trip in progress and the trip page's): the values that matter as figures,
   then one clean band per measure with a single scale. Mate's own chart does the drawing. */
(function () {
  const draw = window.mateBandChart;
  if (!draw) return;
  window.mateBandChart = Object.assign(function (el, o) {
    if (el.id === 'tyre-history-chart') return tyres(el, o);
    // folded away it has no width: drawn when it is opened
    const fold = el.closest('details.cn-chart:not([open])');
    if (fold) { fold.addEventListener('toggle', function () { if (el.isConnected && fold.open) window.mateBandChart(el, o); }, { once: true }); return; }
    // the battery is called the same everywhere
    if (el.id === 'stats-chart-plot' && o.lines) Object.values(o.lines).forEach(function (l) { if (l.name === 'SoC') l.name = document.body.dataset.es === '1' ? 'Batería' : 'Battery'; });
    if (el.closest('#ch-page, #ch-now') && o.lines) ['power', 'wallbox', 'soc'].forEach(function (id) {
      const line = o.lines[id];
      if (line) line.name = line.name.replace(/ \([A-Z]{2}\)$/, '').replace(/^SoC$/, document.body.dataset.es === '1' || /^Cargas/.test(document.title) ? 'Batería' : 'Battery');
    });
    // the time left is said in words, or is over; the battery's heat gets a colour of its own
    if (el.closest('#ch-page, #ch-now') && o.lines && o.lines.remaining && o.bands && o.bands[0]) {
      o.bands[0].ids = o.bands[0].ids.filter(function (id) { return id !== 'remaining'; });
      if (o.bands[0].right === 'remaining') o.bands[0].right = null;
    }
    if (o.lines && o.lines.batt && o.lines.batt.color === '#facc15') o.lines.batt.color = '#a78bfa';
    // a charge's chart ends where its card's text does: a last hour that would stick out is written up to its mark
    if (el.closest('#ch-page')) new MutationObserver(function () {
      const plot = el.querySelector('.apexcharts-grid'), hours = [...el.querySelectorAll('.apexcharts-xaxis-texts-g > text')].filter(function (t) { return t.textContent.trim(); }), last = hours[hours.length - 1];
      if (plot && last && !last.dataset.end && last.getBoundingClientRect().right > plot.getBoundingClientRect().right + 1) last.dataset.end = '';
      const near = function (a, b) { return a && b && b.getBoundingClientRect().left - a.getBoundingClientRect().right < 16; };
      if (hours.length > 4 && !hours.some(function (t) { return 'near' in t.dataset; })) {
        const first = near(hours[0], hours[1]), end = near(hours[hours.length - 2], last);
        if (first || end) { hours[1].dataset.near = ''; hours[hours.length - 2].dataset.near = ''; }
      }
    }).observe(el, { childList: true, subtree: true });
    if (el.id !== 'trip-profile') return draw(el, o);
    // a trip's page is still being read when Mate asks for its charts: once it is whole
    if (el.closest('.tr-page')) {
      const go = function () { cards(el, o, document.body.dataset.es === '1'); };
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
      return;
    }
    const es = document.documentElement.lang === 'es' || o.decimalComma || /Trayect/.test(document.title);
    const live = !!el.closest('#trip-live-panel');
    const lines = o.lines;
    const seen = function (id) { return (lines[id] && lines[id].data || []).filter(function (v) { return v != null; }); };
    const last = function (id) { const v = seen(id); return v.length ? v[v.length - 1] : null; };
    const num = function (v, dec) { const t = (+v).toFixed(dec || 0); return es ? t.replace('.', ',') : t; };
    const name = function (id) { return lines[id].name; };
    const panel = el.closest('#trip-live-panel'), card = el.closest('[data-trip]');
    el.parentElement.querySelectorAll('.trip-now, .trip-live, .trip-legend, .more').forEach(function (n) { n.remove(); });
    function node(tag, cls, text) {
      const n = document.createElement(tag);
      if (cls) n.className = cls;
      if (text != null) n.textContent = text;
      return n;
    }
    // a figure with its unit and, under it, what it is
    function figure(cls, value, unit, label) {
      const d = node('div', cls), v = node('b', '', value);
      v.appendChild(node('small', '', ' ' + unit));
      d.append(v, node('span', '', label));
      return d;
    }
    if (panel && card) {
      // the trip in progress: what is happening now, what it adds up to, the rest in one line
      const trip = JSON.parse(card.dataset.trip);
      const times = trip.points.map(function (p) { return Date.parse(p.recorded_at); });
      const seconds = times.length > 1 ? (times[times.length - 1] - times[0]) / 1000 : 0;
      let regen = 0;
      trip.points.forEach(function (p, i) {
        const dt = i ? (times[i] - times[i - 1]) / 1000 : 0;
        // only between readings close enough to stand for the time between them
        if (p.power_kw < 0 && dt > 0 && dt <= 60) regen -= p.power_kw * dt / 3600;
      });
      const km = trip.km;
      const used = trip.capacity && trip.start_soc != null && trip.soc != null ? (trip.start_soc - trip.soc) * trip.capacity / 100 : null;
      const box = node('div', 'trip-live');

      // Mate's own badge says whether the reading is fresh, or how old it is
      const badge = card.querySelector(':scope > .px-4 .ml-auto');
      const stale = !!badge && badge.classList.contains('text-amber-400');
      const head = node('header');
      const title = node('h3', '', es ? 'En marcha' : 'Driving');
      const state = node('span', stale ? 'state stale' : 'state', stale ? badge.textContent.trim() : (es ? 'En directo' : 'Live'));
      const since = times.length ? new Date(times[0]).toLocaleTimeString(es ? 'es-ES' : 'en-GB', { hour: '2-digit', minute: '2-digit' }) : '';
      const when = node('p', '', (es ? 'Desde las ' : 'Since ') + since + ' · ' + Math.round(seconds / 60) + ' min');
      head.append(title, state, when);

      const now = node('div', 'now');
      if (seen('speed').length) now.appendChild(figure('speed', num(last('speed')), lines.speed.unit, name('speed')));
      const p = last('power');
      if (p != null) now.appendChild(figure(p < 0 ? 'regen' : 'power', num(Math.abs(p)), 'kW', p < 0 ? (es ? 'Regenerando' : 'Regenerating') : (es ? 'Potencia' : 'Power')));
      if (seen('soc').length) {
        const level = figure('battery', num(last('soc'), 1), '%', '');
        const bar = node('i', 'bar'), fill = node('i');
        fill.style.width = Math.max(0, Math.min(100, last('soc'))) + '%';
        bar.appendChild(fill);
        level.querySelector('span').before(bar);
        level.querySelector('span').textContent = seen('range').length
          ? (es ? 'Batería · ' : 'Battery · ') + num(last('range')) + ' ' + lines.range.unit + (es ? ' de autonomía' : ' of range')
          : (es ? 'Batería' : 'Battery');
        now.appendChild(level);
      }

      const totals = node('dl', 'totals');
      function total(label, value, unit) {
        const d = node('div'), v = node('dd', '', value == null ? '—' : value);
        if (value != null) v.appendChild(node('small', '', ' ' + unit));
        d.append(node('dt', '', label), v); totals.appendChild(d);
      }
      total(es ? 'Recorrido' : 'Driven', km == null ? null : num(km), 'km');
      total(es ? 'Consumido' : 'Used', used == null || used < 0 ? null : num(used, 2), 'kWh');
      // the odometer counts whole kilometres: under 2 km the average would be noise
      total(es ? 'Consumo medio' : 'Average use', used > 0 && km >= 2 ? num(used / km * 100, 1) : null, 'kWh');
      total(es ? 'Regenerado' : 'Regenerated', p == null ? null : num(regen, 2), 'kWh');

      const rest = [];
      if (km && seconds) rest.push((es ? 'Velocidad media ' : 'Average speed ') + num(km / seconds * 3600) + ' km/h');
      if (seen('speed').length) rest.push((es ? 'máxima ' : 'top ') + num(Math.max.apply(null, seen('speed'))) + ' ' + lines.speed.unit);
      if (seen('batt').length) rest.push((es ? 'batería a ' : 'pack at ') + num(last('batt')) + ' ' + lines.batt.unit);
      const note = node('p', 'rest', rest.join(' · ') + '. ' + (es ? 'El consumo es una estimación hasta que acabe el viaje.' : 'Energy is an estimate until the trip ends.'));

      box.append(head, now, totals, note);
      el.before(box);
      card.classList.add('rebuilt');
    } else {
      const tiles = node('div', 'trip-now');
      const tile = function (label, value, unit, cls) { if (value != null) tiles.appendChild(figure(cls || '', value, unit, label)); };
      if (seen('speed').length) tile(es ? 'Velocidad máxima' : 'Top speed', num(Math.max.apply(null, seen('speed'))), lines.speed.unit, 't-speed');
      if (seen('power').length) tile(es ? 'Potencia máxima' : 'Peak power', num(Math.max.apply(null, seen('power'))), 'kW', 't-power');
      if (seen('soc').length) tile(name('soc'), num(seen('soc')[0]) + ' → ' + num(last('soc')), '%', 't-soc');
      if (seen('range').length) tile(name('range'), num(last('range')), lines.range.unit);
      if (seen('batt').length) tile(name('batt'), num(last('batt')), lines.batt.unit);
      el.before(tiles);
    }
    if (panel) {
      // the charts of the trip in progress open on demand; the figures say what is going on
      const more = document.createElement('button');
      more.type = 'button'; more.className = 'more';
      const label = function () {
        const open = panel.classList.contains('charts');
        more.textContent = open ? (es ? 'Ocultar gráficas' : 'Hide charts') : (es ? 'Ver gráficas' : 'Show charts');
        more.setAttribute('aria-expanded', String(open));
      };
      more.addEventListener('click', function () {
        localStorage.setItem('trip-charts', panel.classList.toggle('charts') ? '1' : '0');
        label();
      });
      // the choice is remembered: apply it here too, the chart can be drawn before the page is rearranged
      panel.classList.toggle('charts', localStorage.getItem('trip-charts') === '1');
      label();
      el.before(more);
    }
    cards(el, o, es);
  }, draw);

  /* Tyres by day: one line a tyre (the day's lowest, which is the one that matters) and, right under
     it, the outside temperature on the same days, joined by one guide that runs through both. No
     floating box: the values of the day under the pointer are read in the keys above, which also
     choose what is drawn: a tyre shows it alone (again shows all). The day's outside temperature is
     read at the foot of its chart. */
  function tyres(el, o) {
    const es = document.documentElement.lang === 'es' || o.decimalComma;
    const lines = o.lines;
    const written = function (v, dec) { const t = (+v).toFixed(dec || 0); return es ? t.replace('.', ',') : t; };
    const has = function (v) { return v != null; };
    const wheels = ['fl', 'fr', 'rl', 'rr'].filter(function (id) { return lines[id]; });
    const temp = lines.temp, last = o.labels.length - 1;
    const tint = function (id) { return id === 'temp' ? '#5b8def' : lines[id].color; };
    el.replaceChildren();
    if (!wheels.length) return;
    // the last day with a reading: today has none until the car is used
    let latest = last;
    while (latest > 0 && !wheels.some(function (id) { return has(lines[id].data[latest]); })) latest--;
    const keep = el.closest('#tyre-history') || el;
    let only = wheels.indexOf(keep.dataset.only) >= 0 ? keep.dataset.only : null, plots = [], shownDay = -1;

    function make(tag, cls) { const n = document.createElement(tag); if (cls) n.className = cls; return n; }
    const box = make('figure', 'chart-card wide tyre'), head = make('figcaption'), name = make('strong'), when = make('span'), keys = make('div', 'tyre-keys');
    const stack = make('div', 'tyre-stack'), upper = make('div'), title = make('p', 'tyre-sub'), lower = make('div'), guide = make('div', 'tyre-guide');
    name.textContent = es ? 'Mínima de cada día' : 'Lowest of each day';
    /* The day's outside temperature reads on the chart's own title line, low and high. */
    const cold = make('b'), warm = make('b'), values = make('span');
    if (temp) {
      title.textContent = es ? 'Temperatura exterior:' : 'Outside temperature:';
      values.append(es ? 'mínima ' : 'low ', cold, es ? ', máxima ' : ', high ', warm);
      title.appendChild(values);
    }
    head.append(name, when);
    stack.append(upper, guide);
    box.append(head, keys, stack);
    if (temp) stack.append(title, lower);
    el.appendChild(box);

    const buttons = wheels.map(function (id) {
      const key = make('button'), label = make('span'), value = make('b'), high = make('small');
      key.type = 'button';
      key.style.setProperty('--c', tint(id));
      label.textContent = lines[id].name;
      key.append(label, value, high);
      key.addEventListener('click', function () {
        only = only === id ? null : id;
        keep.dataset.only = only || '';
        draw();
      });
      keys.appendChild(key);
      return { id: id, key: key, value: value, high: high };
    });

    function read(i) {
      if (i === shownDay) return;
      shownDay = i;
      when.textContent = o.hoverTitle(i);
      buttons.forEach(function (k) {
        const l = lines[k.id], low = l.data[i], top = l.dashed[i];
        k.value.textContent = low == null ? '—' : written(low, l.dec) + ' ' + l.unit;
        k.high.textContent = top == null ? '' : (es ? 'máx. ' : 'max ') + written(top, l.dec);
      });
      if (!temp) return;
      cold.textContent = temp.data[i] == null ? '—' : written(temp.data[i], temp.dec);
      warm.textContent = temp.dashed[i] == null ? '—' : written(temp.dashed[i], temp.dec) + ' ' + temp.unit;
    }

    function plot(target, ids, range, height, dates, format) {
      const chart = new window.ApexCharts(target, {
        chart: { type: 'line', height: height, toolbar: { show: false }, zoom: { enabled: false }, animations: { enabled: false }, fontFamily: 'inherit', background: 'transparent', parentHeightOffset: 0 },
        series: ids.map(function (id) { return { name: id, data: lines[id].data }; }),
        colors: ids.map(tint),
        stroke: { curve: 'monotoneCubic', width: 2, lineCap: 'round' },
        markers: { size: o.labels.length > 45 ? 0 : 3, strokeWidth: 0, hover: { size: 3 } },
        dataLabels: { enabled: false }, legend: { show: false }, tooltip: { enabled: false },
        states: { hover: { filter: { type: 'none' } }, active: { filter: { type: 'none' } } },
        grid: { borderColor: 'rgba(127,127,127,.14)', padding: { left: 8, right: 8, top: 0, bottom: 0 } },
        xaxis: { categories: o.labels, tickAmount: Math.min(el.clientWidth > 500 ? 7 : 3, last) || undefined,
          labels: { show: true, rotate: 0, hideOverlappingLabels: true, style: { colors: '#7d828c', fontSize: '11px' } },
          axisBorder: { show: false }, axisTicks: { show: false }, tooltip: { enabled: false }, crosshairs: { show: false } },
        // the same width for both axes, so a day falls at the same place in the two charts
        yaxis: { min: range[0], max: range[1], tickAmount: range[2], labels: { minWidth: 36, maxWidth: 36, style: { colors: '#7d828c', fontSize: '11px' }, formatter: function (v) { return v == null ? '' : format(v); } } }
      });
      plots.push({ chart: chart, target: target, ids: ids, range: range, drawn: chart.render() });
    }

    function draw() {
      // the card keeps its height while the charts are replaced, or the page would jump
      stack.style.minHeight = stack.offsetHeight + 'px';
      plots.forEach(function (p) { p.chart.destroy(); });
      plots = [];
      guide.replaceChildren();
      guide.hidden = true;
      const drawn = only ? [only] : wheels;
      buttons.forEach(function (k) { k.key.setAttribute('aria-pressed', String(!only || only === k.id)); });
      const unit = lines[wheels[0]].unit, dec = lines[wheels[0]].axisDec;
      const all = [];
      drawn.forEach(function (id) { all.push.apply(all, lines[id].data.filter(has)); });
      // fitted to what is drawn: one reading step above and below, so a single tyre's changes fill the chart
      const tick = unit === 'psi' ? 1 : 0.01, e = window.mateBandChart.extent(all);
      let low = Math.floor(e[0] / tick + 1e-6) - 1, high = Math.ceil(e[1] / tick - 1e-6) + 1;
      for (let up = true; (high - low) % 4; up = !up) { if (up) high++; else low--; }
      const p = [low * tick, high * tick];
      const narrow = window.innerWidth < 640;
      upper.classList.toggle('no-dates', !!temp);
      plot(upper, drawn, [p[0], p[1], 4], narrow ? 180 : 230, !temp, function (v) { return written(v, dec); });
      if (temp) {
        const te = window.mateBandChart.extent(temp.data.filter(has));
        // fitted to the days shown (at least two degrees), so a small change is seen; whole-degree ticks
        const from = Math.floor(te[0]);
        let span = Math.max(2, Math.ceil(te[1]) - from);
        span += span % 2;
        plot(lower, ['temp'], [from, from + span, 2], narrow ? 130 : 160, true, function (v) { return written(v, 0) + '°'; });
      }
      shownDay = -1;
      read(latest);
      Promise.all(plots.map(function (p) { return p.drawn; })).then(function () { stack.style.minHeight = ''; });
    }

    // one guide through both charts, with a ring on every value of the day
    function point(e) {
      if (!plots.length) return;
      const frame = stack.getBoundingClientRect();
      const areas = plots.map(function (p) {
        const svg = p.target.querySelector('svg').getBoundingClientRect(), g = p.chart.w.globals;
        return { left: svg.left + g.translateX - frame.left, top: svg.top + g.translateY - frame.top, width: g.gridWidth, height: g.gridHeight };
      });
      const i = Math.max(0, Math.min(last, Math.round((e.clientX - frame.left - areas[0].left) / areas[0].width * last)));
      const x = areas[0].left + (last ? areas[0].width * i / last : areas[0].width / 2);
      const end = areas[areas.length - 1];
      guide.replaceChildren();
      guide.style.left = x + 'px';
      guide.style.top = areas[0].top + 'px';
      guide.style.height = (end.top + end.height - areas[0].top) + 'px';
      plots.forEach(function (p, n) {
        p.ids.forEach(function (id) {
          const v = lines[id].data[i];
          if (v == null) return;
          const ring = document.createElement('i');
          ring.style.top = (areas[n].top - areas[0].top + (p.range[1] - v) / (p.range[1] - p.range[0]) * areas[n].height) + 'px';
          ring.style.background = tint(id);
          guide.appendChild(ring);
        });
      });
      guide.hidden = false;
      read(i);
    }
    stack.addEventListener('pointermove', point);
    stack.addEventListener('pointerdown', point);
    stack.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') { guide.hidden = true; read(latest); } });

    draw();
    el._c = { destroy: function () { plots.forEach(function (p) { p.chart.destroy(); }); plots = []; el._c = null; } };
  }

  /* One card per question, each with its name and a dot for every line: speed against power, then the
     ground and the battery side by side. The samples sit at their index, so a gap keeps its width and
     the hovered one is the same the map is told about. */
  function cards(el, o, es) {
    const lines = o.lines;
    const has = function (id) { return !!lines[id] && (lines[id].data || []).some(function (v) { return v != null; }); };
    const label = function (i) {
      const t = o.hoverTitle(Math.round(i)) || '';
      return /^\d\d:\d\d/.test(t) ? t.slice(0, 5) : (o.labels[Math.round(i)] || '');
    };
    const written = function (v, dec) { const t = (+v).toFixed(dec || 0); return es ? t.replace('.', ',') : t; };
    const scale = function (id, step) {
      const e = window.mateBandChart.extent(lines[id].data.filter(function (v) { return v != null; }));
      return window.mateBandChart.niceScale(e[0], e[1], step);
    };
    const charts = [], drawings = [], later = [];
    // whoever draws the map listens for the moment being read
    const tell = function (what, i) { el.dispatchEvent(new CustomEvent('th-' + what, { detail: i })); };
    el.replaceChildren();
    el._c = { destroy: function () { charts.forEach(function (c) { c.destroy(); }); charts.length = 0; el._c = null; } };

    function card(cls, title, list, height, into) {
      const box = document.createElement('figure'), head = document.createElement('figcaption'), name = document.createElement('strong'), plot = document.createElement('div');
      box.className = 'chart-card ' + cls;
      name.textContent = title;
      head.appendChild(name);
      box.append(head, plot);
      (into || el).appendChild(box);

      const axes = list.map(function (l, i) {
        return { min: l.scale[0], max: l.scale[1], tickAmount: 4, opposite: i > 0, seriesName: l.name,
          labels: { minWidth: 34, style: { colors: '#7d828c', fontSize: '11px' }, formatter: function (v) { return v == null ? '' : written(v, l.axisDec); } } };
      });
      const chart = new window.ApexCharts(plot, {
        chart: { type: 'line', height: height, toolbar: { show: false }, zoom: { enabled: false }, animations: { enabled: false }, fontFamily: 'inherit', background: 'transparent', parentHeightOffset: 0,
          events: { mouseMove: function (e, ctx, at) { tell('hover', at.dataPointIndex); }, mouseLeave: function () { tell('leave'); } } },
        series: list.map(function (l) { return { name: l.name, type: l.fill ? 'area' : 'line', data: l.data.map(function (v, i) { return [i, v]; }) }; }),
        colors: list.map(function (l) { return l.color; }),
        stroke: { curve: list[0].curve || 'monotoneCubic', width: 2, lineCap: 'round' },
        fill: { type: 'solid', opacity: list.map(function (l) { return l.fill ? 0.14 : 1; }) },
        dataLabels: { enabled: false },
        markers: { size: 0, hover: { size: 5 } },
        legend: { show: false },
        grid: { borderColor: 'rgba(255,255,255,.07)', padding: { left: 4, right: 4 } },
        xaxis: { type: 'numeric', min: 0, max: Math.max(1, o.labels.length - 1), tickAmount: Math.min(cls === 'wide' && el.clientWidth > 500 ? 4 : 2, Math.max(1, o.labels.length - 1)),
          labels: { style: { colors: '#7d828c', fontSize: '11px' }, formatter: label, rotate: 0, hideOverlappingLabels: true },
          axisBorder: { show: false }, axisTicks: { show: false }, tooltip: { enabled: false }, crosshairs: { stroke: { color: '#5a6170', dashArray: 0 } } },
        yaxis: axes,
        annotations: { xaxis: (o.annotations || []).map(function (a) { return Object.assign({}, a, { label: Object.assign({}, a.label, { text: (es ? 'Parada de ' : 'Stop of ') + String(a.label && a.label.text || '').replace(/^\D+/, '') }) }); }) },
        tooltip: { shared: true, intersect: false, custom: function (at) {
          const i = at.dataPointIndex;
          const tip = document.createElement('div');
          tip.className = 'chart-tip';
          const when = document.createElement('b');
          when.textContent = o.hoverTitle(i);
          tip.appendChild(when);
          list.forEach(function (l) {
            const row = document.createElement('div'), what = document.createElement('span'), value = document.createElement('strong');
            what.textContent = l.name;
            what.style.setProperty('--c', l.color);
            value.textContent = l.data[i] == null ? '—' : written(l.data[i], l.dec) + ' ' + l.unit;
            row.append(what, value);
            tip.appendChild(row);
          });
          return tip.outerHTML;
        } }
      });
      charts.push(chart);
      (into ? later : drawings).push(chart);
    }

    const narrow = window.innerWidth < 640;
    const main = [];
    if (has('speed')) {
      const top = window.mateBandChart.niceScale(0, Math.max(window.mateBandChart.extent(lines.speed.data.filter(function (v) { return v != null; }))[1], 1), 20);
      main.push(Object.assign({}, lines.speed, { color: '#5b8def', fill: true, scale: top }));
    }
    if (has('power')) {
      const e = window.mateBandChart.extent(lines.power.data.filter(function (v) { return v != null; }));
      const half = window.mateBandChart.niceScale(0, Math.max(Math.abs(e[0]), Math.abs(e[1]), 1) * 2, 20)[1] / 2;
      main.push(Object.assign({}, lines.power, { color: '#e5b35a', scale: [-half, half] }));
    }
    // one under the other, each on its own scale and over the same minutes
    main.forEach(function (l) { card('wide', l.name + ' (' + l.unit + ')', [l], narrow ? 150 : 180); });
    // what the ground and the battery did goes with them; the rest waits under "More data", where the page has it
    const more = el.closest('.tr-page') && document.getElementById('tr-more-charts');
    if (more) more.replaceChildren();
    const halves = [['soc', es ? 'Batería' : 'Battery', '#34c759', 4, { curve: 'stepline', dec: 1 }],
     ['elev', es ? 'Altitud' : 'Altitude', '#9aa0a6', 20, { fill: true }],
     ['range', es ? 'Autonomía' : 'Range', '#a78bfa', 20, {}],
     ['batt', es ? 'Temperatura de la batería' : 'Battery temperature', '#a78bfa', 4, {}]].filter(function (k) { return has(k[0]); });
    [halves.filter(function (k) { return !more || /soc|elev/.test(k[0]); }), more ? halves.filter(function (k) { return !/soc|elev/.test(k[0]); }) : []].forEach(function (group, late) {
      group.forEach(function (k, i) {
        const line = Object.assign({}, lines[k[0]], { color: k[2], scale: scale(k[0], k[3]) }, k[4]);
        card(group.length % 2 && i === group.length - 1 ? 'half lone' : 'half', k[1] + ' (' + line.unit + ')', [line], narrow ? 150 : 180, late ? more : null);
      });
    });
    if (later.length) {
      const fold = more.closest('details'), show = function () { if (fold.open) later.splice(0).forEach(function (c) { c.render(); }); };
      fold.addEventListener('toggle', show);
      show();
    }
    // drawn once every card is in place: a chart measures its card only once
    drawings.forEach(function (c) { c.render(); });
  }
})();

/* Trips and Charges are rearranged once the page is parsed: keep the content unseen until then,
   so Mate's own order (the calendar first) never flashes. The timer shows it whatever happens. */
(function () {
  if (!/\/(trips|charges)\/?$/.test(location.pathname)) return;
  const root = document.documentElement;
  const show = function () { root.classList.remove('arranging'); };
  root.classList.add('arranging');
  setTimeout(show, 2000);
  // registered after the rearranging listeners above, so it runs once they are done
  document.addEventListener('DOMContentLoaded', show);
})();

/* Month calendar: the more kilometres a day has, the stronger its colour. */
(function () {
  function paint() {
    // a figure's name is its tooltip up to the explanation that may follow a colon
    document.querySelectorAll(':is(#trips-calendar-month, #charges-calendar-month) span[data-tip]').forEach(function (f) { f.dataset.label = f.dataset.tip.split(':')[0]; });
    // the day reads as a summary and then its trips
    const first = document.querySelector('#trips-day-drawer a.trip-row');
    if (first && !first.closest('section') && !first.parentElement.querySelector(':scope > h4.trips-title')) {
      const h = document.createElement('h4');
      h.className = 'trips-title';
      h.textContent = /Trayect/.test(document.title) ? 'Trayectos' : 'Trips';
      first.before(h);
    }
    // the day's battery reads short, like the rows: "73,5 → 64,4 %", the change in the tooltip
    document.querySelectorAll('#trips-day-drawer > div:first-child .flex.justify-end.text-xs > span').forEach(function (figure) {
      const walker = document.createTreeWalker(figure, NodeFilter.SHOW_TEXT);
      for (let n = walker.nextNode(); n; n = walker.nextNode()) {
        const parts = n.nodeValue.match(/^\s*([\d.,]+)%\s*→\s*([\d.,]+)%\s*\((.+)\)\s*$/);
        if (parts) { n.nodeValue = parts[1] + ' → ' + parts[2] + ' %'; figure.title = parts[3]; }
      }
    });
    // the day's rows read like the list's: "68,8 → 65,2 %", the change in the tooltip
    document.querySelectorAll('#trips-day-drawer .trip-soc > div:last-child:not(.soc-mini)').forEach(function (soc) {
      const parts = soc.textContent.trim().match(/^([\d.,]+)→([\d.,]+)%\s*\((.+)\)$/);
      if (parts) { soc.textContent = parts[1] + ' → ' + parts[2] + ' %'; soc.title = parts[3]; }
    });
    // "Diciembre 2026": the month bold, the year light
    const title = document.querySelector(':is(#trips-calendar-month, #charges-calendar-month) > :first-child > div > div');
    const named = title && !title.querySelector('.year') && title.textContent.trim().match(/^(.+?)\s+(\d{4})$/);
    if (named) {
      const month = document.createTextNode(named[1] + ' '), year = document.createElement('span');
      year.className = 'year';
      year.textContent = named[2];
      title.replaceChildren(month, year);
    }
    // a phone writes the weekdays as initials, the way its own calendar does
    const names = document.querySelectorAll(':is(#trips-calendar-month, #charges-calendar-month) > .grid:not([data-range]) > div');
    const initials = /Trayect|Cargas/.test(document.title) ? 'LMXJVSD' : 'MTWTFSS';
    if (names.length === 7) names.forEach(function (n, i) { if (!n.dataset.initial) n.dataset.initial = initials[i]; });
    const days = [...document.querySelectorAll(':is(#trips-calendar-month, #charges-calendar-month) [data-range] button.cal-day')];
    days.forEach(function (d, i) {
      // under the trips, the day's energy
      if (d.dataset.kwh && !d.querySelector('.day-kwh')) {
        const kwh = document.createElement('b');
        kwh.className = 'day-kwh';
        const unit = document.createElement('i');
        unit.textContent = ' kWh';
        kwh.append(d.dataset.kwh, unit);
        d.appendChild(kwh);
      }
      // "×2" reads as an icon and "2"
      const count = d.children[2], n = count && count.textContent.trim().match(/^×\s*(\d+)$|^(\d+)\s*×?$/);
      if (n) {
        // the number beside the sidebar's trips icon; the words stay for a screen reader and on hover
        const t = +(n[1] || n[2]), words = t + (d.closest('#charges-calendar-month') ? (/Cargas/.test(document.title) ? (t > 1 ? ' cargas' : ' carga') : (t > 1 ? ' charges' : ' charge')) : /Trayect/.test(document.title) ? (t > 1 ? ' viajes' : ' viaje') : (t > 1 ? ' trips' : ' trip'));
        count.textContent = t;
        count.dataset.n = Math.min(t, 3);
        count.className += ' day-trips';
        count.title = words;
        count.setAttribute('aria-label', words);
      }
      // the unit on its own, so a narrow cell can drop it
      const value = d.children[1], parts = value && !value.querySelector('i') && value.textContent.trim().match(/^([\d.,]+)\s*(\D+)$/);
      if (parts) { const unit = document.createElement('i'); unit.textContent = ' ' + parts[2]; value.replaceChildren(parts[1], unit); }
    });
  }
  document.addEventListener('htmx:afterSettle', paint);
  document.addEventListener('DOMContentLoaded', paint);
  // the day figures arrive in a swap of their own
  document.addEventListener('htmx:afterSwap', paint);
})();

/* Route thumbnails over a map: OpenStreetMap tiles, the map Mate's own pages use, and the route on top.
   Only rows that come on screen ask for anything. */
(function () {
  // Trips, and the Overview's last ones
  if (!/\/(trips\/?)?$/.test(location.pathname) || !window.IntersectionObserver) return;
  const NS = 'http://www.w3.org/2000/svg';
  // web mercator, in tiles of 256 px at zoom 0
  const project = function (p) {
    const s = Math.sin(p[0] * Math.PI / 180);
    return [(p[1] + 180) / 360 * 256, (0.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI)) * 256];
  };
  function draw(img, points) {
    const w = img.clientWidth, h = img.clientHeight;
    if (!w || !h || points.length < 2) return;
    const xy = points.map(project);
    const xs = xy.map(function (p) { return p[0]; }), ys = xy.map(function (p) { return p[1]; });
    const minX = Math.min.apply(null, xs), maxX = Math.max.apply(null, xs), minY = Math.min.apply(null, ys), maxY = Math.max.apply(null, ys);
    let zoom = 16;
    while (zoom > 1 && ((maxX - minX) * Math.pow(2, zoom) > w - 16 || (maxY - minY) * Math.pow(2, zoom) > h - 16)) zoom -= 1;
    const scale = Math.pow(2, zoom);
    const left = (minX + maxX) / 2 * scale - w / 2, top = (minY + maxY) / 2 * scale - h / 2;
    const box = document.createElement('div');
    box.className = img.className + ' trip-map';
    // a sharp screen takes the next zoom's tiles at half size
    const sharp = window.devicePixelRatio > 1 ? 1 : 0, size = 256 / Math.pow(2, sharp), count = Math.pow(2, zoom + sharp);
    for (let tx = Math.floor(left / size); tx * size < left + w; tx += 1) {
      for (let ty = Math.floor(top / size); ty * size < top + h; ty += 1) {
        if (ty < 0 || ty >= count) continue;
        const tile = document.createElement('img');
        tile.alt = '';
        tile.referrerPolicy = 'origin';
        tile.src = 'https://tile.openstreetmap.org/' + (zoom + sharp) + '/' + (((tx % count) + count) % count) + '/' + ty + '.png';
        tile.style.cssText = 'left:' + (tx * size - left) + 'px;top:' + (ty * size - top) + 'px;width:' + size + 'px;height:' + size + 'px';
        box.appendChild(tile);
      }
    }
    const svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('viewBox', '0 0 ' + w + ' ' + h);
    const at = xy.map(function (p) { return [(p[0] * scale - left).toFixed(1), (p[1] * scale - top).toFixed(1)]; });
    const shape = function (tag, attrs) {
      const n = document.createElementNS(NS, tag);
      Object.keys(attrs).forEach(function (k) { n.setAttribute(k, attrs[k]); });
      svg.appendChild(n);
    };
    const d = 'M' + at.map(function (p) { return p.join(' '); }).join(' L');
    const line = { d: d, fill: 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' };
    shape('path', Object.assign({ stroke: '#4f7df0', 'stroke-width': 2.5 }, line));
    shape('circle', { cx: at[0][0], cy: at[0][1], r: 3, fill: '#fff', stroke: '#4f7df0', 'stroke-width': 2 });
    shape('circle', { cx: at[at.length - 1][0], cy: at[at.length - 1][1], r: 3, fill: '#4f7df0', stroke: '#fff', 'stroke-width': 1.5 });
    box.appendChild(svg);
    img.replaceWith(box);
  }
  const seen = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting) return;
      seen.unobserve(e.target);
      // without its coordinates a row keeps Mate's plain drawing
      fetch(e.target.getAttribute('src').replace(/svg$/, 'json'))
        .then(function (r) { return r.ok ? r.json() : []; })
        .then(function (points) { draw(e.target, points); })
        .catch(function () {});
    });
  }, { rootMargin: '200px' });
  function watch() {
    document.querySelectorAll('#recent img.trip-thumb, #trips-day-drawer img.trip-thumb').forEach(function (img) { seen.observe(img); });
    // OpenStreetMap asks to be named where its map shows
    ['recent', 'trips-day-drawer'].forEach(function (id) {
      const host = document.getElementById(id);
      if (!host || !host.querySelector('.trip-thumb') || host.querySelector(':scope > .map-credit') || document.querySelector('#ov #map')) return;   // the Overview's own map already names it
      const credit = document.createElement('p');
      credit.className = 'map-credit';
      credit.textContent = '© OpenStreetMap';
      host.appendChild(credit);
    });
  }
  document.addEventListener('DOMContentLoaded', watch);
  document.addEventListener('htmx:afterSettle', watch);
})();

/* A figure headed "Consumo medio" is per 100 km already: it shows without "/100km". Rows have no heading and keep it. */
(function () {
  if (!/\/trips\/?$/.test(location.pathname)) return;
  function trim() {
    document.querySelectorAll('#summary, #trips-calendar-month > .flex.flex-wrap, #trips-day-drawer .flex.justify-end.text-xs').forEach(function (box) {
      const walker = document.createTreeWalker(box, NodeFilter.SHOW_TEXT);
      for (let n = walker.nextNode(); n; n = walker.nextNode()) {
        if (/kWh\/100\s?(km|mi)/.test(n.nodeValue)) n.nodeValue = n.nodeValue.replace(/\/100\s?(km|mi)/, '');
      }
    });
  }
  document.addEventListener('DOMContentLoaded', trim);
  document.addEventListener('htmx:afterSettle', trim);
})();

/* "Diciembre 2026" opens a picker: a year to step through and its twelve months. */
(function () {
  const page = (location.pathname.match(/\/(trips|charges)\/?$/) || [])[1];
  if (!page) return;
  const CAL = '#' + page + '-calendar-month', TITLE = CAL + ' > :first-child > div > div';
  const es = function () { return /Trayect|Cargas/.test(document.title); };
  function ready() {
    const t = document.querySelector(TITLE);
    if (!t || t.hasAttribute('role')) return;
    t.setAttribute('role', 'button');
    t.setAttribute('tabindex', '0');
    t.setAttribute('aria-haspopup', 'dialog');
    t.setAttribute('aria-expanded', 'false');
  }
  function close() {
    const p = document.getElementById('month-picker');
    if (p) p.remove();
    const t = document.querySelector(TITLE);
    if (t) t.setAttribute('aria-expanded', 'false');
  }
  function open() {
    const cal = document.querySelector(CAL);
    if (!cal) return;
    const shown = { y: +cal.dataset.year, m: +cal.dataset.month }, today = new Date();
    let year = shown.y;
    const panel = document.createElement('div');
    panel.id = 'month-picker';
    panel.setAttribute('role', 'dialog');
    const button = function (text, label, act) {
      const b = document.createElement('button');
      b.type = 'button';
      b.textContent = text;
      if (label) b.setAttribute('aria-label', label);
      b.addEventListener('click', act);
      return b;
    };
    function draw() {
      const years = document.createElement('div'), months = document.createElement('div'), name = document.createElement('b');
      years.className = 'years';
      months.className = 'months';
      name.textContent = year;
      const next = button('\u203a', es() ? 'Año siguiente' : 'Next year', function (e) { e.stopPropagation(); year += 1; draw(); });
      next.disabled = year >= today.getFullYear();
      years.append(button('\u2039', es() ? 'Año anterior' : 'Previous year', function (e) { e.stopPropagation(); year -= 1; draw(); }), name, next);
      for (let m = 1; m <= 12; m += 1) {
        const word = new Date(year, m - 1, 1).toLocaleDateString(es() ? 'es' : 'en', { month: 'short' }).replace('.', '');
        const b = button(word.charAt(0).toUpperCase() + word.slice(1), null, function () {
          close();
          // the same swap Mate's own arrows make
          window.htmx.ajax('GET', 'api/' + page + '/calendar?year=' + year + '&month=' + m, { target: CAL, swap: 'outerHTML' });
        });
        b.disabled = year > today.getFullYear() || (year === today.getFullYear() && m > today.getMonth() + 1);
        if (year === shown.y && m === shown.m) b.className = 'on';
        if (year === today.getFullYear() && m === today.getMonth() + 1) b.classList.add('now');
        months.appendChild(b);
      }
      panel.replaceChildren(years, months);
    }
    draw();
    const wrap = cal.parentElement;
    wrap.appendChild(panel);
    const title = document.querySelector(TITLE).getBoundingClientRect(), box = wrap.getBoundingClientRect();
    panel.style.top = (title.bottom - box.top + 8) + 'px';
    panel.style.left = Math.max(0, title.left - box.left) + 'px';
    document.querySelector(TITLE).setAttribute('aria-expanded', 'true');
    (panel.querySelector('button.on') || panel.querySelector('button')).focus({ preventScroll: true });
  }
  function toggle() { if (document.getElementById('month-picker')) close(); else open(); }
  document.addEventListener('click', function (e) {
    if (e.target.closest(TITLE)) toggle();
    else if (!e.target.closest('#month-picker')) close();
  });
  document.addEventListener('htmx:afterSettle', ready);
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') close();
    else if ((e.key === 'Enter' || e.key === ' ') && e.target.matches && e.target.matches(TITLE)) { e.preventDefault(); toggle(); }
  });
  document.addEventListener('DOMContentLoaded', ready);
  document.addEventListener('htmx:afterSettle', ready);
})();

/* Events: a day, or Mate's log. A link into the log (a filter, a row to come back to) opens the log. */
document.addEventListener('DOMContentLoaded', function () {
  const tabs = document.querySelector('.theme-day-tabs');
  if (!tabs) return;
  const day = document.querySelector('[data-pane="day"]');
  if (!day.querySelector('.day')) { tabs.remove(); return; }
  if (day.querySelector('.day').dataset.es === '0') { tabs.children[0].textContent = 'Day'; tabs.children[1].textContent = 'Log'; }
  function show(name) {
    tabs.querySelectorAll('button').forEach(function (b) { b.setAttribute('aria-selected', b.dataset.tab === name); });
    document.querySelectorAll('[data-pane]').forEach(function (p) { p.hidden = p.dataset.pane !== name; });
    window.dispatchEvent(new Event('resize'));
  }
  tabs.addEventListener('click', function (e) { const b = e.target.closest('button'); if (b) show(b.dataset.tab); });
  const q = new URLSearchParams(location.search);
  show(!q.has('day') && (location.hash.indexOf('#ev-') === 0 || ['f', 'q', 'range', 'date_from', 'date_to', 'kind', 'group'].some(function (k) { return q.has(k); })) ? 'log' : 'day');
});

/* Events log: the icon also lights the pair its row belongs to. */
document.addEventListener('click', function (e) {
  const icon = e.target.closest('#events-list .ev-ic');
  const dot = icon && icon.parentNode.querySelector('.ev-l .dot.j');
  if (dot) dot.click();
});

/* Events log. Its own side map is replaced by a small one under the row asked about, one at a time;
   rows that load as the list is scrolled slide in, and the end says so. */
(function () {
  if (!/\/events$/.test(location.pathname)) return;
  try { localStorage.setItem('mate.events.map', '0'); } catch (_) {}
  let open = null;
  function close() {
    if (!open) return;
    open.map.remove();
    open.box.remove();
    open.button.setAttribute('aria-expanded', 'false');
    open = null;
  }
  document.addEventListener('click', function (e) {
    if (e.target.closest('#events-list .ev-ic')) close();
    const button = e.target.closest('#events-list button[data-p]');
    if (!button) return;
    e.stopPropagation();
    const same = open && open.button === button, data = document.getElementById('events-points');
    close();
    const point = data && JSON.parse(data.textContent)[+button.dataset.p];
    if (same || !point || typeof L === 'undefined') return;
    const box = document.createElement('div');
    box.className = 'ev-map';
    button.closest('.event-row').after(box);
    const map = L.map(box, { zoomControl: false, attributionControl: true, scrollWheelZoom: false }).setView([point.lat, point.lon], 15);
    map.attributionControl.setPrefix(false);
    thTiles('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { referrerPolicy: 'origin' }).addTo(map);
    L.circleMarker([point.lat, point.lon], { radius: 8, color: '#fff', weight: 3, fillColor: '#4f7df0', fillOpacity: 1 }).addTo(map);
    button.setAttribute('aria-expanded', 'true');
    open = { map: map, box: box, button: button };
  }, true);

  function ending() {
    const list = document.getElementById('events-list');
    if (!list) return;
    const old = list.querySelector('.ev-done');
    if (old) old.remove();
    const card = list.querySelector('.ev-list');
    if (!card || card.querySelector('.ev-more') || card.querySelectorAll('.event-row').length <= 25) return;
    const done = document.createElement('p');
    done.className = 'ev-done';
    done.textContent = document.querySelector('.day[data-es="0"]') ? 'No more events' : 'No hay más eventos';
    card.after(done);
  }
  let seen = null;
  document.addEventListener('htmx:beforeSwap', function (e) {
    if (e.target.matches && e.target.matches('.ev-more')) seen = new Set(document.querySelectorAll('#events-list .event-row'));
    else close();
  });
  document.addEventListener('htmx:afterSettle', function () {
    if (seen) {
      let i = 0;
      document.querySelectorAll('#events-list .event-row').forEach(function (row) {
        if (!seen.has(row)) { row.style.setProperty('--i', Math.min(i++, 12)); row.classList.add('arrive'); }
      });
      seen = null;
    }
    ending();
  });
  document.addEventListener('DOMContentLoaded', ending);
})();

/* Categories: picking one leaves only that one, picking more adds to it, and dropping the last
   brings all of them back. Captured on the window, so it runs before the form is sent. */
window.addEventListener('change', function (e) {
  const box = e.target;
  if (!box.matches || !box.matches('#events-search-form input[name="group"]')) return;
  const all = [...box.form.querySelectorAll('input[name="group"]')];
  const others = all.filter(function (c) { return c !== box; });
  // unticked while all were on: that is "only this one"
  if (!box.checked && others.every(function (c) { return c.checked; })) {
    box.checked = true;
    others.forEach(function (c) { c.checked = false; });
  } else if (all.every(function (c) { return !c.checked; })) {
    all.forEach(function (c) { c.checked = true; });
  }
}, true);

/* Events filters in two lines: the search with one date button (ranges and typed dates inside it)
   and the categories; the single events of a category show only once it is picked. */
(function () {
  function setup() {
    const form = document.getElementById('events-search-form');
    if (!form) return;
    const search = document.getElementById('events-search-q').parentElement;
    const range = form.querySelector('input[name="range"]').closest('.inline-flex');
    const dates = form.querySelector('input[type="date"]').parentElement;
    const adv = document.getElementById('events-adv-filters');
    form.dataset.first = (/r\.value === '([^']+)'/.exec(String(window.eventsResetFilters)) || ['', form.querySelector('input[name="range"]').value])[1];
    // under «Puertas» or «Ventanillas» each one needs only its own name
    adv.querySelectorAll('input[name="kind"]').forEach(function (kind) {
      const name = kind.nextElementSibling, short = /^(?:Puerta|Ventanilla) (.+) abierta$/.exec(name.textContent.trim());
      if (short) name.textContent = short[1][0].toUpperCase() + short[1].slice(1);
    });
    const es = !document.querySelector('.day[data-es="0"]');
    const wrap = document.createElement('div');
    wrap.className = 'ev-when';
    wrap.innerHTML = '<button type="button" class="ev-when-b" aria-haspopup="true" aria-expanded="false">' +
      '<i class="mi mi-clock" aria-hidden="true"></i><span></span></button><div class="ev-when-pop" hidden></div>';
    const button = wrap.firstChild, pop = wrap.lastChild;
    search.querySelector('button').remove();
    search.appendChild(wrap);
    pop.append(range, dates);
    [...dates.children].forEach(function (input, i) {
      const label = document.createElement('label');
      label.textContent = i ? (es ? 'Hasta' : 'To') : (es ? 'Desde' : 'From');
      input.before(label);
      label.appendChild(input);
    });
    function open(yes) {
      pop.hidden = !yes;
      button.setAttribute('aria-expanded', String(yes));
    }
    function short(value) {
      return value ? new Date(value + 'T12:00').toLocaleDateString(es ? 'es-ES' : 'en-GB', { day: 'numeric', month: 'short' }) : '…';
    }
    function sync() {
      const typed = [...dates.querySelectorAll('input')].map(function (i) { return i.value; });
      const picked = range.querySelector('input:checked');
      button.querySelector('span').textContent = typed[0] || typed[1] || !picked
        ? short(typed[0]) + ' – ' + short(typed[1])
        : picked.nextElementSibling.textContent.trim();
      const groups = [...form.querySelectorAll('input[name="group"]')];
      const some = !groups.every(function (c) { return c.checked; });
      const kinds = [...form.querySelectorAll('input[name="kind"]')];
      let shown = 0;
      kinds.forEach(function (kind) {
        const group = groups.find(function (c) { return c.value === kind.dataset.g; });
        const same = kinds.filter(function (k) { return k.dataset.g === kind.dataset.g; }).length;
        const show = kind.checked || (some && group.checked && same > 1);
        kind.parentElement.hidden = !show;
        if (show) shown++;
      });
      adv.classList.toggle('hidden', !shown);
      // something to put back only when something was chosen
      const first = form.dataset.first;
      form.closest('[data-pane], main').classList.toggle('ev-plain', !some && !kinds.some(function (k) { return k.checked; }) &&
        !typed[0] && !typed[1] && !document.getElementById('events-search-q').value.trim() && (!picked || picked.value === first));
    }
    button.addEventListener('click', function () { open(pop.hidden); });
    range.addEventListener('click', function (e) { if (e.target.matches('input')) open(false); });
    document.addEventListener('click', function (e) { if (!wrap.contains(e.target)) open(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') open(false); });
    // before the form is sent: an event of a category no longer shown would leave the list empty
    window.addEventListener('change', function (e) {
      if (!form.contains(e.target)) return;
      if (e.target.name === 'group') form.querySelectorAll('input[name="kind"]').forEach(function (kind) {
        const group = form.querySelector('input[name="group"][value="' + kind.dataset.g + '"]');
        const all = [...form.querySelectorAll('input[name="group"]')].every(function (c) { return c.checked; });
        if (all || !group.checked) kind.checked = false;
      });
      setTimeout(sync, 0);
    }, true);
    document.addEventListener('htmx:afterSettle', sync);
    sync();
  }
  document.addEventListener('DOMContentLoaded', setup);
})();

/* Vehicle: the animation of a charging car takes seconds to compose; swap it in once it is here. */
document.addEventListener('htmx:afterSettle', function () {
  document.querySelectorAll('.vh-hero img[data-live]').forEach(function (img) {
    const live = new Image();
    const src = img.dataset.live;
    img.removeAttribute('data-live');
    live.onload = function () { img.src = src; };
    live.src = src;
  });
});

/* Phone: the top bar keeps only the menu and refresh; the name and version head the drawer. */
document.addEventListener('DOMContentLoaded', function () {
  const menu = document.getElementById('mobile-menu-btn'), close = document.getElementById('close-sidebar');
  const header = menu && menu.closest('header');
  if (!header || !close) return;
  const brand = Array.from(header.children).find(function (c) { return !c.contains(menu); });
  const label = close.parentElement.firstElementChild;
  if (!brand || label === close) return;
  brand.classList.add('drawer-brand');
  label.replaceWith(brand);
});

/* Commands: levels as a row of choices instead of a slider. Mate's own range input stays in the page and
   does the sending: a choice sets its value and fires the same input/change events a drag would. */
document.addEventListener('DOMContentLoaded', function () {
  if (!document.getElementById('cmd-grid')) return;
  function build(input) {
    const steps = +input.max - +input.min;
    const scale = input.nextElementSibling;
    if (input._choices || /^clim-/.test(input.id) || /^api\/seat\//.test(input.getAttribute('hx-post') || '') || steps > 6 || /^(shade|wins)Lbl/.test(input.getAttribute('oninput') || '') || !scale) return;
    const names = Array.from(scale.children).map(function (s) { return s.textContent.replace('○', '').replace(/(\d)%/, '$1 %').trim(); });
    if (names.length !== steps + 1) return;
    const tile = input.closest('.rounded-lg'), label = tile && tile.querySelector('span.text-xs');
    const group = document.createElement('div');
    group.className = 'cmd-choices';
    group.setAttribute('role', 'group');
    if (label) group.setAttribute('aria-label', label.textContent.trim());
    names.forEach(function (name, i) {
      /* The steering wheel's middle level can be reported but not asked for */
      const locked = input.matches('[hx-post="api/command/steering_heat_on"]') && i === 1;
      const b = document.createElement('button');
      b.type = 'button';
      b.textContent = name;
      b.dataset.value = +input.min + i;
      b.dataset.locked = locked ? '1' : '';
      b.addEventListener('click', function () {
        if (input.disabled || (input.value === b.dataset.value && b.getAttribute('aria-pressed') === 'true')) return;
        input.value = b.dataset.value;
        input.dispatchEvent(new Event('input', { bubbles: true }));
        input.dispatchEvent(new Event('change', { bubbles: true }));
        sync(input);
      });
      group.appendChild(b);
    });
    input._choices = group;
    input.classList.add('cmd-replaced');
    scale.classList.add('cmd-replaced');
    scale.after(group);
  }
  function sync(input) {
    if (!input._choices) return;
    input._choices.querySelectorAll('button').forEach(function (b) {
      const on = String(b.dataset.value === input.value);
      if (b.getAttribute('aria-pressed') !== on) b.setAttribute('aria-pressed', on);
      const off = input.disabled || !!b.dataset.locked;
      if (b.disabled !== off) b.disabled = off;
    });
  }
  function all() {
    document.querySelectorAll('#cmd-grid input[type=range]').forEach(function (i) { build(i); sync(i); });
    /* A climate chip is its button: say what pressing it does */
    document.querySelectorAll('#cmd-grid .card:has([hx-post="api/command/quick_cool"]) .rounded-lg').forEach(function (t) {
      const b = t.querySelector('button'), label = t.querySelector('span.text-xs');
      if (b && label) b.setAttribute('aria-label', b.textContent.trim() + ': ' + label.textContent.trim());
    });
  }
  all();
  document.addEventListener('htmx:afterSwap', all);
  document.addEventListener('htmx:afterSettle', all);
  /* Mate moves the value back on its own (cancelled dialog, steering hold): follow it */
  setInterval(all, 500);
});

/* Commands: a seat is heated or ventilated, never both, so each seat is one control (3 2 1 | off | 1 2 3).
   Both of Mate's inputs stay in the page and send; switching sides turns the other one off first.
   The two mirrors share one command in Mate, so they are one row too. */
document.addEventListener('DOMContentLoaded', function () {
  if (!document.getElementById('cmd-grid')) return;
  const es = document.documentElement.lang === 'es' || /Comandos/.test(document.title);
  const POWER = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.25" stroke-linecap="round" aria-hidden="true"><path d="M12 3v8"/><path d="M6.5 6.5a8 8 0 1 0 11 0"/></svg>';
  const MIRROR = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 5h8a3 3 0 0 1 3 3v3a6 6 0 0 1-6 6h-2a6 6 0 0 1-6-6V8a3 3 0 0 1 3-3z"/><path d="M7.5 13.500L3 17v2"/><path d="M12.500 8.500c1.200 1.100-1.200 2.300 0 3.400s-.2 1.6 0 2M16.500 8.500c1.200 1.100-1.200 2.300 0 3.400s-.2 1.6 0 2"/></svg>';
  const sending = {};   /* position -> level asked for, while its requests are out */

  function tileOf(input) { return input.closest('.rounded-lg'); }
  function input(func, pos) { return document.querySelector('#cmd-grid input[hx-post="api/seat/' + func + '/' + pos + '"]'); }

  function fire(el, value) {
    return new Promise(function (done) {
      const timer = setTimeout(function () { finish(false, ''); }, 60000);
      function finish(ok, html) {
        clearTimeout(timer);
        document.body.removeEventListener('htmx:beforeRequest', out);
        done({ ok: ok, html: html });
      }
      function out(e) {
        if (e.detail.elt !== el) return;
        const xhr = e.detail.xhr;
        xhr.addEventListener('loadend', function () {
          const html = xhr.responseText || '';
          finish(xhr.status >= 200 && xhr.status < 300 && html.indexOf('✓') !== -1, html);
        });
      }
      document.body.addEventListener('htmx:beforeRequest', out);
      el.value = value;
      el.dispatchEvent(new Event('change', { bubbles: true }));
    });
  }

  async function choose(pos, level) {
    if (pos in sending) return;
    const heat = input('heat', pos), vent = input('vent', pos);
    const want = level > 0 ? heat : level < 0 ? vent : null;
    const steps = [];
    [heat, vent].forEach(function (el) { if (el !== want && +el.value > 0) steps.push([el === heat ? 'heat' : 'vent', 0]); });
    if (want) steps.push([want === heat ? 'heat' : 'vent', Math.abs(level)]);
    if (!steps.length) return;
    sending[pos] = level;
    paint();
    let failed = '';
    for (const step of steps) {
      const res = await fire(input(step[0], pos), step[1]);   /* looked up now: a refetch may have replaced it */
      if (!res.ok) { failed = res.html || '✗'; break; }
    }
    if (typeof refreshCmdGrid === 'function') refreshCmdGrid();
    delete sending[pos];
    paint();
    const tile = input('heat', pos) && tileOf(input('heat', pos));
    if (failed && tile) tile.querySelector('.cmd-answer').innerHTML = failed;
  }

  function seat(pos) {
    const heat = input('heat', pos), vent = input('vent', pos);
    if (!heat || !vent) return;
    const tile = tileOf(heat), cold = tileOf(vent);
    let group = tile.querySelector('.cmd-seat');
    if (!group) {
      cold.classList.add('cmd-merged');
      const name = pos === 'driver' ? (es ? 'Asiento conductor' : 'Driver seat') : (es ? 'Asiento acompañante' : 'Passenger seat');
      tile.querySelector('span.text-xs').textContent = name;
      heat.parentElement.classList.add('cmd-replaced');
      const state = document.createElement('p');
      state.className = 'cmd-state';
      group = document.createElement('div');
      group.className = 'cmd-choices cmd-seat';
      group.setAttribute('role', 'group');
      group.setAttribute('aria-label', name);
      [-3, -2, -1, 0, 1, 2, 3].forEach(function (v) {
        const b = document.createElement('button');
        b.type = 'button';
        b.dataset.value = v;
        b.className = v < 0 ? 'cold' : v > 0 ? 'hot' : 'off';
        if (v) b.textContent = Math.abs(v); else b.innerHTML = POWER;
        b.setAttribute('aria-label', v ? (v < 0 ? (es ? 'Ventilación ' : 'Ventilation ') : (es ? 'Calefacción ' : 'Heating ')) + Math.abs(v) : (es ? 'Apagado' : 'Off'));
        b.addEventListener('click', function () { choose(pos, v); });
        group.appendChild(b);
      });
      const ends = document.createElement('p');
      ends.className = 'cmd-ends';
      [es ? 'Ventilar' : 'Cool', es ? 'Calentar' : 'Heat'].forEach(function (t) {
        const s = document.createElement('span'); s.textContent = t; ends.appendChild(s);
      });
      const answer = document.createElement('p');
      answer.className = 'cmd-answer';
      tile.append(state, group, ends, answer);
    }
    const level = pos in sending ? sending[pos] : +heat.value > 0 ? +heat.value : +vent.value > 0 ? -vent.value : 0;
    const mode = level > 0 ? 'hot' : level < 0 ? 'cold' : '';
    /* The icon follows the side in use: the heated seat, or the ventilated one from the merged tile */
    const icon = tile.querySelector('span:first-child');
    const use = mode === 'cold' ? 'cold' : 'hot';
    if ((icon.dataset.use || 'hot') !== use) {
      if (!icon._hot) icon._hot = icon.innerHTML;
      icon.innerHTML = use === 'cold' ? cold.querySelector('span:first-child').innerHTML : icon._hot;
      icon.dataset.use = use;
    }
    if (tile.dataset.mode !== mode) tile.dataset.mode = mode;
    const text = (mode ? (level > 0 ? (es ? 'Calefacción ' : 'Heating ') : (es ? 'Ventilación ' : 'Ventilation ')) + Math.abs(level) : (es ? 'Apagado' : 'Off')) + (pos in sending ? (es ? ' · enviando…' : ' · sending…') : '');
    const state = tile.querySelector('.cmd-state');
    if (state.textContent !== text) state.textContent = text;
    group.querySelectorAll('button').forEach(function (b) {
      const on = String(+b.dataset.value === level);
      if (b.getAttribute('aria-pressed') !== on) b.setAttribute('aria-pressed', on);
      if (b.disabled !== (pos in sending)) b.disabled = pos in sending;
    });
  }

  function mirrors() {
    const tiles = Array.from(document.querySelectorAll('#cmd-grid aside .rounded-lg')).filter(function (t) {
      return t.querySelector('form[hx-post*="mirror_heat"]');
    });
    if (tiles.length < 2 || tiles[0].dataset.mirrors) return;
    tiles[0].dataset.mirrors = '1';
    tiles[1].classList.add('cmd-merged');
    tiles[0].querySelector('span.text-xs').textContent = es ? 'Retrovisores calefactables' : 'Heated mirrors';
    tiles[0].querySelector('span:first-child').innerHTML = MIRROR;
  }

  function paint() { seat('driver'); seat('copilot'); seat('passenger'); mirrors(); }
  paint();
  document.addEventListener('htmx:afterSwap', paint);
  document.addEventListener('htmx:afterSettle', paint);
  setInterval(paint, 500);
});

/* Registered last, so it runs after every rearranging listener above */
document.addEventListener('DOMContentLoaded', function () {
  requestAnimationFrame(function () { requestAnimationFrame(function () { document.documentElement.classList.remove('theme-loading'); }); });
});

/* Statistics. Totals: Mate's loose figures gathered by subject. Months: a chart with nothing in it goes. */
document.addEventListener('DOMContentLoaded', function () {
  const main = document.querySelector('main');
  if (!main || !/\/statistics(\/|$)/.test(location.pathname)) return;
  const es = document.documentElement.lang === 'es' || /Estadísticas/.test(document.title);

  if (/\/statistics\/?$/.test(location.pathname)) {
    const grids = [...main.querySelectorAll('.grid.grid-cols-2')];
    const [a, b, regen] = grids.map(function (g) { return [...g.children]; });
    if (a && b && a.length === 4 && b.length === 4) {
      const cost = [...main.querySelectorAll('.card.mb-6')].find(function (c) { return c.querySelector(':scope > .stat-label'); });
      const panel = function (title, cls, cards) {
        const s = document.createElement('section');
        s.className = 'st-panel ' + cls;
        const h = document.createElement('h2');
        h.textContent = title;
        const body = document.createElement('div');
        body.append(...cards.filter(Boolean));
        s.append(h, body);
        return s;
      };
      grids[0].before(
        panel(es ? 'Consumo y coste' : 'Consumption and cost', 'st-cost', [cost, a[2], a[3]]),
        panel(es ? 'Recorrido' : 'Driving', 'st-drive', [a[0], a[1], b[0]]),
        panel(es ? 'Energía' : 'Energy', 'st-energy', [b[1], b[3]].concat(regen || [], [b[2]])));
      grids.slice(0, 3).forEach(function (g) { g.remove(); });
    }
  }

  const all = document.getElementById('collapse-all-stats');
  if (all) all.textContent = all.textContent.replace('⊟', '').trim();
  document.querySelectorAll('#stats-tree canvas').forEach(function (c) {
    const chart = window.Chart && Chart.getChart(c);
    // a month with a single day would otherwise be one slab the width of the chart
    if (chart && chart.config.type === 'bar') { chart.data.datasets.forEach(function (d) { d.maxBarThickness = 28; }); chart.update('none'); }
    if (chart && chart.data.datasets.every(function (d) { return d.data.every(function (v) { return v == null; }); })) c.parentElement.hidden = true;
  });
});

/* The six-week trend draws nothing when the car has answered for one week only: say that instead */
document.addEventListener('htmx:afterSettle', function () {
  const el = document.getElementById('ec-chart'), chart = el && el._chart;
  if (!chart || chart.w.globals.series[0].filter(function (v) { return v != null; }).length > 1) return;
  chart.destroy();
  el._chart = null;
  el.className = 'ec-empty';
  el.textContent = document.documentElement.lang === 'es' || /Estadísticas/.test(document.title)
    ? 'El coche solo tiene datos de una semana: aún no hay evolución que dibujar.'
    : 'The car has data for one week only: there is no trend to draw yet.';
});

/* Statistics · Charts: Mate's controls are all the same pill. Laid out again in three levels — when, which
   view, what is drawn — with the same links, so everything still works as Mate wrote it. */
document.addEventListener('DOMContentLoaded', function () {
  const chart = document.getElementById('stats-chart');
  const panel = chart && chart.closest('.card').previousElementSibling;
  const row = panel && panel.firstElementChild;
  const navs = row ? row.querySelectorAll('nav') : [];
  if (navs.length < 2) return;
  const es = document.documentElement.lang === 'es' || /Estadísticas/.test(document.title);
  const box = function (cls, kids) {
    const d = document.createElement('div');
    d.className = cls;
    d.append(...(kids || []).filter(Boolean));
    return d;
  };
  const text = function (cls, value) { const s = document.createElement('span'); s.className = cls; s.textContent = value; return s; };
  const chevron = function (d) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' + d + '"/></svg>'; };
  const plain = function (el, cls) { const on = /bg-brand\/20/.test(el.className); el.className = cls + (on ? ' on' : ''); return el; };

  const period = navs[0];
  period.className = 'ch-period';
  [...period.children].forEach(function (a) { plain(a, 'ch-p'); });

  const [prev, out, zin, next] = navs[1].children;
  prev.innerHTML = chevron('M15 6l-6 6 6 6');
  next.innerHTML = chevron('M9 6l6 6-6 6');
  [prev, next].forEach(function (e) { e.className = 'ch-step'; });
  [out, zin].forEach(function (e) { e.className = 'ch-zoom-b'; e.title = e.getAttribute('aria-label') || ''; });

  const fold = row.querySelector('[role="switch"]');
  if (fold) fold.className = 'ch-fold';
  const now = [...row.querySelectorAll(':scope > a')].find(function (a) { return a !== fold; });
  if (now) now.className = 'ch-now';

  // "21 dic 2026 16:37 – 28 dic 2026 16:37" says more than the line needs
  const date = panel.querySelector(':scope > details');
  date.className = 'ch-date';
  const summary = date.querySelector('summary'), full = summary.textContent.trim();
  const m = full.match(/^(\d+ \S+) (\d{4}) (\d\d:\d\d) – (\d+ \S+) (\d{4}) (\d\d:\d\d)$/);
  let short = full;
  if (m) {
    const days = /range=(24h|3d)/.test(location.search);
    short = days ? m[1] + ' ' + m[3] + ' – ' + m[4] + ' ' + m[6] : m[1] + (m[2] === m[5] ? '' : ' ' + m[2]) + ' – ' + m[4] + ' ' + m[5];
  }
  summary.className = '';
  summary.title = full;
  summary.textContent = short;
  summary.insertAdjacentHTML('beforeend', chevron('M6 9l6 6 6-6'));

  const lists = [...panel.querySelectorAll(':scope > div')].filter(function (d) { return d !== row; });
  const views = lists.find(function (d) { return d.querySelector(':scope > a'); });
  const series = lists.find(function (d) { return d !== views; });
  const add = [...panel.querySelectorAll(':scope > details')].find(function (d) { return d !== date; });
  const notes = [...panel.querySelectorAll(':scope > p')];

  const chips = series ? [...series.children] : [];
  chips.forEach(function (c) {
    const mark = c.querySelector('[aria-hidden="true"]');
    if (mark) { mark.className = mark.textContent === '▬' ? 'ch-mark strip' : 'ch-mark'; mark.textContent = ''; }
    c.className = 'ch-chip';
    c.childNodes.forEach(function (n) { const own = n.firstChild && n.childNodes.length === 1 ? n.firstChild : n; if (own.nodeType === 3 && own.textContent.trim() === 'SoC') own.textContent = es ? 'Batería' : 'Battery'; });
  });
  if (add) { add.className = 'ch-add'; add.querySelector('summary').className = ''; }

  const tabs = views ? [...views.querySelectorAll(':scope > a')] : [];
  tabs.forEach(function (a) { plain(a, 'ch-tab'); });

  panel.classList.add('st-charts');
  panel.replaceChildren(...[
    box('ch-when', [period, box('ch-nav', [prev, date, next, box('ch-zoom', [out, zin]), now]), fold]),
    tabs.length ? box('ch-row', [text('ch-label', es ? 'Vista' : 'View'), box('ch-tabs', tabs)]) : null,
    box('ch-row', [text('ch-label', es ? 'En el gráfico' : 'On the chart'), box('ch-series', chips.concat([add]))]),
  ].filter(Boolean), ...notes);
  const chosen = panel.querySelector('.ch-tab.on');
  if (chosen) chosen.parentElement.scrollLeft = chosen.offsetLeft - chosen.parentElement.offsetLeft - 16;
});

/* Two states the stylesheet used to read with :has() on a wide ancestor, which held Charts for seconds:
   every node the chart draws made the browser check the page again. Marked once from here instead. */
(function () {
  const mark = function () {
    document.querySelectorAll('.card[hx-get^="api/energy-period"]').forEach(function (c) {
      c.classList.toggle('is-bare', !!c.querySelector(':scope > .text-center.py-4'));
    });
  };
  document.addEventListener('DOMContentLoaded', mark);
  document.addEventListener('htmx:afterSettle', mark);
})();

/* Overview: a parked car's speed and gear, an idle V2L and a READY that is off say nothing */
(function () {
  function mark() {
    if (!document.body || document.body.dataset.page !== 'overview') return;
    const card = document.getElementById('status-card');
    if (card) {
      const row = card.querySelector(':scope > .grid.text-center');
      const speed = row && row.children[1] && row.children[1].lastElementChild;
      if (row) row.classList.toggle('ov-idle', !!speed && parseInt(speed.textContent, 10) === 0);
      card.querySelectorAll(':scope > .grid.text-sm > div').forEach(function (cell) {
        const value = cell.lastElementChild;
        const idle = value && value.classList.contains('text-slate-500') && /READY/.test(cell.textContent);
        const silent = cell.title && value && value.textContent.trim().endsWith('—');
        cell.classList.toggle('ov-idle', !!(idle || silent));
      });
    }
    const age = document.getElementById('ov-ago'), when = document.getElementById('ov-when');
    if (age && when) { when.textContent = age.textContent; when.classList.toggle('late', !!age.dataset.late); }
    const last = [...document.querySelectorAll('#status-card .col-span-2 > span.whitespace-nowrap.font-medium')].filter(function (s) { return /[úu]ltima señal/i.test(s.previousElementSibling ? s.previousElementSibling.textContent : ''); })[0];
    const sub = document.querySelector('main h1 + p');
    if (last && sub && last.textContent.trim() && document.body.dataset.es) {
      sub.dataset.car = sub.dataset.car || sub.textContent.trim().split(/\s+/)[0];
      sub.textContent = sub.dataset.car + ', última señal ' + last.textContent.trim();
    }
    const v2l = document.querySelector('[hx-get="api/v2l-card"]');
    if (v2l) v2l.classList.toggle('ov-idle', !v2l.querySelector('.animate-pulse, .hs-charge'));
  }
  document.addEventListener('DOMContentLoaded', mark);
  document.addEventListener('htmx:afterSettle', mark);
  setTimeout(mark, 0);
})();
/* the map measured itself before the Overview grid settled */
window.addEventListener('load', function () {
  if (document.getElementById('hero-card')) setTimeout(function () { window.dispatchEvent(new Event('resize')); }, 300);
});

/* An opened charge also shows where it was and the power it took at each battery level */
(function () {
  let library;
  function maplibre() {
    if (!library) {
      const css = document.createElement('link');
      css.rel = 'stylesheet';
      css.href = 'static/vendor/maplibre/maplibre-gl.css';
      document.head.appendChild(css);
      library = import(new URL('static/vendor/maplibre/maplibre-gl.mjs', document.baseURI).href);
    }
    return library;
  }
  // Mi Tesla's two CARTO styles, by theme
  function style() {
    const look = document.documentElement.dataset.theme === 'light' ? 'positron' : 'dark-matter';
    return 'https://basemaps.cartocdn.com/gl/' + look + '-gl-style/style.json';
  }
  // where a map stands after being dragged away: one press back to all of it
  function centre(box, title, go) {
    const back = document.createElement('button');
    back.type = 'button'; back.className = 'ch-center'; back.title = title;
    back.setAttribute('aria-label', title);
    back.innerHTML = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="1.5"/><path d="M12 2v4M12 18v4M2 12h4M18 12h4"/></svg>';
    back.addEventListener('click', go);
    box.appendChild(back);
  }
  /* A small chart read by finger, mouse or arrow keys: the words go beside its title.
     `marks` are what lights up, `near` turns 0-1 across the plot into one of them, `say(-1)` is what it says at rest. */
  window.thRead = function (box, o) {
    const plot = box.querySelector('.plot'), out = box.querySelector('output'), last = o.marks.length - 1;
    let at = -1;
    function show(i) {
      if (at >= 0) o.marks[at].classList.remove('on');
      at = i;
      if (i >= 0) o.marks[i].classList.add('on');
      const text = o.say(i);
      out.textContent = text.charAt(0).toUpperCase() + text.slice(1);
    }
    function point(e) {
      const r = plot.querySelector('.bars').getBoundingClientRect();
      const part = function (v) { return Math.max(0, Math.min(1, v)); };
      show(o.near(part((e.clientX - r.left) / r.width), part((r.bottom - e.clientY) / r.height)));
    }
    plot.addEventListener('pointermove', point);
    plot.addEventListener('pointerdown', point);
    plot.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') show(-1); });
    plot.addEventListener('blur', function () { show(-1); });
    plot.addEventListener('keydown', function (e) {
      const to = { ArrowRight: at < 0 ? 0 : at + 1, ArrowLeft: at < 0 ? last : at - 1, Home: 0, End: last }[e.key];
      if (to == null) { if (e.key === 'Escape') show(-1); return; }
      e.preventDefault();
      show(Math.max(0, Math.min(last, to)));
    });
    show(-1);
  };
  // "26 dic", from the date as the car wrote it
  window.thDay = function (stamp) {
    const es = document.documentElement.lang === 'es' || document.body.dataset.es === '1';
    const names = es ? 'ene feb mar abr may jun jul ago sep oct nov dic' : 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec';
    return +stamp.slice(8, 10) + ' ' + names.split(' ')[+stamp.slice(5, 7) - 1];
  };

  /* One trip, or many on one map (the month's report): blue lines, a lost signal dashed, never joined to each other.
     `one` adds what a single trip has: its two ends, the charges at the end, and a dot that follows the charts.
     It answers with the function that moves that dot, which works before the library arrives. */
  window.thRoutes = function (box, trips, one) {
    const runs = [].concat.apply([], trips).filter(function (run) { return run.points.length > 1; });
    if (!box || !runs.length) return;
    const es = one ? one.es : document.body.dataset.es === '1';
    const lines = { type: 'FeatureCollection', features: runs.map(function (run) {
      return { type: 'Feature', properties: { gap: !!run.gap }, geometry: { type: 'LineString', coordinates: run.points.map(function (p) { return [p[1], p[0]]; }) } };
    }) };
    let move = function () {};
    maplibre().then(function (gl) {
      const all = new gl.LngLatBounds(), fit = { padding: one ? 48 : 36, maxZoom: one ? 15 : 14 };
      lines.features.forEach(function (f) { f.geometry.coordinates.forEach(function (p) { all.extend(p); }); });
      const map = new gl.Map({ container: box, style: style(), bounds: all, fitBoundsOptions: fit, scrollZoom: false, dragRotate: false, pitchWithRotate: false, attributionControl: { compact: true },
        locale: es ? { 'NavigationControl.ZoomIn': 'Acercar', 'NavigationControl.ZoomOut': 'Alejar', 'Map.Title': 'Mapa' } : {} });
      map.touchZoomRotate.disableRotation();
      map.addControl(new gl.NavigationControl({ showCompass: false }), 'top-right');
      map.on('style.load', function () {
        if (map.getSource('trips')) return;
        const paint = { 'line-color': '#4f7df0', 'line-width': one ? 4 : 3, 'line-opacity': one ? 1 : .85 }, round = { 'line-cap': 'round', 'line-join': 'round' };
        map.addSource('trips', { type: 'geojson', data: lines });
        map.addLayer({ id: 'trips', type: 'line', source: 'trips', filter: ['!', ['get', 'gap']], layout: round, paint: paint });
        map.addLayer({ id: 'gaps', type: 'line', source: 'trips', filter: ['get', 'gap'], paint: Object.assign({ 'line-dasharray': [2, 2] }, paint) });
      });
      map.once('load', function () {
        const open = box.querySelector('.maplibregl-compact-show');
        if (open) open.classList.remove('maplibregl-compact-show');
      });
      new MutationObserver(function () { map.setStyle(style()); }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
      if (!one) return;
      const put = function (node, at, name, offset) {
        const m = new gl.Marker({ element: node, offset: offset || [0, 0] }).setLngLat([at[1], at[0]]).addTo(map);
        if (name) { if (node.tagName !== 'A') node.setAttribute('role', 'img'); node.setAttribute('aria-label', name); node.title = name; } else node.setAttribute('aria-hidden', 'true');
        return m;
      };
      const dot = function (cls) { const n = document.createElement('span'); n.className = 'ch-dot ' + cls; return n; };
      put(dot('from'), one.ends[0], es ? 'Salida' : 'Start');
      put(dot(''), one.ends[1], es ? 'Llegada' : 'Arrival');
      one.charges.forEach(function (c) {
        const a = document.createElement('a');
        a.className = 'mp-pin'; a.href = c.href; a.innerHTML = '<span><i class="mi mi-bolt" aria-hidden="true"></i></span>';
        put(a, c.at, c.name, [0, -26]);
      });
      centre(box, es ? 'Ver todo el trayecto' : 'See the whole trip', function () { map.fitBounds(all, Object.assign({ duration: matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 500 }, fit)); });
      let here = null;
      move = function (at) {
        if (!at) { if (here) here.remove(); here = null; return; }
        if (here) here.setLngLat([at[1], at[0]]); else here = put(dot('now'), at);
      };
    }).catch(function () { box.textContent = es ? 'No se ha podido abrir el mapa. Recarga la página.' : 'The map could not be opened. Reload the page.'; box.classList.add('mp-none'); });
    return function (at) { move(at); };
  };
  /* Mate's small Leaflet maps (trip, overview, events, navigation) get the same map underneath: MapLibre draws
     where their tiles went, and Leaflet keeps the lines, pins and gestures. CARTO's plain tiles ask for a key; its styles do not. */
  window.thTiles = function (url, options) {
    const Base = L.Layer.extend({
      options: { attribution: '© OpenStreetMap © CARTO' },
      onAdd: function (map) {
        const box = this._box = document.createElement('div');
        box.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none';
        map.getPane('tilePane').appendChild(box);
        map._zoomAnimated = false;                    // both maps change zoom in one step, or they would part
        if (map.options.maxZoom == null) map.options.maxZoom = 19;
        const self = this;
        maplibre().then(function (gl) {
          if (self._box !== box) return;
          self._place();
          self._gl = new gl.Map({ container: box, style: style(), interactive: false, attributionControl: false, fadeDuration: 0 });
          self._place();
          self._look = new MutationObserver(function () { self._gl.setStyle(style()); });
          self._look.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
        }).catch(function () { if (self._map) L.tileLayer(url, options).addTo(self._map); });
      },
      onRemove: function () {
        if (this._look) this._look.disconnect();
        if (this._gl) this._gl.remove();
        this._box.remove();
        this._box = this._gl = this._look = null;
      },
      getEvents: function () { return { move: this._place, zoom: this._place, viewreset: this._place, resize: this._place }; },
      _place: function () {
        const map = this._map, box = this._box;
        if (!map || !box || !map._loaded) return;
        const size = map.getSize();
        if (box.style.width !== size.x + 'px' || box.style.height !== size.y + 'px') {
          box.style.width = size.x + 'px'; box.style.height = size.y + 'px';
          if (this._gl) this._gl.resize();
        }
        L.DomUtil.setPosition(box, map.containerPointToLayerPoint([0, 0]));
        if (this._gl) { const c = map.getCenter(); this._gl.jumpTo({ center: [c.lng, c.lat], zoom: map.getZoom() - 1 }); }
      }
    });
    return new Base();
  };
  // the Map page: routes, frequent places, charging stops and the car
  function atlas() {
    const box = document.getElementById('mp-map');
    if (!box) return;
    const data = JSON.parse(document.getElementById('mp-data').textContent), es = data.es;
    const make = function (tag, cls, html) { const n = document.createElement(tag); if (cls) n.className = cls; if (html) n.innerHTML = html; if (tag === 'button') n.type = 'button'; return n; };
    const icon = function (name) { return '<i class="mi mi-' + name + '" aria-hidden="true"></i>'; };
    const num = function (v, d) { return (+v).toLocaleString(es ? 'es-ES' : 'en-GB', { minimumFractionDigits: d, maximumFractionDigits: d }); };
    const when = function (s) { return new Date(s).toLocaleString(es ? 'es-ES' : 'en-GB', { day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' }); };
    const geo = function (runs) {
      return { type: 'FeatureCollection', features: runs.filter(function (r) { return r.points.length > 1; }).map(function (r) {
        return { type: 'Feature', properties: { gap: !!r.gap }, geometry: { type: 'LineString', coordinates: r.points.map(function (p) { return [p[1], p[0]]; }) } }; }) };
    };
    maplibre().then(function (gl) {
      const runs = [].concat.apply([], data.track), lines = geo(runs), all = new gl.LngLatBounds();
      runs.forEach(function (r) { r.points.forEach(function (p) { all.extend([p[1], p[0]]); }); });
      const kept = (new URLSearchParams(location.search).get('view') || '').split(',').map(parseFloat);
      const start = kept.length === 3 && kept.every(isFinite) && Math.abs(kept[0]) <= 90 && Math.abs(kept[1]) <= 180;
      // the address keeps Mate's zoom, which counts one more than MapLibre's
      const map = new gl.Map(Object.assign({ container: box, style: style(), dragRotate: false, pitchWithRotate: false, attributionControl: { compact: true },
        locale: es ? { 'NavigationControl.ZoomIn': 'Acercar', 'NavigationControl.ZoomOut': 'Alejar', 'Map.Title': 'Mapa' } : {} },
        start ? { center: [kept[1], kept[0]], zoom: kept[2] - 1 } : { bounds: all, fitBoundsOptions: { padding: 48, maxZoom: 14 } }));
      map.touchZoomRotate.disableRotation();
      map.addControl(new gl.NavigationControl({ showCompass: false }), 'top-right');
      map.on('moveend', function () {
        const c = map.getCenter();
        if (typeof lmKeepInAddress === 'function') lmKeepInAddress('view', c.lat.toFixed(5) + ',' + c.lng.toFixed(5) + ',' + +(map.getZoom() + 1).toFixed(2));
      });
      let view = 'all', live = geo([]);
      const routes = function () { ['trips', 'gaps'].forEach(function (id) { if (map.getLayer(id)) map.setLayoutProperty(id, 'visibility', view === 'all' || view === 'routes' ? 'visible' : 'none'); }); };
      map.on('style.load', function () {
        if (map.getSource('trips')) return;
        const paint = { 'line-color': '#4f7df0', 'line-width': 3, 'line-opacity': .85 }, round = { 'line-cap': 'round', 'line-join': 'round' };
        map.addSource('trips', { type: 'geojson', data: lines });
        map.addSource('live', { type: 'geojson', data: live });
        map.addLayer({ id: 'trips', type: 'line', source: 'trips', filter: ['!', ['get', 'gap']], layout: round, paint: paint });
        map.addLayer({ id: 'gaps', type: 'line', source: 'trips', filter: ['get', 'gap'], paint: Object.assign({ 'line-dasharray': [2, 2] }, paint) });
        map.addLayer({ id: 'live', type: 'line', source: 'live', layout: round, paint: { 'line-color': '#2cc4b1', 'line-width': 4 } });
        routes();
      });
      map.once('load', function () { const open = box.querySelector('.maplibregl-compact-show'); if (open) open.classList.remove('maplibregl-compact-show'); });
      new MutationObserver(function () { map.setStyle(style()); }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });

      const pins = [];
      function pop(title, line, href, text) {
        const d = make('div', 'mp-pop'), b = make('b'), s = make('span');
        b.textContent = title; s.textContent = line; d.append(b, s);
        if (href) { const a = make('a'); a.href = href; a.textContent = text; d.appendChild(a); }
        return d;
      }
      function pin(kind, ic, name, at, body) {
        const b = make('button', 'mp-pin', '<span>' + icon(ic) + '</span>');
        new gl.Marker({ element: b }).setLngLat(at).setPopup(new gl.Popup({ offset: 18, closeButton: false, maxWidth: '17rem' }).setDOMContent(body)).addTo(map);
        b.setAttribute('aria-label', name);      // MapLibre writes its own when the marker is made
        pins.push([kind, b]);
      }
      data.places.forEach(function (p) {
        const visits = p.visits + (es ? ' visitas' : ' visits'), name = p.name || (es ? 'Sitio frecuente' : 'Frequent place');
        pin('places', 'pin', name + ', ' + visits, [p.longitude, p.latitude], pop(name, visits));
      });
      data.stations.forEach(function (s) {
        const one = s.sessions === 1, last = s.recent[0], name = s.name || (es ? 'Carga fuera de casa' : 'Charge away from home');
        const line = [one && last ? when(last.started_at) : s.sessions + (es ? ' cargas' : ' charges'), num(s.kwh, 1) + ' kWh'].concat(s.cost ? [s.cost_fmt] : []).join(', ');
        pin('stations', 'bolt', name, [s.longitude, s.latitude], pop(name, line, one && last ? 'charges/' + last.id : 'charges?station=' + encodeURIComponent(s.key),
          one ? (es ? 'Ver la carga' : 'See the charge') : (es ? 'Ver las cargas' : 'See the charges')));
      });

      // the car: Mate's own answer, asked at the pace it says, and never while the page is hidden
      const go = make('button', 'mp-go', icon('car') + '<span></span><small></small>');
      go.children[1].textContent = es ? 'Ir al coche' : 'Go to the car';
      go.hidden = true;
      box.appendChild(go);
      let car = null, at = null, key = null, pace = 0, timer, busy = false;
      go.addEventListener('click', function () { if (at) map.easeTo({ center: at, zoom: Math.max(map.getZoom(), 14) }); });
      function show(pos) {
        if (!pos) return;
        if (pos.refresh_s > 0) pace = pos.refresh_s * 1000;
        if (pos.track) {
          key = pos.track.key;
          if (!pos.track.live || Array.isArray(pos.track.segments)) {
            live = geo(pos.track.live ? pos.track.segments : []);
            if (map.getSource('live')) map.getSource('live').setData(live);
          }
        }
        const here = typeof pos.lat === 'number' && typeof pos.lon === 'number';
        go.hidden = !here;
        if (!here) { if (car) car.remove(); car = at = null; return; }
        at = [pos.lon, pos.lat];
        go.lastChild.textContent = pos.ago || '';
        if (car) car.setLngLat(at);
        else {
          car = new gl.Marker({ element: make('div', 'mp-pin mp-car', '<span>' + icon('car') + '</span>') }).setLngLat(at).addTo(map);
          car.getElement().setAttribute('role', 'img');
          car.getElement().setAttribute('aria-label', es ? 'El coche' : 'The car');
        }
      }
      function ask() {
        clearTimeout(timer);
        if (document.hidden || busy || !pace) return;
        busy = true;
        fetch('api/last-position' + (key ? '?track=' + encodeURIComponent(key) : ''), { cache: 'no-store', signal: AbortSignal.timeout(Math.max(pace, 5000)) })
          .then(function (r) { return r.ok ? r.json() : null; }).then(show).catch(function () {})
          .finally(function () { busy = false; timer = setTimeout(ask, pace); });
      }
      document.addEventListener('visibilitychange', ask);
      show(data.car);
      if (pace) timer = setTimeout(ask, pace);

      const views = document.querySelectorAll('.mp-views button');
      views.forEach(function (b) {
        b.addEventListener('click', function () {
          view = b.dataset.view;
          views.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
          pins.forEach(function (p) { p[1].style.display = view === 'all' || view === p[0] ? '' : 'none'; });
          document.querySelectorAll('.maplibregl-popup').forEach(function (p) { p.remove(); });
          routes();
        });
      });
    }).catch(function () { box.textContent = es ? 'No se ha podido abrir el mapa. Recarga la página.' : 'The map could not be opened. Reload the page.'; box.classList.add('mp-none'); });
    const more = document.querySelector('.mp-more');
    document.addEventListener('click', function (e) { if (!more.contains(e.target)) more.open = false; });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && more.open) { more.open = false; more.firstElementChild.focus(); } });
  }
  document.addEventListener('DOMContentLoaded', atlas);
  // a map to mark one point on, with its reach in metres around it; works before the library arrives
  window.thPick = function (box, center, zoom, es, picked) {
    let map, dot, at = null, metres = 100, view = null, drawn = false;
    const pin = document.createElement('span');
    pin.className = 'ch-dot';
    function ring() {
      const line = [], k = metres / 111320;
      for (let i = 0; at && i <= 64; i++) { const a = i / 32 * Math.PI; line.push([at[1] + Math.cos(a) * k / Math.cos(at[0] * Math.PI / 180), at[0] + Math.sin(a) * k]); }
      return { type: 'FeatureCollection', features: at ? [{ type: 'Feature', properties: {}, geometry: { type: 'Polygon', coordinates: [line] } }] : [] };
    }
    function paint() {
      if (!map) return;
      if (map.getSource('reach')) map.getSource('reach').setData(ring());
      if (at) dot.setLngLat([at[1], at[0]]).addTo(map); else dot.remove();
    }
    maplibre().then(function (gl) {
      map = new gl.Map({ container: box, style: style(), center: view ? [view[0][1], view[0][0]] : [center[1], center[0]], zoom: view ? view[1] : zoom, dragRotate: false, pitchWithRotate: false, attributionControl: { compact: true },
        locale: es ? { 'NavigationControl.ZoomIn': 'Acercar', 'NavigationControl.ZoomOut': 'Alejar', 'Map.Title': 'Mapa' } : {} });
      map.touchZoomRotate.disableRotation();
      map.addControl(new gl.NavigationControl({ showCompass: false }), 'top-right');
      dot = new gl.Marker({ element: pin });
      map.on('style.load', function () {
        if (!map.getSource('reach')) {
          map.addSource('reach', { type: 'geojson', data: ring() });
          map.addLayer({ id: 'reach', type: 'fill', source: 'reach', paint: { 'fill-color': '#2cc4b1', 'fill-opacity': .2 } });
          map.addLayer({ id: 'reach-edge', type: 'line', source: 'reach', paint: { 'line-color': '#2cc4b1', 'line-width': 1.5 } });
        }
        paint();
      });
      map.once('load', function () { const open = box.querySelector('.maplibregl-compact-show'); if (open) open.classList.remove('maplibregl-compact-show'); });
      map.on('click', function (e) { picked([e.lngLat.lat, e.lngLat.lng]); });
      // no background at all (a tile that fails is not that): the page is told, and told again when it comes
      const tell = function (on) { box.dispatchEvent(new CustomEvent('th-map', { detail: on })); };
      map.on('style.load', function () { drawn = true; tell(true); });
      map.on('error', function () { if (!drawn) tell(false); });
      new MutationObserver(function () { map.setStyle(style()); }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
      paint();
    });
    const api = {
      mark: function (p, r, z) { at = p ? [+p[0], +p[1]] : null; metres = r; paint(); if (p && z) api.show(p, z); },
      reach: function (r) { metres = r; paint(); },
      redraw: function () { if (map) map.resize(); },
      show: function (p, z) { view = [[+p[0], +p[1]], z]; if (map) { if (!drawn && box.hidden) map.setStyle(style()); map.resize(); map.jumpTo({ center: [+p[1], +p[0]], zoom: z }); } }
    };
    return api;
  };
  // the car, the places offered and the one chosen (Navigation); works before the library arrives
  window.thPlaces = function (box, car, es, picked) {
    let map, gl, pins = [], items = [], kind = 'pin', chosen = null, goal, wait;
    const spot = function (p) { return [p.lon, p.lat]; };
    const icon = function (name) { return '<span><i class="mi mi-' + name + '" aria-hidden="true"></i></span>'; };
    function view() {
      // no size yet, or nothing to frame: the car stays in the middle
      const all = new gl.LngLatBounds(), near = chosen ? [chosen] : kind === 'bolt' ? items : items.slice(0, 1);
      near.forEach(function (p) { all.extend(spot(p)); });
      if (car) all.extend([car[1], car[0]]);
      if (all.isEmpty()) return;
      map.resize();
      map.fitBounds(all, { padding: { top: 56, bottom: 40, left: 40, right: 56 }, maxZoom: 15, duration: matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 500 });
    }
    function paint() {
      if (!map) return;
      pins.forEach(function (m) { m.remove(); });
      pins = items.filter(function (p) { return p !== chosen; }).map(function (p) {
        // the list is the way in for the keyboard and for a screen reader: here they are only a shortcut
        const b = document.createElement('button');
        b.type = 'button'; b.className = 'mp-pin nv-pin'; b.tabIndex = -1; b.title = p.name; b.innerHTML = icon(kind);
        b.addEventListener('click', function (e) { e.stopPropagation(); picked(p); });
        const m = new gl.Marker({ element: b }).setLngLat(spot(p)).addTo(map);
        b.setAttribute('aria-hidden', 'true');
        return m;
      });
      if (goal) goal.remove();
      goal = null;
      if (chosen) {
        const d = document.createElement('div');
        d.className = 'mp-pin nv-goal'; d.innerHTML = icon(kind);
        goal = new gl.Marker({ element: d }).setLngLat(spot(chosen)).addTo(map);
        d.setAttribute('role', 'img'); d.setAttribute('aria-label', chosen.name);
      }
      clearTimeout(wait); wait = setTimeout(view, 30);
    }
    maplibre().then(function (lib) {
      gl = lib;
      map = new gl.Map({ container: box, style: style(), center: car ? [car[1], car[0]] : [-4, 40], zoom: car ? 13 : 4, scrollZoom: false, dragRotate: false, pitchWithRotate: false, attributionControl: { compact: true },
        locale: es ? { 'NavigationControl.ZoomIn': 'Acercar', 'NavigationControl.ZoomOut': 'Alejar', 'Map.Title': 'Mapa' } : {} });
      map.touchZoomRotate.disableRotation();
      map.addControl(new gl.NavigationControl({ showCompass: false }), 'top-right');
      map.once('load', function () { const open = box.querySelector('.maplibregl-compact-show'); if (open) open.classList.remove('maplibregl-compact-show'); });
      if (car) {
        const d = document.createElement('div');
        d.className = 'mp-pin mp-car'; d.innerHTML = icon('car');
        new gl.Marker({ element: d }).setLngLat([car[1], car[0]]).addTo(map);
        d.setAttribute('role', 'img'); d.setAttribute('aria-label', es ? 'El coche' : 'The car');
      }
      new MutationObserver(function () { map.setStyle(style()); }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
      paint();
    }).catch(function () { box.textContent = es ? 'No se ha podido abrir el mapa. Puedes elegir en la lista.' : 'The map could not be opened. You can pick from the list.'; box.classList.add('mp-none'); });
    return {
      list: function (next, icon) { items = next; kind = icon; paint(); },
      pick: function (p) { if (p === chosen) return; chosen = p; paint(); }
    };
  };
  function draw(gl, box, at, es) {
    const map = new gl.Map({ container: box, style: style(), center: at, zoom: 14, scrollZoom: false, dragRotate: false, pitchWithRotate: false, attributionControl: { compact: true } });
    map.touchZoomRotate.disableRotation();
    map.addControl(new gl.NavigationControl({ showCompass: false }), 'top-right');
    map.once('load', function () {
      const open = box.querySelector('.maplibregl-compact-show');
      if (open) open.classList.remove('maplibregl-compact-show');
    });
    const dot = document.createElement('span');
    dot.className = 'ch-dot';
    new gl.Marker({ element: dot }).setLngLat(at).addTo(map);
    centre(box, es ? 'Centrar en la carga' : 'Center on the charge', function () { map.easeTo({ center: at, zoom: 14 }); });
    new MutationObserver(function () { map.setStyle(style()); }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  }
  function svg(tag, attrs, text) {
    const n = document.createElementNS('http://www.w3.org/2000/svg', tag);
    Object.keys(attrs).forEach(function (k) { n.setAttribute(k, attrs[k]); });
    if (text != null) n.textContent = text;
    return n;
  }
  function block(title) {
    const box = document.createElement('section'), head = document.createElement('h3');
    head.textContent = title;
    box.appendChild(head);
    return box;
  }
  // one line per tenth of battery: the samples that share it are averaged
  function levels(samples) {
    const by = new Map();
    samples.forEach(function (s) { const k = Math.round(s[0] * 10) / 10, a = by.get(k) || [0, 0]; by.set(k, [a[0] + s[1], a[1] + 1]); });
    return [...by].map(function (e) { return [e[0], e[1][0] / e[1][1]]; }).sort(function (a, b) { return a[0] - b[0]; });
  }
  // `edge`: how far the plot sits from each side of the box, so two charts one above the other share theirs
  function chart(points, es, width, tall, edge) {
    const box = block(es ? 'Potencia según batería' : 'Power by battery level');
    const num = function (v, d) { return v.toLocaleString(es ? 'es-ES' : 'en-GB', { maximumFractionDigits: d }); };
    const read = document.createElement('p');
    box.appendChild(read);
    const w = width, h = tall || 170, left = edge ? edge[0] : 30, right = edge ? edge[1] : 8, top = 24, bottom = 24;
    const lo = points[0][0], hi = points[points.length - 1][0], max = Math.ceil(Math.max.apply(null, points.map(function (p) { return p[1]; })));
    const x = function (v) { return left + (v - lo) / (hi - lo) * (w - left - right); };
    const y = function (v) { return top + (1 - v / max) * (h - top - bottom); };
    const root = svg('svg', { viewBox: '0 0 ' + w + ' ' + h, role: 'img', 'aria-label': box.firstChild.textContent });
    root.append(svg('rect', { x: left, y: 0, width: w - left - right, height: h - bottom, rx: 4, class: 'plot' }), svg('text', { x: left - 6, y: 11, 'text-anchor': 'end' }, 'kW'));
    [0, max / 2, max].forEach(function (v) {
      root.append(svg('line', { x1: left, x2: w - right, y1: y(v), y2: y(v), class: 'grid' }), svg('text', { x: left - 6, y: y(v) + 3, 'text-anchor': 'end' }, num(v, 1)));
    });
    [lo, (lo + hi) / 2, hi].forEach(function (v, i) {
      root.appendChild(svg('text', { x: x(v), y: h - 5, 'text-anchor': ['start', 'middle', 'end'][i] }, num(v, 1) + ' %'));
    });
    const line = points.map(function (p, i) { return (i ? 'L' : 'M') + x(p[0]).toFixed(1) + ' ' + y(p[1]).toFixed(1); }).join('');
    root.append(svg('path', { d: line + 'L' + x(hi) + ' ' + y(0) + 'L' + x(lo) + ' ' + y(0) + 'Z', class: 'area' }), svg('path', { d: line, class: 'line' }));
    const dot = svg('circle', { r: 4, class: 'dot', visibility: 'hidden' });
    root.appendChild(dot);
    const rest = '';
    read.textContent = rest;
    root.addEventListener('pointermove', function (e) {
      const r = root.getBoundingClientRect(), at = lo + ((e.clientX - r.left) / r.width * w - left) / (w - left - right) * (hi - lo);
      const p = points.reduce(function (a, b) { return Math.abs(b[0] - at) < Math.abs(a[0] - at) ? b : a; });
      dot.setAttribute('cx', x(p[0])); dot.setAttribute('cy', y(p[1])); dot.setAttribute('visibility', 'visible');
      read.textContent = num(p[0], 1) + ' % · ' + num(p[1], 1) + ' kW';
    });
    root.addEventListener('pointerleave', function () { dot.setAttribute('visibility', 'hidden'); read.textContent = rest; });
    box.appendChild(root);
    return box;
  }
  document.addEventListener('toggle', function (e) {
    const card = e.target;
    if (!card.matches || !card.matches('details.charge-card') || !card.open || card.dataset.detail) return;
    const body = card.querySelector('.charge-body'), after = card.querySelector('[id^="pchart-"]');
    if (!body || !after) return;
    card.dataset.detail = '1';
    const es = document.documentElement.lang === 'es' || /Cargas/.test(document.title);
    fetch('charges/' + card.dataset.chargeId + '/detail.json').then(function (r) { return r.json(); }).then(function (data) {
      const wrap = document.createElement('div');
      wrap.className = 'ch-detail';
      after.after(wrap);
      const points = levels(data.curve);
      // a charge that barely moved the battery has no curve to speak of
      if (points.length > 4 && points[points.length - 1][0] - points[0][0] >= 1) {
        if (!card.closest('#ch-page')) wrap.appendChild(chart(points, es, Math.max(280, Math.min(560, wrap.clientWidth)), 170));
        else {
          // on its page it stands over Mate's chart: both plots start and end at the same place, at any width
          let last = '', box = null;
          const fit = function () {
            const style = getComputedStyle(after), a = after.getBoundingClientRect(), row = after.querySelector('.apexcharts-grid-row');
            const from = a.left + parseFloat(style.paddingLeft) + 1, to = a.right - parseFloat(style.paddingRight) - 1, r = row && row.getBoundingClientRect();
            const edge = r && r.width ? [Math.round(r.left - from), Math.round(to - r.right)] : [36, 36], width = Math.round(to - from);
            if (width < 100 || last === (last = width + ' ' + edge)) return;
            const next = chart(points, es, width, 236, edge);
            if (box) box.replaceWith(next); else wrap.prepend(next);
            box = next;
          };
          fit();
          new ResizeObserver(function () { fit(); setTimeout(fit, 500); }).observe(after);
          new MutationObserver(fit).observe(after, { childList: true, subtree: true });
        }
      }
      if (data.lat == null || data.lon == null) return;
      // the map closes the page
      const place = block(es ? 'Ubicación' : 'Location'), box = document.createElement('div');
      place.className = 'ch-place';
      box.className = 'ch-map';
      place.appendChild(box);
      (card.closest('#ch-page') || wrap).appendChild(place);
      maplibre().then(function (gl) { draw(gl, box, [data.lon, data.lat], es); });
    }).catch(function () { delete card.dataset.detail; });
  }, true);
})();

/* A charge's row leads to its own page, as a trip's does */
document.addEventListener('click', function (e) {
  const row = e.target.closest && e.target.closest('#recent summary.charge-row, #charges-day-drawer summary.charge-row');
  if (!row || e.target.closest('button, a, input, select, textarea, label, form, [data-row-editor], [data-tip]')) return;
  e.preventDefault();
  e.stopPropagation();
  const url = new URL('charges/' + row.parentElement.dataset.chargeId, document.baseURI);
  if (e.metaKey || e.ctrlKey) window.open(url, '_blank'); else location.href = url;
}, true);

/* A link to one charge (the banner, events, the map) goes to its page */
(function () {
  const id = new URLSearchParams(location.search).get('highlight');
  if (/\/charges$/.test(location.pathname) && /^\d+$/.test(id || '')) location.replace(new URL('charges/' + id, document.baseURI));
})();

/* Schedules: what could not be read from the car is not "none", and saving over it would replace it blindly. */
window.thUnread = function (pre, d) {
  const es = /Programaci/.test(document.title), many = pre === 'cls' && d && d.count > 1;
  const stop = !!(d && d.unread) || many, box = document.getElementById(pre + '-summary'), form = box && box.parentElement.querySelector('form');
  if (!form) return stop;
  form.inert = stop;
  form.classList.toggle('th-unread', stop);
  if (!stop) return false;
  document.getElementById(pre + '-badge').textContent = '—';
  box.textContent = many
    ? (es ? 'El coche tiene ' + d.count + ' programaciones de clima, hechas en la app de Leapmotor. Cámbialas allí: desde aquí se borrarían todas menos una.' : 'The car holds ' + d.count + ' climate schedules, made in the Leapmotor app. Change them there: from here all but one would be lost.')
    : (es ? 'No se ha podido leer del coche. Recarga la página para intentarlo otra vez.' : 'It could not be read from the car. Reload the page to try again.');
  return true;
};

/* Vehicle: when the car does not answer, what was already on screen stays, with the time it was read. */
document.addEventListener('htmx:beforeSwap', function (e) {
  const box = e.detail.target;
  if (!box || (box.id !== 'vehicle-status' && box.id !== 'ov-car')) return;
  const now = function () { return new Date().toLocaleTimeString('es', { hour: '2-digit', minute: '2-digit' }); };
  if (/class="vh"/.test(e.detail.xhr.responseText)) { box.dataset.read = now(); return; }
  const card = box.querySelector('.vh');
  if (!card) return;
  e.detail.shouldSwap = false;
  let note = card.querySelector('.vh-old');
  if (!note) { note = document.createElement('p'); note.className = 'vh-old'; card.appendChild(note); }
  const es = document.body.dataset.es, at = box.dataset.read;
  note.textContent = es ? 'El coche no responde.' + (at ? ' Datos de las ' + at + '.' : '') : 'The car is not answering.' + (at ? ' Read at ' + at + '.' : '');
});

/* Commands: the same pieces as Prepare the car. Mate's own buttons and inputs stay in the page and do the sending. */
document.addEventListener('DOMContentLoaded', function () {
  if (!document.getElementById('cmd-grid')) return;
  const es = document.documentElement.lang === 'es' || /Comandos/.test(document.title);
  const T = function (a, b) { return es ? a : b; };
  const $ = function (s, r) { return (r || document).querySelector(s); };
  const tile = function (cmd) { const e = $('#cmd-grid #result-' + cmd); return e && e.closest('.rounded-lg'); };
  /* Mate hides what this car or account cannot do with one style rule per command */
  const denied = function (path) {
    return Array.from(document.querySelectorAll('style')).some(function (s) {
      return s.textContent.indexOf('[hx-post="api/') === 0 && s.textContent.indexOf('[hx-post="' + path + '"]') !== -1; });
  };
  const words = function (e) { return e ? e.textContent.replace(/^[^\p{L}\d¿¡]+/u, '').trim() : ''; };
  const set = function (e, t) { if (e && e.textContent !== t) e.textContent = t; };

  function sw(row, name, on, act) {
    let i = $('.pc-sw', row);
    if (!i) {
      i = document.createElement('input'); i.type = 'checkbox'; i.className = 'pc-sw'; i.setAttribute('role', 'switch'); i.setAttribute('aria-label', name);
      i.addEventListener('change', function () { const want = i.checked; i.blur(); act(want); });
      row.append(i); row.classList.add('cmd-switch');
    }
    if (!document.querySelector('#cmd-grid.cmds-busy') && i.checked !== on) i.checked = on;
  }

  function paint() {
    const grid = $('#cmd-grid'), cool = $('[hx-post="api/command/quick_cool"]', grid);
    if (!cool) return;
    const tiles = cool.closest('.grid'), card = tiles.closest('.card'), sliders = $('#clim-temp-slider').closest('.grid');
    const lit = Array.from(tiles.children).find(function (t) { return !t.matches('.cmd-off') && $('span.rounded-full[class*="-400/10"]', t); });
    if (!$('.cmd-off', tiles)) {
      const off = document.createElement('div');
      off.className = 'rounded-lg cmd-off';
      off.innerHTML = '<span class="h-7 flex items-center"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 4v7M7.5 6.8a7 7 0 1 0 9 0"/></svg></span><span class="text-xs">' + T('Apagada', 'Off') + '</span><div class="mt-auto"><button type="button"></button></div>';
      $('button', off).setAttribute('aria-label', T('Apagar la climatización', 'Turn the climate off'));
      $('button', off).addEventListener('click', function () { const on = $('.cmd-lit:not(.cmd-off) button', tiles); if (on) on.click(); });
      tiles.prepend(off);
      if (tile('ac_on')) set($('span.text-xs', tile('ac_on')), 'Auto');
      if (es && tile('windshield_defrost')) set($('span.text-xs', tile('windshield_defrost')), 'Desempañar');
      const rec = tile('recirc_toggle'); if (rec) { sliders.append(rec); rec.classList.add('cmd-recirc'); rec.dataset.on = $('span.rounded-full[class*="-400/10"]', rec) ? '1' : ''; }
      const say = document.createElement('p'); say.className = 'cmd-say'; say.setAttribute('role', 'status'); tiles.after(say);
      const now = $('.justify-between > span', card);   /* "6 °C → 21 °C consigna": the target is said on its own row */
      if (now) { now.className = 'cmd-in'; now.textContent = T('Dentro, ', 'Inside, ') + now.textContent.split('→')[0].trim(); now.dataset.t = now.textContent; }
      const val = $('#clim-temp-val'); val.nextSibling.textContent = ' °C';
      if (es) document.querySelectorAll('#cmd-grid aside span.text-xs').forEach(function (s) { if (/calefactables/.test(s.textContent)) s.textContent = 'Retrovisores calefactados'; });
      /* Find the car goes with the car; what is left is about charging */
      const find = tile('find_car'), quick = find && find.closest('.card');
      if (find) { $('.card > .grid', grid).append(find); set($('.font-semibold', quick), tile('unlock_charger') ? T('Batería y cable', 'Battery and cable') : T('Batería', 'Battery')); }
    }
    /* Off only when the car says so: on in a mode with no tile of its own (AUTO, on some cars) or unknown lights nothing */
    const known = $('span.rounded-full', tile('quick_cool')).matches('.bg-slate-700') || !!lit, off = !lit && known && $('#clim-temp-slider').disabled;
    Array.from(tiles.children).forEach(function (t) {
      t.classList.toggle('cmd-lit', t === lit || (off && t.matches('.cmd-off')));
      const id = $('[id^="result-"]', t); t.classList.toggle('cmd-denied', !!id && denied('api/command/' + id.id.slice(7)));
    });
    const offBtn = $('.cmd-off button', tiles), mute = !lit; if (offBtn.disabled !== mute) offBtn.disabled = mute;
    /* What a mode answers does not fit in its tile: on its way, in the card's header; a refusal, under the modes */
    let busy = false, bad = '', col = '';
    tiles.querySelectorAll('[id^="spin-"].text-rose-400').forEach(function () { busy = true; });
    tiles.querySelectorAll('[id^="result-"]').forEach(function (r) { if (words(r)) { bad = words(r); col = $('[data-warn], [data-accepted]', r) ? 'warn' : 'bad'; } });
    // while it is off its temperature has no row of its own
    const slider = document.getElementById('clim-temp-slider'), set_ = slider && slider.disabled && $('span.rounded-full', slider.closest('.rounded-lg'));
    const now = $('.cmd-in', card); if (now) set(now, busy ? T('Enviando…', 'Sending…') : (grid.matches('.cmd-none') || (!lit && !off) ? (lit || off ? words($('.cmd-lit span.text-xs', tiles)) : known ? T('Encendida', 'On') : T('Sin datos', 'No data')) + ' · ' : '') + now.dataset.t + (off && set_ && !grid.matches('.cmd-none') ? T(' · Elegida, ', ' · Set to ') + words(set_) : ''));
    const say = $('.cmd-say', card); set(say, bad); if (say.dataset.k !== col) say.dataset.k = col;

    const wheel = $('input[hx-post="api/command/steering_heat_on"]', grid);
    if (wheel) sw(wheel.closest('.rounded-lg'), T('Volante calefactado', 'Heated wheel'), +wheel.value > 0, function (want) {
      wheel.dataset.from = wheel.value; wheel.value = want ? 2 : 0;
      wheel.dispatchEvent(new Event('input', { bubbles: true })); wheel.dispatchEvent(new Event('change', { bubbles: true })); });
    const rec = $('.cmd-recirc', grid);
    if (rec) sw(rec, T('Recirculación', 'Recirculation'), !!rec.dataset.on, function () { $('button', rec).click(); });
    const mir = $('form[hx-post*="mirror_heat"]', grid);
    if (mir) sw(mir.closest('.rounded-lg'), T('Retrovisores calefactados', 'Heated mirrors'), /_off$/.test(mir.getAttribute('hx-post')), function () { $('button', mir).click(); });

    /* Nothing Mate will not send is left looking pressable */
    [['steering_heat_on', wheel], ['mirror_heat_on', mir]].forEach(function (x) { if (x[1]) x[1].closest('.rounded-lg').classList.toggle('cmd-denied', denied('api/command/' + x[0])); });
    document.querySelectorAll('.cmd-seat').forEach(function (g) {
      const row = g.closest('.rounded-lg'), pos = $('input[hx-post^="api/seat/"]', row).getAttribute('hx-post').split('/').pop();
      const h = denied('api/seat/heat/' + pos), v = denied('api/seat/vent/' + pos);
      row.classList.toggle('cmd-denied', h && v); g.classList.toggle('no-hot', h); g.classList.toggle('no-cold', v);
    });
    [['open_windows', 'winsLbl'], ['open_sunshade', 'shadeLbl']].forEach(function (x) { const i = $('input[oninput^="' + x[1] + '"]', grid); if (i) i.parentElement.classList.toggle('cmd-denied', denied('api/command/' + x[0])); });
    const none = denied('api/command/lock') && denied('api/command/quick_cool') && denied('api/command/find_car');
    grid.classList.toggle('cmd-none', none);
    let note = $('#cmd-note');
    if (none && !note) { note = document.createElement('p'); note.id = 'cmd-note'; note.setAttribute('role', 'status'); note.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8v.01"/></svg><span>' + T('Ahora no se pueden enviar órdenes al coche. Este es su último estado; los mandos vuelven solos.', 'Commands cannot be sent right now. This is the last known state; the controls come back on their own.') + '</span>'; grid.before(note); }
    if (!none && note) note.remove();
  }
  paint();
  document.addEventListener('htmx:afterSwap', paint);
  document.addEventListener('htmx:afterSettle', paint);
  setInterval(paint, 300);
});

/* Commands: how far the windows and the sunshade open. Mate's own sliders, which send on their own; here they get
   the theme's look, say what letting go will do, and wait for the keys to rest. The grid is not swapped under a finger,
   and what was asked for stays on screen until the car reports it (or 80 s go by: then, what the car says). */
document.addEventListener('DOMContentLoaded', function () {
  if (!document.getElementById('cmd-grid')) return;
  const SEL = '#cmd-grid input:is([oninput^="winsLbl"], [oninput^="shadeLbl"])', asked = {};
  const T = function (a, b) { return document.body.dataset.es !== undefined ? a : b; };
  const kind = function (i) { return /^wins/.test(i.getAttribute('oninput')) ? 'wins' : 'shade'; };
  const path = function (e) { return ((e.detail.pathInfo || {}).requestPath || '').replace(/^.*\/api\//, 'api/'); };
  let held = false, keyed = null, missed = false;
  function pct(i, v) { return kind(i) === 'wins' ? +WINS_STOPS[v] : +v; }
  function draw(i) {
    const k = kind(i), tile = i.closest('.rounded-lg'), badge = tile.querySelector('span.rounded-full'), scale = i.nextElementSibling;
    if (!badge || !scale) return;
    if (!i._level) {
      i._level = true; i.classList.add('th-range'); i.parentElement.classList.add('cmd-level');
      i.setAttribute('aria-label', tile.querySelector('span.text-xs').textContent.trim());
      badge.dataset.t = badge.textContent.replace(/[●○]/g, '').trim(); badge.dataset.open = /amber|brand/.test(badge.className) ? '1' : '';
      Array.from(scale.children).forEach(function (s, n, all) { s.textContent = s.textContent.replace('○', '').replace(/(\d)%/, '$1 %').trim(); s.style.setProperty('--at', n / (all.length - 1)); });
    }
    const now = asked[k];
    if (now && (Date.now() > now.until || Math.abs(i.defaultValue - now.v) <= (k === 'wins' ? 0 : 5))) delete asked[k];
    const busy = held === i || keyed === i;
    if (asked[k] && !busy && i.value !== asked[k].v) i.value = asked[k].v;
    const p = pct(i, i.value), rest = i.value === i.defaultValue, moving = asked[k] && !busy;
    /* opened from the car: Mate still holds its own last order, closed */
    const unknown = rest && !busy && p === 0 && !!badge.dataset.open;
    i.classList.toggle('none', unknown);
    i.style.setProperty('--p', unknown ? '0%' : (i.value - i.min) / (i.max - i.min) * 100 + '%');
    i.setAttribute('aria-valuetext', unknown ? badge.dataset.t : p === 0 ? scale.children[0].textContent : p + ' %');
    const to = p === 0 ? T('Cerrar', 'Close') : (p < pct(i, i.defaultValue) ? T('Dejar al ', 'Leave at ') : T('Abrir al ', 'Open to ')) + p + ' %';
    const text = moving ? T('Moviéndose: ', 'Moving: ') + (p === 0 ? T('cerrar', 'close') : p + ' %') : !rest ? to : badge.dataset.open && p > 0 && p < 100 ? badge.dataset.t + ', ' + p + ' %' : badge.dataset.t;
    if (badge.textContent !== text) badge.textContent = text;
  }
  function all() { document.querySelectorAll(SEL).forEach(draw); }
  const mine = function (e) { return e.target.matches && e.target.matches(SEL) ? e.target : null; };
  function free() {   // let go: a refresh that waited comes now, unless an order is about to bring its own
    held = false;
    setTimeout(function () { const a = document.activeElement; if (a && a.matches(SEL) && !keyed) a.blur(); all(); if (missed && !held && !keyed) { missed = false; refreshCmdGrid(); } }, 400);
  }
  document.addEventListener('pointerdown', function (e) { const i = mine(e); if (i && !i.disabled) held = i; }, true);
  ['pointerup', 'touchend', 'touchcancel', 'mouseup'].forEach(function (n) { document.addEventListener(n, function () { if (held) free(); }, true); });
  document.addEventListener('input', function (e) { const i = mine(e); if (i) draw(i); }, true);
  /* Every arrow press is a change: send the last one, once they rest */
  let timer = 0;
  function go() { clearTimeout(timer); const i = keyed; keyed = null; if (i && i.isConnected && i.value !== i.defaultValue) i.dispatchEvent(new Event('change', { bubbles: true })); all(); }
  document.addEventListener('keydown', function (e) {
    const i = mine(e); if (!i || i.disabled) return;
    if (e.key === 'Enter') { if (keyed) go(); return; }
    if (/^(Arrow|Page|Home|End)/.test(e.key)) { keyed = i; clearTimeout(timer); timer = setTimeout(go, 1000); }
  }, true);
  document.addEventListener('change', function (e) { const i = mine(e); if (!i) return; if (keyed === i) e.stopPropagation(); else if (i.value === i.defaultValue && !asked[kind(i)]) e.stopPropagation(); }, true);
  document.addEventListener('focusout', function (e) { if (keyed && mine(e) === keyed) go(); }, true);
  document.addEventListener('htmx:beforeSwap', function (e) { if (e.detail.target && e.detail.target.id === 'cmd-grid' && (held || keyed)) { e.detail.shouldSwap = false; missed = true; } });
  document.addEventListener('htmx:beforeRequest', function (e) {
    const p = path(e), k = p === 'api/windows' ? 'wins' : p === 'api/sunshade' ? 'shade' : ''; if (!k) return;
    const i = document.querySelector('#cmd-grid input[oninput^="' + k + 'Lbl"]'); if (!i) return;
    e.detail.xhr._was = asked[k]; asked[k] = { v: i.value, until: Date.now() + 80000 }; all();
  });
  document.addEventListener('htmx:afterRequest', function (e) {
    const p = path(e), k = p === 'api/windows' ? 'wins' : p === 'api/sunshade' ? 'shade' : '';
    if (/^api\/command\/(open|close)_(windows|sunshade)/.test(p)) delete asked[/windows/.test(p) ? 'wins' : 'shade'];
    if (!k) return;
    const said = e.detail.xhr.responseText || '', bad = !e.detail.successful || /data-warn|ef4444/.test(said), box = document.getElementById(k + '-res');
    if (bad) {
      if (e.detail.xhr._was) asked[k] = e.detail.xhr._was; else delete asked[k];
      const i = document.querySelector('#cmd-grid input[oninput^="' + k + 'Lbl"]'); if (i && !asked[k]) i.value = i.defaultValue;
      if (box) { const words = box.textContent.replace(/[^\p{L}\p{N}]/gu, ''); box.dataset.bad = '1'; if (!e.detail.successful || !words) box.textContent = e.detail.successful ? T('Todavía se está moviendo. Espera a que pare.', 'Still moving. Wait until it stops.') : T('No se ha podido enviar.', 'Could not be sent.'); }
    } else if (k === 'shade') [4000, 12000, 22000, 35000, 50000, 70000, 82000].forEach(function (ms) { setTimeout(function () { refreshCmdGrid(); }, ms); });   // Mate reads the windows again by itself, not the sunshade
    all();
  });
  all();
  document.addEventListener('htmx:afterSwap', all); document.addEventListener('htmx:afterSettle', all);
  setInterval(all, 500);
});

/* Wallbox: the current limit goes when the handle is let go, or once the keys rest; a refusal puts it back. */
(function () {
  const es = function () { return document.body.dataset.es !== undefined; }, form = function (e) { return e.target.closest && e.target.closest('.wb-ctl'); };
  const shown = function (f, v) { return String(+v).replace('.', es() ? ',' : '.') + ' ' + f.dataset.unit; };
  const say = function (f, text, bad) { const s = f.querySelector('.wb-said'); s.textContent = text; s.classList.toggle('bad', !!bad); f.classList.toggle('said', !!text); };
  function draw(f) {
    const i = f.querySelector('input'), v = f.dataset.known === '' && !f.dataset.open ? null : i.value;
    f.querySelector('output').textContent = v === null ? (es() ? 'sin datos' : 'unknown') : shown(f, v);
    i.setAttribute('aria-valuetext', shown(f, i.value));
    i.style.setProperty('--p', v === null ? '0%' : (i.value - i.min) / (i.max - i.min) * 100 + '%');
  }
  function start() { document.querySelectorAll('.wb-ctl').forEach(draw); }
  document.addEventListener('DOMContentLoaded', start);
  document.addEventListener('htmx:afterSettle', start);
  document.addEventListener('input', function (e) { const f = form(e); if (f) { f.dataset.open = 1; say(f, ''); draw(f); } });
  // one order at a time: what is chosen while one is on its way goes after it, and only the last one speaks
  let wait = 0, busy = false, moving = false;
  const value = function (f) { return +f.querySelector('input').value; };
  function send(f) {
    if (busy) return;
    if (f.dataset.known !== '' && value(f) === +f.dataset.known) { say(f, ''); return; }
    busy = true; f.dataset.sent = value(f);
    say(f, es() ? 'Guardando…' : 'Saving…');
    htmx.trigger(f, 'wb-send');
  }
  document.addEventListener('submit', function (e) { if (form(e)) e.preventDefault(); }, true);
  document.addEventListener('input', function (e) { if (form(e)) { moving = true; clearTimeout(wait); wait = 0; } });
  // let go where it was picked up, the browser fires no "change": the release itself counts too
  function settle(e) {
    const f = form(e); if (!f || (!moving && e.type !== 'change')) return;
    moving = false; clearTimeout(wait);
    wait = setTimeout(function () { wait = 0; send(f); }, 400);
  }
  ['change', 'pointerup', 'pointercancel', 'touchend', 'keyup', 'focusout'].forEach(function (n) { document.addEventListener(n, settle); });
  // an automation may have changed it meanwhile: asked again on coming back to the page
  document.addEventListener('visibilitychange', function () {
    if (!document.hidden && !busy && !moving && !wait && document.querySelector('#wb-max .wb-ctl')) htmx.ajax('GET', 'api/wallbox/control', { target: '#wb-max', swap: 'innerHTML' });
  });
  document.addEventListener('htmx:afterRequest', function (e) {
    const f = e.target.matches && e.target.matches('.wb-ctl') ? e.target : null; if (!f) return;
    const ok = e.detail.successful && /data-ok="1"/.test(e.detail.xhr.response || ''), sent = +f.dataset.sent;
    busy = false;
    if (ok) f.dataset.known = sent;
    if (moving || wait) return;
    if (value(f) !== sent) { send(f); return; }
    if (!ok) { delete f.dataset.open; if (f.dataset.known !== '') f.querySelector('input').value = f.dataset.known; draw(f); }
    say(f, ok ? (es() ? 'Guardado' : 'Saved') : es() ? 'No se ha podido cambiar. Inténtalo otra vez.' : 'It could not be changed. Try again.', !ok);
    if (ok) setTimeout(function () { if (/^(Guardado|Saved)$/.test(f.querySelector('.wb-said').textContent)) say(f, ''); }, 3000);
  });
})();
