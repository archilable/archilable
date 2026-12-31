#!/usr/bin/env python3
"""아키레이블 사이트 빌더. 추가 설치 없이 python3 build.py 한 번이면 dist/ 에 국문·영문이 함께 나온다.
   글은 모두 data/site.json 에 있고, 한 문장마다 {"ko": …, "en": …} 가 나란히 있다.
   python3 build.py --preview 는 두 언어를 한 장에 담은 미리보기를 preview/ 에 만든다."""
import hashlib, json, re, shutil, sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
D = json.loads((ROOT / 'data/site.json').read_text('utf8'))
S = D['site']
LANGS = ('ko', 'en')
PATHS = {'ko': '/', 'en': '/en/'}
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/static/pretendard.min.css">'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Hahmlet:wght@300;400;500&display=swap">')
MARK = '<svg viewBox="0 0 3 4" aria-hidden="true"><path fill-rule="evenodd" d="M1 0h1l1 1v3H2V3H1v1H0V2l1-1zM1 1v1h1V1z"/></svg>'
# 내용이 바뀌면 주소도 바뀌어, 저장된 옛 디자인이 새 글과 섞여 보이지 않는다
VER = {f: hashlib.md5((ROOT / 'src' / f).read_bytes()).hexdigest()[:8] for f in ('styles.css', 'app.js')}
NEW = 'target="_blank" rel="noopener"'


def size(name):
    """JPEG/PNG 크기 읽기"""
    b = (ROOT / 'src/images' / name).read_bytes()
    if b[:4] == b'\x89PNG':
        return int.from_bytes(b[16:20], 'big'), int.from_bytes(b[20:24], 'big')
    i = 2
    while i < len(b):
        m, n = b[i + 1], int.from_bytes(b[i + 2:i + 4], 'big')
        if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
            return int.from_bytes(b[i + 7:i + 9], 'big'), int.from_bytes(b[i + 5:i + 7], 'big')
        i += 2 + n
    raise ValueError(name)


