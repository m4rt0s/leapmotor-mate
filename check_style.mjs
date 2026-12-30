// Style check: opens every page in both themes, phone and desktop, and says what does not follow the shared style.
//   node check_style.mjs http://127.0.0.1:4556 [page …]      (needs Chrome; only looks, never presses anything)
import { spawn } from 'node:child_process';
import { mkdtempSync, readFileSync, readdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
const base = process.argv[2] || 'http://127.0.0.1:4556';
const PAGES = process.argv.length > 3 ? process.argv.slice(3) : ['', 'trips', 'charges', 'statistics', 'statistics/consumption', 'statistics/charts',
  'commands', 'vehicle', 'map', 'events', 'wallbox', 'battery', 'report', 'costs', 'scheduling', 'prepare-car', 'navigation', 'maintenance', 'settings', 'trips/12', 'charges/7'];
const VIEWS = [[390, 'light'], [390, 'dark'], [1280, 'light'], [1280, 'dark']];
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = ms => new Promise(r => setTimeout(r, ms));

function inspect() {
  const css = getComputedStyle(document.documentElement), out = [];
  const probe = document.createElement('i'); document.body.append(probe);
  const token = n => { probe.style.cssText = 'position:absolute;background:var(' + n + ')'; return getComputedStyle(probe).backgroundColor; };
  const rem = parseFloat(css.fontSize), PAGE = token('--page'), CARD = token('--surface');
  const size = n => { probe.style.cssText = 'position:absolute;width:var(' + n + ')'; return getComputedStyle(probe).width; };
  const R = parseFloat(size('--r-card')), PAD = parseFloat(size('--pad-card'));
  const main = document.querySelector('main'), clear = c => c === 'rgba(0, 0, 0, 0)' || c === 'transparent';
  const name = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id.replace(/\d+$/, '*') : '') + [...e.classList].slice(0, 2).map(c => '.' + c).join('');
  const control = e => e.closest('button,input,select,textarea,label,summary,canvas,svg,img,dialog,nav,[role="group"],[role="tablist"],[role="slider"],[role="img"],.maplibregl-map,.leaflet-container,.apexcharts-canvas,[data-control],#cmd-grid .rounded-lg')
    || (e.tagName === 'A' && e.offsetHeight < 60);
  if (getComputedStyle(document.body).backgroundColor !== PAGE) out.push('page background is not --page');
  const h1 = main.querySelector('h1'), column = h1 && h1.getBoundingClientRect().left;
  if (h1 && Math.abs(parseFloat(getComputedStyle(h1).fontSize) - (innerWidth < 768 ? 2 : 2.5) * rem) > 1 && !/^(trips|charges)\/\d/.test(location.pathname.slice(1))) out.push('h1 is ' + getComputedStyle(h1).fontSize);
  const cards = [];
  (function walk(e, inside) {
    for (const k of e.children) {
      const c = getComputedStyle(k), r = k.getBoundingClientRect();
      if (!k.checkVisibility({ visibilityProperty: true }) && c.display !== 'contents' || (!r.width && c.display !== 'contents') || /-bar$/.test(k.id) && k.id !== 'day-bar') continue;
      if (control(k) || k.id === 'status-card' && innerWidth >= 768) continue;   // on a wide screen it is the right half of the first card
      const painted = !clear(c.backgroundColor) && c.backgroundColor !== (inside ? CARD : PAGE), line = parseFloat(c.borderLeftWidth) > 0 && !clear(c.borderLeftColor);
      const big = r.width > 140 && r.height > 60;   // one line of text is a row, not a card
      if (big && (painted || line) && !inside) {
        cards.push(k); const bad = [];
        if (c.backgroundColor !== CARD) bad.push('background ' + c.backgroundColor);
        if (line) bad.push('border');
        if (Math.abs(parseFloat(c.borderTopLeftRadius) - R) > .6) bad.push('radius ' + c.borderTopLeftRadius);
        if (c.boxShadow !== 'none' && !/rgba\(\d+, \d+, \d+, 0(\.0\d*)?\)/.test(c.boxShadow)) bad.push('shadow');
        const text = [...k.querySelectorAll('h2,h3,p,dt,strong')].find(x => x.offsetParent && x.textContent.trim() && !control(x));
        if (text) { const gap = text.getBoundingClientRect().left - r.left; if (text.matches('h2') && Math.abs(gap - PAD) > 1.6) bad.push('title ' + Math.round(gap) + 'px from the edge'); }
        if (r.left < column - 1.5) bad.push('sticks out of the column');
        if (bad.length) out.push('card ' + name(k) + ': ' + bad.join(', '));
        walk(k, true);
      } else if (big && painted && inside && !k.matches('.mt-kind.replace'))   // the tint tells what is replaced from what is only checked
         out.push('box inside a card: ' + name(k) + ' ' + c.backgroundColor);
      else walk(k, inside);
    }
  })(main, false);
  const small = new Set();
  main.querySelectorAll('*').forEach(e => { if (e.offsetParent && [...e.childNodes].some(n => n.nodeType === 3 && n.data.trim()) && parseFloat(getComputedStyle(e).fontSize) < .75 * rem - .1 && !e.closest('.maplibregl-ctrl-attrib,.leaflet-control-attribution')) small.add(name(e) + ' ' + getComputedStyle(e).fontSize); });
  if (small.size) out.push('text under 12px: ' + [...small].slice(0, 4).join(', '));
  if (document.documentElement.scrollWidth > innerWidth) out.push('scrolls sideways');
  probe.remove();
  return { out: [...new Set(out)], cards: cards.length };
}

