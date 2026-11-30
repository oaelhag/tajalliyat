// يولّد صور PNG للشعار والتواصل والبريد من ملفات SVG. node brand/render.js
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const R = __dirname, rd = f => fs.readFileSync(path.join(R, f), 'utf8');
const dataUri = f => 'data:image/svg+xml;base64,' + Buffer.from(rd(f)).toString('base64');
const bg = dataUri('patterns/radiance-bg.svg');
const fontCss = ['reem-kufi-arabic-700-normal', 'ibm-plex-sans-arabic-arabic-500-normal'].map((n, i) => `@font-face{font-family:${i ? '"IBM Plex Sans Arabic"' : '"Reem Kufi"'};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(R, '..', 'assets/fonts', n + '.woff2')).toString('base64')}) format("woff2");font-weight:${i ? 500 : 700}}`).join('')
  + ['cormorant-garamond-latin-600-italic', 'inter-latin-500-normal'].map((n, i) => `@font-face{font-family:${i ? 'Inter' : 'Cormorant'};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(R, '..', 'deploy/fonts/en', n + '.woff2')).toString('base64')}) format("woff2");font-weight:${i ? 500 : 600};font-style:${i ? 'normal' : 'italic'}}`).join('');
const page = (w, h, body, extra = '') => `<!doctype html><meta charset=utf-8><style>${fontCss}*{box-sizing:border-box;margin:0}body{width:${w}px;height:${h}px;overflow:hidden;background:#0E1324 url(${bg}) center/cover;color:#F8F4EA;display:grid;place-items:center;text-align:center}${extra}</style>${body}`;
const jobs = {
  'social/og-en.png': [1200, 630, `<div><img src="${dataUri('logo/tajalliyat-stacked-on-dark.svg')}" width=620><p style="font:italic 600 34px Cormorant;color:#F1D79B;margin-top:18px">Noticing the signs of Allah’s Beautiful Names in everyday life</p></div>`],
  'social/og-ar.png': [1200, 630, `<div dir=rtl><img src="${dataUri('logo/tajalliyat-stacked-on-dark.svg')}" width=620><p style="font:500 32px 'IBM Plex Sans Arabic';color:#F1D79B;margin-top:22px">نلاحظ آثار أسماء الله الحسنى في تفاصيل أيامنا</p></div>`],
  'social/avatar-1080.png': [1080, 1080, `<img src="${dataUri('logo/tajalliyat-mark-on-dark.svg')}" width=520>`],
  'social/banner-1500x500.png': [1500, 500, `<img src="${dataUri('logo/tajalliyat-stacked-on-dark.svg')}" width=520>`],
  'email/header-en.png': [1200, 360, `<img src="${dataUri('logo/tajalliyat-en-on-dark.svg')}" width=640>`],
  'email/header-ar.png': [1200, 360, `<img src="${dataUri('logo/tajalliyat-ar-on-dark.svg')}" width=600>`],
  'logo/png/mark-gold-512.png': [512, 512, `<img src="${dataUri('logo/tajalliyat-mark-on-dark.svg')}" width=340>`, 'body{background:transparent}'],
  'appicons/icon-512.png': [512, 512, `<img src="${dataUri('logo/app-icon.svg')}" width=512>`, 'body{background:transparent}'],
  'appicons/icon-192.png': [192, 192, `<img src="${dataUri('logo/app-icon.svg')}" width=192>`, 'body{background:transparent}'],
  'appicons/favicon-48.png': [48, 48, `<img src="${dataUri('logo/app-icon.svg')}" width=48>`, 'body{background:transparent}'],
  'appicons/icon-maskable-512.png': [512, 512, `<img src="${dataUri('logo/app-icon-maskable.svg')}" width=512>`],
  'appicons/icon-maskable-192.png': [192, 192, `<img src="${dataUri('logo/app-icon-maskable.svg')}" width=192>`],
  'appicons/apple-touch-icon.png': [180, 180, `<img src="${dataUri('logo/app-icon-maskable.svg')}" width=180>`],
  'watermark/wm-video.png': [1080, 140, `<img src="${dataUri('logo/tajalliyat-ar-on-dark.svg')}" width=400>`, 'body{background:transparent}'],
  'logo/png/app-icon-512.png': [512, 512, `<img src="${dataUri('logo/app-icon.svg')}" width=512>`, 'body{background:transparent}'],
};
(async () => {
  const b = await chromium.launch();
  for (const [out, [w, h, body, extra]] of Object.entries(jobs)) {
    fs.mkdirSync(path.dirname(path.join(R, out)), { recursive: true });
    const p = await b.newPage({ viewport: { width: w, height: h } });
    await p.setContent(page(w, h, body, extra || ''), { waitUntil: 'load' }); await p.waitForTimeout(200);
    await p.screenshot({ path: path.join(R, out), omitBackground: (extra || '').includes('transparent') });
    await p.close(); console.log('ok', out);
  }
  await b.close();
})();