class Page:
    def __init__(self, lang, img):
        self.l, self.img, self.used = lang, img, []

    def t(self, v):
        return v if isinstance(v, str) else v[self.l]

    def pic(self, name, alt='', lazy=True, cls=''):
        w, h = size(name)
        self.used.append(name)
        return '<img src="%s%s" width="%d" height="%d" alt="%s"%s%s>' % (
            self.img, name, w, h, escape(alt, True), ' loading="lazy" decoding="async"' if lazy else '', ' class="%s"' % cls if cls else '')

    # ---- 홈
    def top(self):
        o = 'en' if self.l == 'ko' else 'ko'
        tag = {'ko': ('KO', '한국어'), 'en': ('EN', 'English')}
        def one(x):
            a, n = tag[x]
            if x == self.l:
                return '<span aria-current="true" lang="%s"><span aria-hidden="true">%s</span><span class="vh">%s</span></span>' % (x, a, n)
            return '<a href="%s" data-base="%s" data-lang="%s" hreflang="%s" lang="%s" aria-label="%s">%s</a>' % (PATHS[x], PATHS[x], x, x, x, n, a)
        items = [('ABOUT', '#about', ''), ('STAYS', '#stays', ''), ('PROJECTS', '#projects', ''), ('FOUNDER', '#founder-profile', ' data-open="alh-fp"'), ('CONTACT', '#contact', '')]
        nav = ''.join('<a href="%s"%s>%s</a>' % (h, d, n) for n, h, d in items)
        return ('<header id="topBar" class="alh-top"><div class="alh-top-in"><a class="alh-brand" href="#top" aria-label="ARCHILABLE"><span class="t">ARCHILABLE</span>%s</a>'
                '<div class="alh-right"><nav class="alh-lang" aria-label="%s">%s</nav><details class="alh-dd"><summary class="alh-burger" aria-label="%s"><span></span><span></span></summary><nav class="alh-menu">%s</nav></details></div></div></header>'
                ) % (MARK, self.t(D['ui']['lang']), one('ko') + one('en'), self.t(D['ui']['menu']), nav)

    def home(self):
        h, t = D['home'], self.t
        cards = ''.join('<a class="alh-card%s" href="#stay-%s" data-open="alh-st-%s"><div class="ph">%s</div><h3>%s</h3><span>%s</span></a>' % (
            ' wide' if i == len(D['stays']) - 1 else '', s['id'], s['id'], self.pic(s['card'], s['name']), s['name'], s['region']) for i, s in enumerate(D['stays']))
        proj = ''.join('<a href="%s" %s><div><h3>%s</h3><p>%s</p></div><i aria-hidden="true">↗</i>%s</a>' % (p['href'], NEW, t(p['name']), t(p['text']), '<div class="ph">%s</div>' % self.pic(p['photo'], t(p['alt'])) if p.get('photo') else '') for p in h['projects']['items'])
        tel = S['phone']['en'].replace(' ', '').replace('-', '')
        a, f, c = h['about'], h['founder'], h['contact']
        return ('<div id="top" class="alh-hero"><h1>%s<span class="vh">ARCHILABLE</span></h1><p>%s</p></div><div class="alh">'
                '<section id="about" class="alh-sec alh-about"><div class="alh-in"><div class="alh-label">%s</div><h2>%s</h2><p>%s</p><a class="alh-more" href="#about-philosophy" data-open="alh-ab">%s<span aria-hidden="true">↗</span></a></div></section>'
                '<section id="stays" class="alh-sec"><div class="alh-in"><div class="alh-label">%s</div><div class="alh-grid">%s</div></div></section>'
                '<section id="projects" class="alh-sec"><div class="alh-in"><div class="alh-label">%s</div><div class="alh-proj">%s</div></div></section>'
                '<section id="founder" class="alh-sec alh-founder"><div class="alh-in"><div class="alh-label">%s</div><h2>%s</h2><p>%s</p><a class="alh-more" href="#founder-profile" data-open="alh-fp">%s<span aria-hidden="true">+</span></a></div></section>'
                '<section id="contact" class="alh-sec alh-contact"><div class="alh-in"><div class="alh-label">%s</div><p><a class="alh-mail" href="mailto:%s">%s</a></p></div></section></div>'
                '<footer class="alh-foot"><div class="alh-in"><b>ARCHILABLE</b><div class="alh-foot-info"><i>%s</i><i class="pc">%s</i><a class="mo" href="mailto:%s">%s</a><i class="pc">%s</i><a class="mo" href="tel:%s">%s</a></div><small>%s</small></div></footer>'
                ) % (self.pic('logo.png', '', False), h['slogan'], a['label'], t(a['title']), a['text'], a['more'], h['staysLabel'], cards, h['projects']['label'], proj,
                     f['label'], t(f['title']), f['text'], f['more'], c['label'], S['email'], c['text'],
                     t(S['address']), S['email'], S['email'], S['email'], t(S['phone']), tel, t(S['phone']), h['copyright'])

    # ---- 패널
    def panel(self, id, name, body):
        return '<div id="%s" class="alh-fp" role="dialog" aria-modal="true" aria-hidden="true" aria-label="%s"><div class="alh-xw"><button type="button" class="alh-x" data-close aria-label="%s"></button></div><div class="alh-fpin">%s</div></div>' % (id, name, self.t(D['ui']['close']), body)

    def story(self):
        t, s, o, folded = self.t, D['story'], [], False
        o.append('<div id="alh-os"><h3 class="t">%s</h3>' % t(s['title']))
        for b in s['blocks']:
            k, x = b['type'], t(b['text'])
            if k == 'h':
                o.append('<h4>%s%s</h4>' % ('<span class="y">%s</span>' % t(b['year']) if 'year' in b else '', x))
            elif k == 'p':
                o.append('<p>%s</p>' % x)
            elif k == 'q':
                o.append('<blockquote>%s<cite>%s</cite></blockquote>' % (x, t(b['cite'])))
            elif k == 'fig':
                o.append('<figure>%s<figcaption>%s</figcaption></figure>' % (self.pic(b['img'], t(b['alt']), cls='g' if 'garage' in b['img'] else ''), x))
            elif k == 'more':
                o.append('<details><summary>%s</summary>' % x); folded = True
            elif k == 'last':
                o.append('<p class="last">%s</p>' % x)
        if t(s['note']):
            o.append('<p class="note">%s</p>' % t(s['note']))
        o.append('<button type="button" class="c">%s</button>%s</div>' % (t(s['fold']), '</details>' if folded else ''))
        return ''.join(o)

    def philosophy(self):
        p, t = D['philosophy'], self.t
        P = lambda a: ''.join('<p>%s</p>' % t(x) for x in a)
        stays = ''.join('<li><a class="alh-ab-go" href="#stay-%s" data-open="alh-st-%s"><span class="y">%s</span><span class="n">%s</span><i aria-hidden="true">→</i></a></li>' % (s['id'], s['id'], s['name'], s['region']) for s in D['stays'])
        sub = '<p class="alh-ab-sub">%s</p>' % t(p['sub']) if t(p['sub']) else ''
        return self.panel('alh-ab', 'OUR PHILOSOPHY',
            '<div class="k">%s</div><h2 class="alh-ab-en first">%s</h2>%s<hr>' % (p['k1'], p['title'], sub)
            + '<div class="k">%s</div><h3 class="alh-ab-lead">%s</h3>%s%s' % (p['k2'], t(p['storyLead']), P(p['storyText']), self.story())
            + '<div class="k k2">%s</div><div class="alh-ab-list">%s</div>' % (p['k3'], ''.join('<div class="alh-ab-item"><h4>%s</h4><p>%s</p></div>' % (w['name'], t(w['text'])) for w in p['what']))
            + '<div class="k k2">%s</div><h3 class="alh-ab-lead">%s</h3><p>%s</p><ul class="jr alh-ab-stays">%s</ul>' % (p['k4'], t(p['staysLead']), t(p['staysText']), stays)
            + '<div class="k k2">%s</div><h3 class="alh-ab-en">%s</h3>%s' % (p['k5'], p['visionTitle'], P(p['vision']))
            + '<div class="k k2">%s</div><h3 class="alh-ab-en">%s</h3>%s' % (p['k6'], p['manifestoTitle'], P(p['manifesto']))
            + '<div class="alh-ab-man"><div class="k">%s</div><p class="alh-ab-quote">%s</p></div>' % (p['brandLabel'], t(p['brand'])))

    def founder(self):
        f, t = D['founder'], self.t
        jr = ''.join('<li><span class="y">%s</span><div><b>%s</b><small>%s</small></div></li>' % (y, n, t(x)) for y, n, x in f['journey'])
        cn = ''.join('<a href="%s" %s>%s<i aria-hidden="true">↗</i></a>' % (h, NEW, n) for n, h in f['connect'])
        return self.panel('alh-fp', 'FOUNDER',
            '<div class="k">%s</div><h2 class="nm">%s</h2><div class="ko">%s</div><p class="role">%s</p>' % (f['label'], f['name'], t(f['sub']), f['role'])
            + '<div class="k k2">%s</div><ul class="jr">%s</ul>' % (f['journeyLabel'], jr)
            + '<div class="k k2">%s</div><h3 class="sf">%s</h3>%s<p class="sf q">%s</p>' % (f['aboutLabel'], t(f['lead']), ''.join('<p>%s</p>' % t(x) for x in f['text']), t(f['quote']))
            + '<div class="k k2">%s</div><div class="cn">%s</div>' % (f['connectLabel'], cn))

    def stay(self, i):
        t, A = self.t, D['stays']
        s, n = A[i], A[(i + 1) % len(A)]
        o = ['<div class="k">OUR STAYS — %02d</div><h2 class="alh-st-title">%s</h2><p class="alh-st-sub">%s</p><p class="alh-st-meta">%s</p><div class="alh-st-hero">%s</div>' % (i + 1, s['name'], s['sub'], t(s['meta']), self.pic(s['hero'], s['name']))]
        for j, c in enumerate(s['sections']):
            o.append('<div class="k%s">%s</div><h3 class="alh-ab-lead">%s</h3><p>%s</p>' % (' k2' if j else '', c['label'], t(c['lead']), t(c['text'])))
            if 'rooms' in c:
                o.append('<ul class="alh-st-rooms">%s</ul>' % ''.join('<li><b>%s</b><span>%s</span></li>' % (t(r['name']), t(r['text'])) for r in c['rooms']))
            if 'tags' in c:
                o.append('<p class="alh-st-tags">%s</p>' % t(c['tags']))
            if 'gallery' in c:
                figs = ''.join('<figure>%s</figure>' % self.pic(g, '%s %s %d' % (s['name'], t(D['ui']['photo']), k + 1)) for k, g in enumerate(c['gallery']))
                o.append('<div class="alh-sw%s"><div class="alh-sw-track" tabindex="0" role="group" aria-label="%s %s">%s</div><div class="alh-sw-bar"><i></i></div></div>' % (' small' if c['label'] == 'THE ARCHIVE' else '', s['name'], c['label'], figs))
        o.append('<div class="k k2">VISIT &amp; CONNECT</div><h3 class="alh-ab-lead">%s</h3><p>%s</p><div class="alh-st-btns">%s</div>' % (t(s['visit']['lead']), t(s['visit']['text']),
            ''.join('<a class="alh-st-btn%s" href="%s" %s><span><b>%s</b><small>%s</small></span><i aria-hidden="true">↗</i></a>' % (' hi' if b.get('main') else '', t(b['href']), NEW, t(b['title']), t(b['text'])) for b in s['buttons'])))
        o.append('<div class="alh-st-foot"><a href="#stays" data-stays>%s</a><a href="#stay-%s" data-open="alh-st-%s">%s %s →</a></div>' % (t(D['ui']['stays']), n['id'], n['id'], t(D['ui']['next']), n['name']))
        return self.panel('alh-st-' + s['id'], s['name'], ''.join(o))

    def body(self):
        return self.top() + '<main>' + self.home() + '</main>' + self.philosophy() + self.founder() + ''.join(self.stay(i) for i in range(len(D['stays'])))


