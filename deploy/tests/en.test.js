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
const posts = []; let mode = 'ok';
const mk = (root, port) => new Promise(r => { const s = http.createServer((req, res) => {
  let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  if (p.startsWith('/backend/')) { let b = ''; req.on('data', c => b += c); req.on('end', () => { posts.push(req.method + ' ' + p + ' ' + b.length); const code = mode === 'ok' ? 200 : +mode; res.writeHead(code, { 'Content-Type': 'application/json' }); res.end(code === 200 ? '{"ok":true}' : '{"ok":false}'); }); return; }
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
  // ── البناء العادي: ينشر فقط إن كانت كل الوحدات معتمدة
  const allOk = Object.entries(U).filter(([k]) => !k.startsWith('bar_')).every(([, u]) => u.status === 'approved'), barOk = U.bar_text.status === 'approved' && U.bar_button.status === 'approved';
  const plainHome = fs.readFileSync(path.join(PLAIN, 'index.html'), 'utf8'), smap = fs.readFileSync(path.join(PLAIN, 'sitemap.xml'), 'utf8');
  ok(fs.existsSync(path.join(PLAIN, 'en', 'index.html')) === allOk, `default build: /en/ exists only when all units are approved (approved=${allOk})`);
  ok(plainHome.includes('hreflang="en"') === allOk && smap.includes('<loc>https://tajalliyat.com/en/</loc>') === allOk, 'default build: Arabic home link/hreflang and sitemap entry follow the same rule');
  if (allOk) {
    const pub = fs.readFileSync(path.join(PLAIN, 'en', 'index.html'), 'utf8');
    ok(!pub.includes('name="robots"') && !pub.includes('class="draft"'), 'published page: indexable, no DRAFT banner');
    ok(pub.includes('rel="canonical" href="https://tajalliyat.com/en/"') && !/\{\w+\}/.test(pub.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, '')), 'published page: canonical set, no unfilled {placeholders}');
  }
  // ── الشريط اللطيف لمن متصفحه إنجليزي (يظهر إن اعتُمد نصه، وفي المعاينة)
  for (const [port, label, expectBar] of [[8801, 'preview', true], [8802, 'default build', barOk]]) {
    const mkctx = loc => browser.newContext({ locale: loc, viewport: { width: 360, height: 740 }, serviceWorkers: 'block' });
    let c = await mkctx('en-US'), pg = await c.newPage(); await pg.goto(`http://localhost:${port}/`, { waitUntil: 'networkidle' }); await wait(300);
    ok(await pg.locator('.enbar').count() === (expectBar ? 1 : 0), `[bar ${label}] English browser: bar ${expectBar ? 'shown' : 'not shown (text not approved)'}`);
    if (expectBar) {
      const bb = await pg.locator('.enbar a').boundingBox();
      ok((await pg.locator('.enbar span').innerText()) === U.bar_text.en && (await pg.locator('.enbar a').innerText()) === U.bar_button.en && bb.height >= 44, `[bar ${label}] texts from unit file, button touch-sized`);
      await pg.screenshot({ path: `${SHOTS}/bar-${label.replace(' ', '-')}.png` });
      await pg.click('.enbar button'); ok(await pg.locator('.enbar').count() === 0, `[bar ${label}] close button hides it`);
      await pg.reload({ waitUntil: 'networkidle' }); await wait(200);
      ok(await pg.locator('.enbar').count() === 0, `[bar ${label}] stays closed after reload`);
      await c.clearCookies(); await pg.evaluate(() => localStorage.clear()); await pg.reload({ waitUntil: 'networkidle' }); await wait(200);
      await pg.click('.enbar a'); await pg.waitForLoadState('networkidle');
      ok(new URL(pg.url()).pathname === '/en/', `[bar ${label}] button opens /en/`);
      await pg.goto(`http://localhost:${port}/#names`, { waitUntil: 'networkidle' }); await wait(200);
    }
    await c.close();
    c = await mkctx('ar-EG'); pg = await c.newPage(); await pg.goto(`http://localhost:${port}/`, { waitUntil: 'networkidle' }); await wait(300);
    ok(await pg.locator('.enbar').count() === 0, `[bar ${label}] Arabic browser: no bar`);
    await c.close();
  }
  // ── المعاينة
  for (const [label, vp] of [['w240', { width: 240, height: 432 }], ['w360', { width: 360, height: 740 }], ['w1280', { width: 1280, height: 800 }]]) {
    const ctx = await browser.newContext({ viewport: vp, serviceWorkers: 'block' }); const page = await ctx.newPage(); const errs = []; page.on('pageerror', e => errs.push(e.message));
    await page.goto('http://localhost:8801/en/', { waitUntil: 'networkidle' }); await wait(300);
    const d = await page.evaluate(() => ({ lang: document.documentElement.lang, dir: document.documentElement.dir, title: document.title, h1: document.querySelector('h1').textContent, card: document.querySelector('blockquote').textContent, here: document.querySelectorAll('.grid .card').length, steps: [...document.querySelectorAll('.steps li b')].map(l => l.textContent), robots: document.querySelector('meta[name=robots]')?.content, alts: [...document.querySelectorAll('link[rel=alternate]')].map(l => l.hreflang + '=' + l.href), overflow: document.documentElement.scrollWidth > innerWidth, banner: !!document.querySelector('.draft'), btn: document.querySelector('.btn').getBoundingClientRect(), langBtn: document.querySelector('.lang').getBoundingClientRect(), nonLatin: [...document.body.innerText.matchAll(/[؀-ۿ]+/g)].map(m => m[0]), fonts: [document.fonts.check('600 24px Cormorant'), document.fonts.check('400 16px Inter'), document.fonts.check('700 40px "Reem Kufi"')], h1font: getComputedStyle(document.querySelector('h1')).fontFamily, bodyfont: getComputedStyle(document.body).fontFamily, formH: document.querySelector('#nf button').getBoundingClientRect().height, inpH: document.querySelector('#em').getBoundingClientRect().height }));
    ok(d.lang === 'en' && d.dir === 'ltr', `[${label}] lang=en dir=ltr`);
    ok(d.title === U.meta_title.en && d.h1 === 'Tajalliyat', `[${label}] title and h1`);
    ok(d.card === T.en, `[${label}] approved definition shown word for word (from site_texts.json)`);
    ok(d.here === 7 && d.steps.length === 4 && d.steps.every((t, i) => t === U['coming_' + (i + 1) + '_title'].en), `[${label}] 7 "today" cards and 4 "coming" steps match the unit files`);
    ok(d.fonts.every(Boolean) && d.h1font.startsWith('Cormorant') && d.bodyfont.startsWith('Inter'), `[${label}] web fonts load (Cormorant / Inter / Reem Kufi)`);
    ok(d.formH >= 44 && d.inpH >= 44, `[${label}] form controls touch-sized`);
    ok(d.robots === 'noindex,nofollow' && d.banner, `[${label}] preview is noindex and shows the DRAFT banner`);
    ok(d.alts.includes('ar=http://localhost:8801/') === false && d.alts.some(a => a.startsWith('ar=')) && d.alts.some(a => a.startsWith('en=')) && d.alts.some(a => a.startsWith('x-default=')), `[${label}] hreflang en / ar / x-default present`);
    ok(!d.overflow, `[${label}] no horizontal overflow`);
    ok(d.btn.height >= 44 && d.langBtn.height >= 44 && d.langBtn.width >= 44, `[${label}] buttons are touch-sized (${Math.round(d.btn.height)}px / ${Math.round(d.langBtn.height)}px)`);
    ok(d.nonLatin.every(w => ['تجليات', 'الأسماء', 'العربية'].includes(w)), `[${label}] only the brand and the language link are in Arabic`);
    await page.screenshot({ path: `${SHOTS}/${label}-en-home.png`, fullPage: label === 'w1280' });
    if (label === 'w360') {
      const em = page.locator('#em'), msg = page.locator('#nm'); posts.length = 0;
      await em.fill('bad'); await page.click('#nf button'); await wait(200);
      ok((await msg.innerText()) === U.form_invalid.en && posts.length === 0, `[${label}] invalid email: message shown, nothing sent`);
      await em.fill('a@b.co'); await page.click('#nf button'); await wait(500);
      ok((await msg.innerText()) === U.form_ok.en && posts.length === 1 && posts[0].startsWith('POST /backend/api/subscribe.php'), `[${label}] valid email: posted to subscribe.php, confirmation message`);
      mode = '429'; await em.fill('a@b.co'); await page.click('#nf button'); await wait(500);
      ok((await msg.innerText()) === U.form_limit.en, `[${label}] 429 shows the rate-limit message`);
      mode = '500'; await page.click('#nf button'); await wait(500);
      ok((await msg.innerText()) === U.form_error.en, `[${label}] server error shows the error message`); mode = 'ok';
      await page.screenshot({ path: `${SHOTS}/${label}-en-full.png`, fullPage: true });
      await page.click('.lang'); await page.waitForLoadState('networkidle'); await wait(300);
      ok(new URL(page.url()).pathname === '/' && (await page.locator('html').getAttribute('dir')) === 'rtl', `[${label}] "العربية" link opens the Arabic home`);
      const sw = page.locator('.lang-switch');
      ok(await sw.count() === 1 && (await sw.getAttribute('href')) === '/en/', `[${label}] Arabic home (preview) has the "English" link`);
      const altEn = await page.evaluate(() => [...document.querySelectorAll('link[rel=alternate]')].map(l => l.hreflang));
      ok(altEn.includes('en') && altEn.includes('ar') && altEn.includes('x-default'), `[${label}] Arabic home has hreflang alternates`);
      const top = page.locator('.top .lang-top'), tb = await top.boundingBox();
      ok(await top.count() === 1 && await top.isVisible() && tb.height >= 44 && tb.width >= 44 && await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `[${label}] Arabic home: visible "English" button in the top bar, touch-sized, no overflow`);
      await page.evaluate(() => scrollTo(0, 0)); await top.click(); await page.waitForLoadState('networkidle');
      ok(new URL(page.url()).pathname === '/en/', `[${label}] top-bar "English" button opens /en/`);
      await page.goBack(); await page.waitForLoadState('networkidle');
      await sw.scrollIntoViewIfNeeded(); await sw.click(); await page.waitForLoadState('networkidle');
      ok(new URL(page.url()).pathname === '/en/', `[${label}] "English" link opens /en/`);
    }
    ok(errs.length === 0, `[${label}] no JS errors ${JSON.stringify(errs)}`);
    await ctx.close();
  }
  await browser.close(); s1.close(); s2.close();
  console.log(fails ? `\n${fails} FAILED` : '\nALL PASSED'); process.exit(fails ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
