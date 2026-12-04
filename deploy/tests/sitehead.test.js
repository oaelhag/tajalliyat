// ترويسة الموقع في صفحات n/ وfeel/. node deploy/tests/sitehead.test.js <مجلد-مبني>
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const ROOT = path.resolve(process.argv[2]);
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'application/javascript', '.json': 'application/json', '.css': 'text/css', '.woff2': 'font/woff2', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.webmanifest': 'application/manifest+json' };
const server = http.createServer((req, res) => {
  let p = decodeURIComponent(new URL(req.url, 'http://x').pathname); if (p.endsWith('/')) p += 'index.html';
  const f = path.join(ROOT, p);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); res.end('nf'); return; }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); res.end(fs.readFileSync(f));
});
let fails = 0; const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };
const wait = ms => new Promise(r => setTimeout(r, ms));
const PAGES = [['feel/sad/', 'قلبي الآن'], ['feel/rizq/', 'قلبي الآن'], ['feel/', 'قلبي الآن'], ['n/rahman/', 'الأسماء'], ['n/wakil/', 'الأسماء']];
(async () => {
  await new Promise(r => server.listen(8899, r));
  const all = [...fs.readdirSync(path.join(ROOT, 'n')).map(d => 'n/' + d + '/'), ...fs.readdirSync(path.join(ROOT, 'feel')).filter(d => fs.statSync(path.join(ROOT, 'feel', d)).isDirectory()).map(d => 'feel/' + d + '/'), 'feel/'];
  const miss = all.filter(u => !fs.readFileSync(path.join(ROOT, u, 'index.html'), 'utf8').includes('id="sitehead"'));
  ok(miss.length === 0, `every n/ and feel/ page has the header (${all.length} pages) ${miss.slice(0, 3)}`);
  const b = await chromium.launch();
  for (const [label, w] of [['w240', 240], ['w360', 360], ['w1280', 1280]]) {
    const c = await b.newContext({ viewport: { width: w, height: 800 }, colorScheme: 'light', serviceWorkers: 'block' }); const p = await c.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
    for (const [u, active] of PAGES) {
      await p.goto('http://localhost:8899/' + u, { waitUntil: 'networkidle' }); await wait(200);
      const r = await p.evaluate(() => { const h = document.querySelector('#sitehead'), bc = document.querySelector('.bc'), nav = h.querySelector('.sh-nav'), nb = nav.getBoundingClientRect(); return { y: Math.round(h.getBoundingClientRect().height), bcBelow: bc ? bc.getBoundingClientRect().top >= h.getBoundingClientRect().bottom - 1 : true, cur: nav.querySelector('[aria-current]')?.textContent, links: [...h.querySelectorAll('a')].map(a => a.getAttribute('href')), ov: document.documentElement.scrollWidth > innerWidth, navFixed: getComputedStyle(nav).position === 'fixed', navBottom: Math.round(innerHeight - nb.bottom), tap: [...h.querySelectorAll('a,button')].every(e => { const x = e.getBoundingClientRect(); return x.height >= 43; }) }; });
      ok(r.cur === active && r.bcBelow && !r.ov && r.tap, `[${label}] ${u}: header ok (active "${r.cur}", no overflow, 44px targets, breadcrumb below)`);
      if (w <= 640) ok(r.navFixed && r.navBottom <= 1, `[${label}] ${u}: sections bar is fixed at the bottom`); else ok(!r.navFixed, `[${label}] ${u}: sections inline in header on desktop`);
    }
    if (label === 'w360') {
      await p.goto('http://localhost:8899/feel/sad/', { waitUntil: 'networkidle' });
      const hrefs = await p.evaluate(() => [...document.querySelectorAll('#sitehead a')].map(a => a.href));
      ok(hrefs[0] === 'http://localhost:8899/' && hrefs.includes('http://localhost:8899/feel/') && hrefs.includes('http://localhost:8899/#names') && hrefs.includes('http://localhost:8899/en/'), 'links resolve from /feel/sad/: home, #names, feel/, en/');
      await p.goto('http://localhost:8899/n/rahman/', { waitUntil: 'networkidle' });
      const h2 = await p.evaluate(() => [...document.querySelectorAll('#sitehead a')].map(a => a.href));
      ok(h2[0] === 'http://localhost:8899/' && h2.includes('http://localhost:8899/feel/'), 'links resolve from /n/rahman/');
      const before = await p.evaluate(() => getComputedStyle(document.body).backgroundColor);
      await p.click('#sh-theme'); await wait(150);
      const after = await p.evaluate(() => ({ bg: getComputedStyle(document.body).backgroundColor, t: document.documentElement.dataset.theme, stored: localStorage.getItem('theme') }));
      ok(after.t === 'dark' && after.bg !== before && after.stored === '"dark"', `theme button switches to dark and stores "dark" (${before} → ${after.bg})`);
      await p.goto('http://localhost:8899/feel/anxious/', { waitUntil: 'networkidle' });
      ok(await p.evaluate(() => document.documentElement.dataset.theme === 'dark'), 'dark choice persists on another page (shared with the app)');
      await p.click('#sh-theme'); ok(await p.evaluate(() => document.documentElement.dataset.theme === 'light' && getComputedStyle(document.body).backgroundColor !== 'rgb(14, 19, 36)'), 'toggle back to light');
    }
    ok(errs.length === 0, `[${label}] no JS errors ${JSON.stringify(errs)}`);
    await c.close();
  }
  await b.close(); server.close(); console.log(fails ? `\n${fails} FAILED` : '\nALL PASSED'); process.exit(fails ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