def head(lang):
    t = lambda v: v[lang]
    u = S['domain'] + PATHS[lang]
    ld = {'@context': 'https://schema.org', '@type': 'Organization', 'name': 'ARCHILABLE', 'alternateName': '아키레이블', 'url': S['domain'] + '/', 'logo': S['domain'] + '/images/logo.png',
          'email': S['email'], 'description': t(S['description']), 'founder': {'@type': 'Person', 'name': 'Benny Lee', 'alternateName': ['이상묵', 'LEE SANG MUK']},
          'sameAs': ['https://www.youtube.com/@archilable', 'https://www.designtrip.kr']}
    o = ['<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">',
         '<title>%s</title><meta name="description" content="%s">' % (escape(t(S['title'])), escape(t(S['description']), True)),
         '<link rel="canonical" href="%s">' % u]
    o += ['<link rel="alternate" hreflang="%s" href="%s%s">' % (x, S['domain'], PATHS[x]) for x in LANGS]
    o.append('<link rel="alternate" hreflang="x-default" href="%s/">' % S['domain'])
    o.append('<meta property="og:type" content="website"><meta property="og:site_name" content="ARCHILABLE"><meta property="og:url" content="%s"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:image" content="%s/images/og.png"><meta property="og:locale" content="%s"><meta name="twitter:card" content="summary_large_image">' % (
        u, escape(t(S['title']), True), escape(t(S['description']), True), S['domain'], {'ko': 'ko_KR', 'en': 'en_US'}[lang]))
    o += ['<meta name="naver-site-verification" content="%s">' % v for v in S['naverVerification']]
    o.append('<meta name="theme-color" content="#0a0a0a"><link rel="icon" href="/favicon.svg" type="image/svg+xml">' + FONTS)
    o.append('<link rel="stylesheet" href="/assets/styles.css?v=%s"><script type="application/ld+json">%s</script>' % (VER['styles.css'], json.dumps(ld, ensure_ascii=False).replace('<', '\\u003c')))
    return '\n'.join(o)


