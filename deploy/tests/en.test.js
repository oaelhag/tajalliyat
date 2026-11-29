// الصفحة الإنجليزية الأولى (نسخة معاينة) + أن البناء العادي لا ينشر المسودات.
// node deploy/tests/en.test.js <نسخة-معاينة> <نسخة-عادية> [مجلد-اللقطات]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const PREV = path.resolve(process.argv[2]), PLAIN = path.resolve(process.argv[3]);
const SHOTS = process.argv[4] || '/tmp/claude-0/en-shots';
fs.mkdirSync(SHOTS, { recursive: true });
const T = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'content', 'site_texts.json'), 'utf8')).about_tajalliyat;
const U = JSON.parse(fs.readFileSync(path.join(__dirname, '..', '..', 'translation', 'en', 'site', 'home.json'), 'utf8')).units;
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'application/javascript', '.json': 'application/json', '.css': 'text/css', '.woff2': 'font/woff2', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.xml': 'application/xml', '.txt': 'text/plain', '.webmanifest': 'application/manifest+json' };
const mk = (root, port) => new Promise(r => { const s = http.createServer((req, res) => {
  let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  if (p.startsWith('/backend/')) { res.writeHead(200, { 'Content-Type': 'application/json' }); res.end('{"ok":true}'); return; }
  if (p.endsWith('/')) p += 'index.html';
  const f = path.join(root, p);
  if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); res.end('nf'); return; }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'no-cache' }); res.end(fs.readFileSync(f));
}).listen(port, () => r(s)); });
let fails = 0; const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };
const wait = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const s1 = await mk(PREV, 8801), s2 = await mk(PLAIN, 8802);
  const browser = await chromium.launch();
  // ── البناء العادي: لا نشر للمسودات
  ok(!fs.existsSync(path.join(PLAIN, 'en')), 'default build: no /en/ folder while units are drafts');
  const plainHome = fs.readFileSync(path.join(PLAIN, 'index.html'), 'utf8');
  ok(!plainHome.includes('hreflang="en"') && !plainHome.includes('lang-switch'), 'default build: Arabic home has no English link or hreflang');
  ok(!fs.readFileSync(path.join(PLAIN, 'sitemap.xml'), 'utf8').includes('/en/'), 'default build: sitemap has no /en/ URL');
  // ── المعاينة
  for (const [label, vp] of [['w240', { width: 240, height: 432 }], ['w360', { width: 360, height: 740 }], ['w1280', { width: 1280, height: 800 }]]) {
    const ctx = await browser.newContext({ viewport: vp, serviceWorkers: 'block' }); const page = await ctx.newPage(); const errs = []; page.on('pageerror', e => errs.push(e.message));
    await page.goto('http://localhost:8801/en/', { waitUntil: 'networkidle' }); await wait(300);
    const d = await page.evaluate(() => ({ lang: document.documentElement.lang, dir: document.documentElement.dir, title: document.title, h1: document.querySelector('h1').textContent, card: document.querySelector('.card p').textContent, items: [...document.querySelectorAll('main li')].map(l => l.textContent), robots: document.querySelector('meta[name=robots]')?.content, alts: [...document.querySelectorAll('link[rel=alternate]')].map(l => l.hreflang + '=' + l.href), overflow: document.documentElement.scrollWidth > innerWidth, banner: !!document.querySelector('.draft'), btn: document.querySelector('.btn').getBoundingClientRect(), langBtn: document.querySelector('.lang').getBoundingClientRect(), nonLatin: [...document.body.innerText.matchAll(/[؀-ۿ]+/g)].map(m => m[0]) }));
    ok(d.lang === 'en' && d.dir === 'ltr', `[${label}] lang=en dir=ltr`);
    ok(d.title === U.meta_title.en && d.h1 === 'Tajalliyat', `[${label}] title and h1`);
    ok(d.card === T.en, `[${label}] approved definition shown word for word (from site_texts.json)`);
    ok(d.items.length === 7 && d.items.every((t, i) => t === U['finds_' + (i + 1)].en), `[${label}] seven "what you will find" items match the unit files`);
    ok(d.robots === 'noindex,nofollow' && d.banner, `[${label}] preview is noindex and shows the DRAFT banner`);
    ok(d.alts.includes('ar=http://localhost:8801/') === false && d.alts.some(a => a.startsWith('ar=')) && d.alts.some(a => a.startsWith('en=')) && d.alts.some(a => a.startsWith('x-default=')), `[${label}] hreflang en / ar / x-default present`);
    ok(!d.overflow, `[${label}] no horizontal overflow`);
    ok(d.btn.height >= 44 && d.langBtn.height >= 44 && d.langBtn.width >= 44, `[${label}] buttons are touch-sized (${Math.round(d.btn.height)}px / ${Math.round(d.langBtn.height)}px)`);
    ok(d.nonLatin.every(w => ['تجليات', 'الأسماء', 'العربية'].includes(w)), `[${label}] only the brand and the language link are in Arabic`);
    await page.screenshot({ path: `${SHOTS}/${label}-en-home.png`, fullPage: label === 'w1280' });
    if (label === 'w360') {
      await page.screenshot({ path: `${SHOTS}/${label}-en-full.png`, fullPage: true });
      await page.click('.lang'); await page.waitForLoadState('networkidle'); await wait(300);
      ok(new URL(page.url()).pathname === '/' && (await page.locator('html').getAttribute('dir')) === 'rtl', `[${label}] "العربية" link opens the Arabic home`);
      const sw = page.locator('.lang-switch');
      ok(await sw.count() === 1 && (await sw.getAttribute('href')) === '/en/', `[${label}] Arabic home (preview) has the "English" link`);
      const altEn = await page.evaluate(() => [...document.querySelectorAll('link[rel=alternate]')].map(l => l.hreflang));
      ok(altEn.includes('en') && altEn.includes('ar') && altEn.includes('x-default'), `[${label}] Arabic home has hreflang alternates`);
      await sw.scrollIntoViewIfNeeded(); await sw.click(); await page.waitForLoadState('networkidle');
      ok(new URL(page.url()).pathname === '/en/', `[${label}] "English" link opens /en/`);
    }
    ok(errs.length === 0, `[${label}] no JS errors ${JSON.stringify(errs)}`);
    await ctx.close();
  }
  await browser.close(); s1.close(); s2.close();
  console.log(fails ? `\n${fails} FAILED` : '\nALL PASSED'); process.exit(fails ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