async function run(view, port) {
  const [width, theme] = view, found = {};
  const chrome = spawn(CHROME, ['--headless=new', '--remote-debugging-port=' + port, '--user-data-dir=' + mkdtempSync(tmpdir() + '/style-'), '--no-first-run', 'about:blank'], { stdio: 'ignore' });
  try {
    let tab; for (let i = 0; i < 60 && !tab; i++) { await sleep(200); tab = (await fetch(`http://127.0.0.1:${port}/json`).then(r => r.json()).catch(() => [])).find(t => t.type === 'page'); }
    const ws = new WebSocket(tab.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
    let id = 0; const wait = {}; ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) wait[m.id](m.result); };
    const send = (method, params = {}) => new Promise(r => { wait[++id] = r; ws.send(JSON.stringify({ id, method, params })); });
    await send('Page.enable'); await send('Emulation.setDeviceMetricsOverride', { width, height: 1000, deviceScaleFactor: 1, mobile: width < 700 });
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: theme }] });
    for (const p of PAGES) {
      await send('Page.navigate', { url: base + '/' + p }); let r, before = '';
      for (let i = 0; i < 24; i++) {                    // until two looks in a row say the same
        await sleep(350);
        r = await send('Runtime.evaluate', { expression: `document.readyState === 'complete' && !document.documentElement.classList.contains('theme-loading') && document.querySelector('main') ? (${inspect})() : null`, returnByValue: true });
        const now = JSON.stringify(r.result?.value ?? null); if (now !== 'null' && now === before) break; before = now;
      }
      if (!r.result?.value && !r.exceptionDetails) r = { result: { value: { out: ['did not finish loading'], cards: 0 } } };
      found[p || 'home'] = r.exceptionDetails ? { out: ['could not be checked: ' + (r.exceptionDetails.exception?.description || '').slice(0, 120)] } : r.result.value;
    }
    ws.close();
  } finally { chrome.kill(); }
  return found;
}

// greys written by hand in the theme: they have to be one of the variables at the top of theme.css
const here = new URL('.', import.meta.url).pathname; let bad = 0;
for (const f of readdirSync(here).filter(f => f === 'theme.css' || f.endsWith('.html'))) {
  readFileSync(here + f, 'utf8').split('\n').forEach((line, i) => {
    if (/style\*=/.test(line) || /^\s*(:root|html\[data-theme="light"\]) \{ --page/.test(line)) return;
    for (const m of line.matchAll(/(?:background(?:-color)?|border[\w-]*|box-shadow)\s*:[^;}]*?#([0-9a-f]{6})\b/gi)) {
      const c = [0, 2, 4].map(k => parseInt(m[1].slice(k, k + 2), 16));
      if (Math.max(...c) - Math.min(...c) < 20 && Math.min(...c) < 255) { bad++; console.log('x ' + f + ':' + (i + 1) + ' grey written by hand #' + m[1]); }
    }
  });
}
const all = await Promise.all(VIEWS.map((v, i) => run(v, (+process.env.PORT || 9410) + i)));
for (const p of PAGES.map(p => p || 'home')) {
  const lines = {};
  all.forEach((f, i) => f[p].out.forEach(t => (lines[t] ||= []).push(VIEWS[i].join(' '))));
  bad += Object.keys(lines).length;
  console.log((Object.keys(lines).length ? 'x ' : '. ') + p + '  (cards seen: ' + all.map(f => f[p].cards).join('/') + ')');
  for (const [t, v] of Object.entries(lines)) console.log('    ' + t + (v.length === VIEWS.length ? '' : '  [' + v.join(', ') + ']'));
}
console.log(bad ? bad + ' things off the shared style' : 'everything follows the shared style');
process.exitCode = bad ? 1 : 0;
