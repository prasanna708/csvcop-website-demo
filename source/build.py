"""Builds the CSVCOP website: every page in the folder above, from the parts in this folder.

    python source/build.py

shell.html is the frame of every page; pages/*.html are the pages' contents; partials/*.html are pieces
used on more than one page, written into a page as [[name]]. Three more shortcuts:

    [[screen file="ms-rules" alt="..." class="light" eager="yes"]]          a real screen in a window
    [[carousel class="light" label="..." items="file|a|Title|Text||file|b|Title|Text"]]
                                                                            the 3D carousel (a/b = the module a screen belongs to,
                                                                            n = a server page about every PC)
    [[stack items="file|Title||file|Title"]]                                a stack of screens that deals itself
    A screen whose file starts with "ne-" is a page of the Network Edition server: its window says "CSVCOP Network
    Edition" wherever it appears (a screen, a carousel or a stack), so PC and server screens can be mixed.
"""
import os, re, html

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)

PAGES = [
    ('index', 'CSVCOP: 21 CFR Part 11 Controls and Micro-segmentation for laboratory workstations',
     'Lock laboratory Windows workstations down, decide what they may talk to, and prove it to your auditor. On each PC with the Standalone edition, or for the whole laboratory from one server with the Network Edition.'),
    ('products', 'Products · CSVCOP', 'Two modules, 21 CFR Part 11 Controls and Micro-segmentation, in two editions: Standalone on each PC, or the Network Edition, which runs every PC from one server.'),
    ('overview', 'How it works · CSVCOP', 'The same engine on every PC, told what to do by the CSVCOP application or by a server on your network: the 30-second cycle, making a change, compliance and deployment.'),
    ('features', 'Features · CSVCOP', 'What each CSVCOP module and each edition does: the 96 controls, self-healing, USB, Micro-segmentation, the application on the PC and the Network Edition server.'),
    ('pricing', 'Pricing · CSVCOP', 'CSVCOP is licensed per workstation in both editions, the Network Edition server included, and sold through SEK RAW Business Services, our authorised distributor in India and the USA.'),
    ('faq', 'FAQ · CSVCOP', 'Short answers about CSVCOP: the two modules, the two editions, compliance evidence, licensing and installation.'),
    ('contact', 'Contact · CSVCOP', 'Book a demonstration of CSVCOP in either edition, send your audit checklist, or ask a technical question.'),
    ('404', 'Page not found · CSVCOP', 'This page does not exist.'),
]

SIZES = {'ms-rule-dialog': (574, 719)}
DEFAULT = (1350, 781)
def title_bar(app=''):
    """The window's title bar: "CSVCOP" for the standalone application, "CSVCOP Network Edition" for the server's pages."""
    return ('<div class="screen-bar"><span class="app"><img src="img/favicon.png" alt="" width="14" height="14">CSVCOP%s</span>'
            '<span class="win" aria-hidden="true"><i>&#8211;</i><i>&#9633;</i><i>&#10005;</i></span></div>' % (' ' + app if app else ''))


def read(*parts):
    with open(os.path.join(HERE, *parts), encoding='utf-8-sig') as f:
        return f.read()


def attrs(text):
    return dict(re.findall(r'(\w+)="([^"]*)"', text))


def picture(f, alt, eager=False):
    w, h = SIZES.get(f, DEFAULT)
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return ('<picture><source srcset="img/screens/%s.webp" type="image/webp">'
            '<img src="img/screens/%s.png" alt="%s" width="%d" height="%d" %s decoding="async"></picture>' % (f, f, alt, w, h, load))


def app_of(a):
    """The title bar's product: given, or the Network Edition server for an "ne-" screen, else the application."""
    return a.get('app') or ('Network Edition' if a['file'].startswith('ne-') else '')


def screen(a, extra=''):
    cls = ('screen ' + a.get('class', '')).strip()
    zoom = '' if a.get('zoom') == 'no' else ' data-zoom'
    return '<figure class="%s"%s%s>%s%s</figure>' % (cls, zoom, extra, title_bar(app_of(a)), picture(a['file'], a.get('alt', ''), a.get('eager') == 'yes'))


