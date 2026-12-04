// صور المشاعر. node deploy/tests/feelimg.test.js <نسخة-مبنية بـ FEELIMG=1>
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const ROOT = path.resolve(process.argv[2]);
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'application/javascript', '.json': 'application/json', '.css': 'text/css', '.woff2': 'font/woff2', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.mp4': 'video/mp4', '.webmanifest': 'application/manifest+json' };
const server = http.createServer((req, res) => {
  let p = decodeURIComponent(new URL(req.url, 'http://x').pathname); if (p.endsWith('/')) p += 'index.html';
  const f = path.join(ROOT, p);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); res.end('nf'); return; }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); res.end(fs.readFileSync(f));
});
let fails = 0; const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };
const WITH = ['tired', 'wronged', 'angry', 'guilty', 'lonely', 'anxious', 'sad', 'weak', 'rizq'], WITHOUT = ['confused', 'grateful', 'worried', 'afraid'];
(async () => {
  await new Promise(r => server.listen(8897, r));
  const b = await chromium.launch();
  for (const [label, w] of [['w240', 240], ['w360', 360], ['w1280', 1280]]) {
    const c = await b.newContext({ viewport: { width: w, height: 800 }, serviceWorkers: 'block' }); const p = await c.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
    const bad = []; p.on('response', r => { if (r.status() >= 400 && !r.url().includes('/backend/')) bad.push(r.url()); });
    for (const id of WITH.concat(WITHOUT)) {
      await p.goto('http://localhost:8897/#feel-' + id, { waitUntil: 'networkidle' }); await p.waitForTimeout(250);
      const r = await p.evaluate(() => { const i = document.querySelector('#v-feel .fimg'); return { has: !!i, loaded: !!i && i.complete && i.naturalWidth > 0, alt: i ? i.alt : '', ov: document.documentElement.scrollWidth > innerWidth, h: i ? Math.round(i.getBoundingClientRect().height) : 0 }; });
      if (WITH.includes(id)) ok(r.has && r.loaded && r.alt.length > 5 && !r.ov, `[${label}] #feel-${id}: banner loaded with alt, no overflow (${r.h}px)`);
      else ok(!r.has && !r.ov, `[${label}] #feel-${id}: no image, page unchanged`);
    }
    if (label === 'w360') {
      for (const id of WITH) { await p.goto('http://localhost:8897/feel/' + id + '/', { waitUntil: 'networkidle' }); const r = await p.evaluate(() => { const i = document.querySelector('.fimgfig img'); return { loaded: !!i && i.complete && i.naturalWidth > 0, ov: document.documentElement.scrollWidth > innerWidth, after: document.querySelector('header.hero').nextElementSibling.className }; }); ok(r.loaded && !r.ov && r.after === 'fimgfig', `static /feel/${id}/: figure after header, image loaded`); }
      await p.goto('http://localhost:8897/feel/confused/', { waitUntil: 'networkidle' }); ok(await p.locator('.fimgfig').count() === 0, 'static /feel/confused/: no figure');
    }
    ok(bad.length === 0 && errs.length === 0, `[${label}] no JS errors / 404s ${JSON.stringify(errs.concat(bad)).slice(0, 200)}`);
    await c.close();
  }
  await b.close(); server.close(); console.log(fails ? `\n${fails} FAILED` : '\nALL PASSED'); process.exit(fails ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
