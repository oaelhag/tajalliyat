import pathlib
ROOT = pathlib.Path(__file__).parent; OUT = ROOT / 'icons'; OUT.mkdir(exist_ok=True)
# مجموعة أيقونات خطّية 24×24، سُمك 1.6، أطراف مستديرة. كل أيقونة = مسارات فقط.
I = {
 'name-star':   '<path d="M12 2.5l2.7 5.3 5.8.8-4.2 4.1 1 5.8L12 15.7l-5.3 2.8 1-5.8-4.2-4.1 5.8-.8z"/>',
 'khatam':      '<rect x="5" y="5" width="14" height="14"/><rect x="5" y="5" width="14" height="14" transform="rotate(45 12 12)"/><circle cx="12" cy="12" r="2" fill="currentColor" stroke="none"/>',
 'groups':      '<circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.4"/><path d="M3 20c0-3.5 2.7-6 6-6s6 2.5 6 6M15 14.5c3 0 6 1.8 6 5.5"/>',
 'heart':       '<path d="M12 20s-7-4.4-7-10a4 4 0 017-2.6A4 4 0 0119 10c0 5.6-7 10-7 10z"/>',
 'path':        '<path d="M5 20c0-6 6-5 7-9s-2-6 2-7M5 20h0"/><circle cx="5" cy="20" r="1.3"/><circle cx="16" cy="4" r="1.3"/>',
 'journal':     '<path d="M6 3.5h11a1.5 1.5 0 011.5 1.5v14A1.5 1.5 0 0117 20.5H6z"/><path d="M6 3.5v17M10 8h5M10 12h5"/>',
 'book':        '<path d="M3.5 5.5C6.5 4 9.5 4.5 12 6c2.5-1.5 5.5-2 8.5-.5V19c-3-1.5-6-1-8.5.5-2.5-1.5-5.5-2-8.5-.5z"/><path d="M12 6v13.5"/>',
 'video':       '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M10 9.5v5l4.5-2.5z"/>',
 'print':       '<path d="M7 9V3.5h10V9"/><rect x="4" y="9" width="16" height="8" rx="2"/><path d="M7 14h10v6.5H7z"/>',
 'share':       '<circle cx="6" cy="12" r="2.4"/><circle cx="17.5" cy="6" r="2.4"/><circle cx="17.5" cy="18" r="2.4"/><path d="M8.2 10.8l7.1-3.6M8.2 13.2l7.1 3.6"/>',
 'search':      '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
 'moon':        '<path d="M20 14.5A8 8 0 019.5 4a8 8 0 1010.5 10.5z"/>',
 'sun':         '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/>',
 'install':     '<rect x="6" y="2.5" width="12" height="19" rx="2.5"/><path d="M12 8v6m0 0l-2.5-2.5M12 14l2.5-2.5"/>',
 'mail':        '<rect x="3" y="5.5" width="18" height="13" rx="2.5"/><path d="M3.5 7l8.5 6 8.5-6"/>',
 'check':       '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l2.7 2.7L16 9.5"/>',
 'dua':         '<path d="M12 21c-4-2-7-5-7-9 0-2 1-3.5 3-4l4-1.5 4 1.5c2 .5 3 2 3 4 0 4-3 7-7 9z"/><path d="M12 6.5V3"/>',
 'ayah':        '<path d="M4 8c0-2.5 3-4 8-4s8 1.5 8 4-3 4-8 4-8-1.5-8-4z"/><path d="M4 12c0 2.5 3 4 8 4s8-1.5 8-4"/><path d="M4 16c0 2.5 3 4 8 4s8-1.5 8-4"/>',
 'task':        '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M8 12.5l2.7 2.7L16 9.5"/>',
 'question':    '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.6 2.6 0 015 .8c0 1.8-2.5 2.2-2.5 3.7M12 17h.01"/>',
 'globe-ar-en': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
 'bell-off':    '<path d="M6 17h12l-1.5-2.5V10a4.5 4.5 0 00-9 0v4.5z"/><path d="M10 20a2 2 0 004 0M4 4l16 16"/>',
 'offline':     '<path d="M3 9a14 14 0 0118 0M6 12.5a9.5 9.5 0 0112 0M9 16a5 5 0 016 0"/><circle cx="12" cy="19" r="1" fill="currentColor" stroke="none"/>',
 'copy':        '<rect x="8.5" y="8.5" width="12" height="12" rx="2.5"/><path d="M15.5 8.5V6A2.5 2.5 0 0013 3.5H6A2.5 2.5 0 003.5 6v7A2.5 2.5 0 006 15.5h2.5"/>',
 'whatsapp':    '<path d="M3.5 20.5l1.4-4.6A8.6 8.6 0 1112 20.6a8.5 8.5 0 01-4-.99z"/><path d="M9.2 8.6c-.2 1.6 1 3.6 2.6 4.8s3 1.5 4 .9l.5-1.2-1.8-.9-.8.7a3.6 3.6 0 01-1.9-1.8l.6-.8-.8-1.7z"/>',
 'card':        '<rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><circle cx="9" cy="10" r="1.6"/><path d="M4 17l5-4.5 3.5 3 3-2.5L20 16"/>',
 'download':    '<path d="M12 3.5v11m0 0l-4-4m4 4l4-4"/><path d="M5 19.5h14"/>',
 'lamp':        '<path d="M9 18h6M10 21h4M12 3a6 6 0 00-3.5 10.9c.6.5 1 1.1 1 1.9V16h5v-.2c0-.8.4-1.4 1-1.9A6 6 0 0012 3z"/>',
}
sprite = ['<svg xmlns="http://www.w3.org/2000/svg" style="display:none">']
for n, body in I.items():
    inner = body
    (OUT / f'{n}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="{n}">{inner}</svg>\n', encoding='utf-8')
    sprite.append(f'<symbol id="i-{n}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{inner}</symbol>')
sprite.append('</svg>\n')
(OUT / 'sprite.svg').write_text('\n'.join(sprite), encoding='utf-8')
print(len(I), 'icons')