def write(p, s):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(s, 'utf8')


def copy_images(out, used):
    (out / 'images').mkdir(parents=True)
    for n in sorted(set(used)):
        shutil.copy(ROOT / 'src/images' / n, out / 'images' / n)


def fresh(name):
    out = ROOT / name
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()
    return out


def build():
    out, used = fresh('dist'), []
    for l in LANGS:
        p = Page(l, '/images/')
        html = '<!DOCTYPE html>\n<html lang="%s">\n<head>\n%s\n</head>\n<body>\n%s\n<script src="/assets/app.js?v=%s" defer></script>\n</body>\n</html>\n' % (l, head(l), p.body(), VER['app.js'])
        write(out / PATHS[l].strip('/') / 'index.html', html)
        used += p.used
    copy_images(out, used)
    shutil.copy(ROOT / 'src/images/og.png', out / 'images/og.png')
    for f in ('styles.css', 'app.js'):
        (out / 'assets').mkdir(exist_ok=True)
        shutil.copy(ROOT / 'src' / f, out / 'assets' / f)
    write(out / 'favicon.svg', '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1.5 -1 6 6"><rect x="-1.5" y="-1" width="6" height="6" fill="#0a0a0a"/><path fill="#fff" fill-rule="evenodd" d="M1 0h1l1 1v3H2V3H1v1H0V2l1-1zM1 1v1h1V1z"/></svg>\n')
    write(out / 'robots.txt', 'User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n' % S['domain'])
    alt = ''.join('<xhtml:link rel="alternate" hreflang="%s" href="%s%s"/>' % (x, S['domain'], PATHS[x]) for x in LANGS)
    write(out / 'sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n%s</urlset>\n' % ''.join('<url><loc>%s%s</loc>%s</url>\n' % (S['domain'], PATHS[x], alt) for x in LANGS))
    write(out / 'llms.txt', '# ARCHILABLE (아키레이블)\n\n> %s\n> %s\n\n- 국문: %s/\n- English: %s/en/\n\n## Stays\n%s' % (S['description']['ko'], S['description']['en'], S['domain'], S['domain'], ''.join('- [%s](%s): %s. %s\n' % (s['name'], s['buttons'][0]['href']['en'], s['meta']['en'], s['sections'][0]['lead']['en']) for s in D['stays'])))
    write(out / '_headers', '/*\n  X-Content-Type-Options: nosniff\n  X-Frame-Options: SAMEORIGIN\n  Referrer-Policy: strict-origin-when-cross-origin\n  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()\n\n/images/*\n  Cache-Control: public, max-age=604800\n\n/assets/*\n  Cache-Control: public, max-age=0, must-revalidate\n\nhttps://:project.pages.dev/*\n  X-Robots-Tag: noindex\n\nhttps://:version.:project.pages.dev/*\n  X-Robots-Tag: noindex\n')
    write(out / '_redirects', (ROOT / 'src/redirects.txt').read_text('utf8'))
    write(out / '404.html', '<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>ARCHILABLE</title><link rel="stylesheet" href="/assets/styles.css?v=' + VER['styles.css'] + '"></head><body><div class="alh-in" style="padding-top:160px"><div class="alh-label">404</div><p>찾으시는 페이지가 없습니다.<br>This page could not be found.</p><p><a class="alh-more" href="/">ARCHILABLE</a></p></div></body></html>\n')
    return out, used


