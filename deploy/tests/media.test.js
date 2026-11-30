// مشاركة الفيديوهات + اسم الموقع على بطاقة المشاركة المرسومة. node deploy/tests/media.test.js <نسخة-مبنية>
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const ROOT = path.resolve(process.argv[2]);
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'application/javascript', '.json': 'application/json', '.css': 'text/css', '.woff2': 'font/woff2', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.mp4': 'video/mp4', '.webmanifest': 'application/manifest+json' };
const server = http.createServer((req, res) => {
  let p = decodeURIComponent(new URL(req.url, 'http://x').pathname); if (p.endsWith('/')) p += 'index.html';
  const f = path.join(ROOT, p);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); res.end('nf'); return; }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); res.end(fs.readFileSync(f));
});
let fails = 0; const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };
(async () => {
  await new Promise(r => server.listen(8895, r));
  const b = await chromium.launch();
  for (const [label, w] of [['w240', 240], ['w360', 360], ['w1280', 1280]]) {
    const c = await b.newContext({ viewport: { width: w, height: 800 }, serviceWorkers: 'block' }); const p = await c.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.goto('http://localhost:8895/#videos', { waitUntil: 'networkidle' }); await p.waitForTimeout(400);
    const vids = await p.locator('#v-videos figure').count();
    ok(vids >= 8 && await p.locator('#v-videos figure .vshare').count() === vids, `[${label}] every video in the list has a share button (${vids})`);
    const btn = p.locator('#v-videos .vshare .shbtn').first(); await btn.scrollIntoViewIfNeeded();
    const bb = await btn.boundingBox(); ok(bb.width >= 40 && bb.height >= 40, `[${label}] share button touch-sized`);
    await btn.click(); await p.waitForTimeout(200);
    const items = await p.evaluate(() => [...document.querySelector('.shwrap.open .shmenu').children].map(x => ({ t: x.innerText.trim(), icon: !!x.querySelector('svg'), href: x.getAttribute('href') })));
    ok(items.length === 3 && items.every(i => i.icon) && items.map(i => i.t).join('|') === 'نسخ الرابط|واتساب|تنزيل الفيديو', `[${label}] menu: copy link / WhatsApp / download, each with an icon`);
    ok(/^https:\/\/wa\.me\/\?text=/.test(items[1].href) && decodeURIComponent(items[1].href).includes('تجليات الأسماء') && decodeURIComponent(items[1].href).includes('/n/'), `[${label}] WhatsApp text carries the site name and the Name page link`);
    ok(/^videos\/\w+\.mp4$/.test(items[2].href), `[${label}] download link points to the mp4`);
    ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `[${label}] no horizontal overflow`);
    await p.goto('http://localhost:8895/#name-rahman', { waitUntil: 'networkidle' }); await p.waitForTimeout(400);
    ok(await p.locator('#v-name .vshare').count() === 1, `[${label}] Name page with a video also has the share button`);
    if (label === 'w360') {                                   // البطاقة المرسومة
      await p.goto('http://localhost:8895/', { waitUntil: 'networkidle' }); await p.waitForTimeout(400);
      await p.locator('#v-today .shbtn').first().click(); await p.locator('.shwrap.open .shmenu button').nth(1).click();
      await p.waitForSelector('.modal img'); ok((await p.locator('.modal img').getAttribute('src')).startsWith('data:image/png'), `[${label}] share card is generated`);
    }
    ok(errs.length === 0, `[${label}] no JS errors ${JSON.stringify(errs)}`);
    await c.close();
  }
  await b.close(); server.close();
  console.log(fails ? `\n${fails} FAILED` : '\nALL PASSED'); process.exit(fails ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