def carousel(a):
    items = [i.split('|') for i in a['items'].split('||')]
    # a/b: the module a screen belongs to, on the PC or on the server; n: a server page about every PC
    slides = ''.join(
        '<div class="c-item" role="group" aria-roledescription="slide" aria-label="%d of %d" data-mod="%s" data-title="%s" data-text="%s">%s</div>'
        % (k + 1, len(items), mod, title, text, screen({'file': f, 'alt': title + ': ' + text, 'class': a.get('screen', '')}))
        for k, (f, mod, title, text) in enumerate(items))
    return ('<div class="carousel %s" data-carousel role="region" aria-roledescription="carousel" aria-label="%s" tabindex="0">'
            '<div class="carousel-view"><div class="carousel-track">%s</div></div>'
            '<div class="carousel-ui"><button class="c-btn c-prev" type="button" aria-label="Previous screen"><svg class="i"><use href="#i-arrow-left"/></svg></button>'
            '<div class="c-caption" aria-live="polite"></div>'
            '<button class="c-btn c-next" type="button" aria-label="Next screen"><svg class="i"><use href="#i-arrow"/></svg></button></div>'
            '<div class="c-dots"></div></div>' % (a.get('class', ''), a.get('label', 'Screens of the CSVCOP application'), slides))


def stack(a):
    items = [i.split('|') for i in a['items'].split('||')]
    cards = ''.join(screen({'file': f, 'alt': title, 'class': 'light'}, ' data-title="%s"' % title) for f, title in items)
    return ('<div class="stack" data-stack data-tilt="6"><div class="stack-inner tilt-inner">%s</div></div>'
            '<p class="stack-label"><b>%s</b></p>' % (cards, items[0][1]))


def expand(text, depth=0):
    def repl(m):
        name, rest = m.group(1), attrs(m.group(2) or '')
        if name == 'screen':
            return screen(rest)
        if name == 'carousel':
            return carousel(rest)
        if name == 'stack':
            return stack(rest)
        return expand(read('partials', name + '.html'), depth + 1)
    if depth > 5:
        raise RuntimeError('partials nest too deep')
    return re.sub(r'\[\[([\w-]+)((?:\s+\w+="[^"]*")*)\s*\]\]', repl, text)


def build():
    shell, sprite = read('shell.html'), read('sprite.svg')
    built = {}
    for name, title, desc in PAGES:
        body = expand(read('pages', name + '.html'))
        page = shell.replace('{{BODY}}', body).replace('{{SPRITE}}', sprite)
        page = page.replace('{{TITLE}}', html.escape(title, quote=False)).replace('{{DESCRIPTION}}', html.escape(desc))
        for other, _, _ in PAGES:
            page = page.replace('{{ON_%s}}' % other, 'active' if other == name else '')
        left = re.findall(r'\{\{[A-Za-z_]+\}\}|\[\[[\w-]+', page)
        assert not left, (name, left)
        with open(os.path.join(OUT, name + '.html'), 'w', encoding='utf-8') as f:
            f.write(page)
        print('wrote %-14s %6d bytes' % (name + '.html', len(page)))
        built[name] = page
    # Every link and picture must lead somewhere inside the site, anchors included.
    for name, page in built.items():
        for target, anchor in re.findall(r'(?:href|src|srcset)="([^"#:]*?)(?:#([^"]*))?"', page):
            if not target and not anchor:
                continue
            path = target or name + '.html'
            if not os.path.exists(os.path.join(OUT, path)):
                print('  missing file:', name, '->', path)
            elif anchor and anchor not in ('portal', 'main') and path.endswith('.html'):
                if not re.search(r'id="%s"' % re.escape(anchor), built.get(path[:-5]) or ''):
                    print('  missing anchor:', name, '->', path + '#' + anchor)


if __name__ == '__main__':
    build()