def preview():
    out, used, tpl = fresh('preview'), [], []
    for l in LANGS:
        p = Page(l, 'images/')
        tpl.append('<template id="t-%s">%s</template>' % (l, p.body()))
        used += p.used
    copy_images(out, used)
    css, js = (ROOT / 'src/styles.css').read_text('utf8'), (ROOT / 'src/app.js').read_text('utf8')
    boot = '''(function(){var app=document.getElementById('app');
function render(l,first){var id=first?null:window.__alhOpenId(),y=first?0:scrollY;document.documentElement.lang=l;document.documentElement.style.overflow='';app.replaceChildren(document.getElementById('t-'+l).content.cloneNode(true));window.__alhInit();if(id)window.__alhOpen(id);if(!first)scrollTo({top:y,behavior:'instant'})}
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('.alh-lang a');if(a){e.preventDefault();e.stopImmediatePropagation();render(a.dataset.lang)}},true);
render('ko',true)})();'''
    html = ('<!DOCTYPE html>\n<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            '<title>아키레이블 새 사이트 미리보기</title><meta name="claude:search" content="아키레이블 archilable.com 새 홈페이지 국문·영문 미리보기. ARCHILABLE website preview in Korean and English: 스테이 다섯 곳, 우리의 이야기, 파운더.">'
            '<meta name="robots" content="noindex">%s<style>%s</style></head><body>\n%s\n<div id="app"></div>\n<script>window.__ALH_PREVIEW=true</script>\n<script>%s</script>\n<script>%s</script>\n</body></html>\n') % (FONTS, css, '\n'.join(tpl), js, boot)
    write(out / 'index.html', html)
    return out, used


if __name__ == '__main__':
    out, used = preview() if '--preview' in sys.argv else build()
    print(out.name, '사진', len(set(used)), '장,', round(sum(f.stat().st_size for f in out.rglob('*') if f.is_file()) / 1e6, 1), 'MB')
