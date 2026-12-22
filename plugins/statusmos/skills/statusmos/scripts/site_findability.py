#!/usr/bin/env python3
"""statusMOS offline findability check across the pages of a built static site. No network, no JavaScript, no writes.

Compares pages with each other, which static_preflight.py (one file) cannot do: duplicate titles and H1s, canonical,
hreflang return links, content present in the served HTML, sitemap.xml and robots.txt.
Findings are prompts for a decision, not ranking predictions. Exit 0: no finding, 2: findings, 1: bad input.
"""
from __future__ import annotations
import argparse, html, json, pathlib, re, sys
from collections import defaultdict
from html.parser import HTMLParser
from urllib.parse import quote, unquote, urljoin, urlsplit

MIN_WORDS = 20  # shortcut: a fixed floor finds empty app shells only. browser_probe.cjs compares served with rendered text.
HIDDEN = {'script', 'style', 'noscript', 'template'}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self.h1s, self.words = '', [], 0
        self.canonicals, self.alternates, self.base = [], [], None
        self.noindex = self.redirect = self.scripts = False
        self.open, self.in_title, self.in_h1, self.in_svg = [], False, False, 0

    def handle_starttag(self, tag, attrs):
        a = {k: v or '' for k, v in attrs}
        if tag in HIDDEN:
            self.open.append(tag)
            self.scripts |= tag == 'script'
        elif tag == 'svg':
            self.in_svg += 1
        elif tag == 'title' and not self.in_svg:
            self.in_title = True
        elif tag == 'h1':
            self.in_h1 = True
            self.h1s.append('')
        elif tag == 'img' and self.in_h1:
            self.h1s[-1] += ' ' + a.get('alt', '')
        elif tag == 'meta':
            name, content = a.get('name', '').lower(), a.get('content', '').lower()
            self.noindex |= name in ('robots', 'googlebot') and bool({'noindex', 'none'} & set(re.split(r'[\s,]+', content)))
            self.redirect |= a.get('http-equiv', '').lower() == 'refresh'
        elif tag == 'base' and 'href' in a and self.base is None:
            self.base = a['href']  # the first one counts, for every relative link on the page
        elif tag == 'link' and a.get('href'):
            rel = a.get('rel', '').lower().split()
            if 'canonical' in rel:
                self.canonicals.append(a['href'])
            if 'alternate' in rel and a.get('hreflang'):
                self.alternates.append((a['hreflang'].lower(), a['href']))

    def handle_endtag(self, tag):
        if tag in self.open:
            self.open.remove(tag)
        elif tag == 'svg':
            self.in_svg = max(0, self.in_svg - 1)
        elif tag == 'title':
            self.in_title = False
        elif tag == 'h1':
            self.in_h1 = False

    def handle_data(self, data):
        if self.open:
            return
        if self.in_title:
            self.title += data
            return
        if self.in_h1:
            self.h1s[-1] += data
        self.words += len(re.findall(r'\w+', data))


def key(url):
    """One key for the spellings a static host serves from one file: /a, /a/, /a.html, /a/index.html."""
    u = urlsplit(url)
    path = re.sub(r'(/index)?\.html?$', '', unquote(u.path)).rstrip('/')
    return u.scheme.lower(), u.netloc.lower(), path


def blocks_everything(robots):
    """True when the group for all crawlers has a bare `Disallow: /` (or `/*`) and no Allow. Named crawlers are the owner's choice."""
    agents, rules, seen_rule = [], [], False
    for line in robots.splitlines():
        name, _, value = line.split('#')[0].partition(':')
        name, value = name.strip().lower(), value.strip()
        if name == 'user-agent':
            if seen_rule:
                agents, seen_rule = [], False
            agents.append(value)
        elif name in ('allow', 'disallow'):
            seen_rule = True
            if '*' in agents:
                rules.append((name, value))
    return any(rule in rules for rule in (('disallow', '/'), ('disallow', '/*'))) and not any(n == 'allow' and v for n, v in rules)


def read(path):
    """(text, is it UTF-8). Windows tools write a byte order mark; crawlers accept it in UTF-8 only."""
    raw = path.read_bytes()
    if raw.startswith((b'\xff\xfe', b'\xfe\xff')):
        return raw.decode('utf-16', errors='replace'), False
    return raw.decode('utf-8-sig', errors='replace'), True


def clusters(keys, links):
    """How many separate pages a group holds when declared translations of one page count once."""
    left, count = set(keys), 0
    while left:
        count += 1
        queue = [left.pop()]
        while queue:
            k = queue.pop()
            near = {o for o in left if o in {t for _, t in links[k]} or k in {t for _, t in links[o]}}
            left -= near
            queue += near
    return count


def check(root, base):
    base = base.rstrip('/') + '/'
    issues, pages, url_of, link_base = [], {}, {}, {}
    not_run = ['deployed status codes, redirects and X-Robots-Tag headers', 'content after JavaScript runs', 'search engine index state']

    def add(rule, name, **extra):
        issues.append({'rule': rule, 'level': 'WARN', 'page': name, **extra})

    def resolve(name, href):
        try:
            return key(urljoin(link_base.get(name, base), href))
        except ValueError:  # an unfilled placeholder such as https://[domain]/
            add('invalid_url', name, ref=href)
            return None

    files = (p for p in root.rglob('*') if p.suffix.lower() in ('.html', '.htm') and p.is_file())
    for path in sorted(files, key=lambda p: p.as_posix()):  # the same order on Windows and Linux
        name = path.relative_to(root).as_posix()
        page = Page()
        page.feed(read(path)[0])
        page.close()
        url_of[name] = re.sub(r'(^|/)index\.html?$', r'\1', urljoin(base, quote(name)))
        try:
            link_base[name] = urljoin(url_of[name], page.base or '')
        except ValueError:  # a browser ignores a base it cannot read
            link_base[name] = url_of[name]
        k = key(url_of[name])
        if k in pages:
            add('two_files_one_address', name, also=[pages[k][0]])
        else:
            pages[k] = (name, page)
    live = {k: v for k, v in pages.items() if not v[1].noindex and not v[1].redirect}
    if pages and not live:
        add('no_indexable_page', None)

    links = {k: {(lang, t) for lang, href in page.alternates if (t := resolve(name, href))} for k, (name, page) in pages.items()}
    titles, h1s = defaultdict(list), defaultdict(list)
    for k, (name, page) in live.items():
        texts = [' '.join(h.split()) for h in page.h1s if h.strip()]
        titles[' '.join(page.title.split()).casefold()].append(k)
        if not page.title.strip():
            add('missing_title', name)
        if texts:
            h1s[texts[0].casefold()].append(k)
        else:
            add('no_h1_in_served_html', name)
        if page.scripts and page.words < MIN_WORDS:
            add('no_text_in_served_html', name, words=page.words)
        if not page.canonicals:
            add('missing_canonical', name)
        elif len(page.canonicals) > 1:
            add('multiple_canonical', name, refs=page.canonicals)
        elif (own := resolve(name, page.canonicals[0])) and own != k:
            add('canonical_not_self', name, ref=page.canonicals[0])
        targets = {t for _, t in links[k]}
        if targets and k not in targets:
            add('hreflang_no_self', name)
        for target in sorted(targets - {k}):
            shown = f'{target[0]}://{target[1]}{target[2]}/'
            if target not in pages:
                if target[1] == k[1]:
                    add('hreflang_target_not_in_package', name, ref=shown)
                else:
                    not_run.append(f'hreflang return link from another host: {shown}')
            elif k not in {t for _, t in links[target]}:
                add('hreflang_no_return_link', pages[target][0], ref=url_of[name])
    for rule, groups in (('duplicate_title', titles), ('duplicate_h1', h1s)):
        for text, keys in groups.items():
            # Declared translations of one page may share a brand name as title.
            if text and clusters(keys, links) > 1:
                add(rule, pages[keys[0]][0], text=text, also=[pages[k][0] for k in keys[1:]])

    sitemap = root / 'sitemap.xml'
    if sitemap.is_file():
        text, utf8 = read(sitemap)
        if not utf8:
            add('not_utf8', 'sitemap.xml')
        for loc in re.findall(r'<loc>\s*(.*?)\s*</loc>', text, re.S):
            loc = html.unescape(loc)
            k = resolve('sitemap.xml', loc)
            if k is None:
                continue
            if k[2].endswith(('.xml', '.gz')):
                not_run.append(f'nested sitemap: {loc}')
            elif k not in pages:
                add('sitemap_url_not_in_package', None, ref=loc)
            elif pages[k][1].noindex:
                add('sitemap_lists_noindex', pages[k][0], ref=loc)
    else:
        not_run.append('sitemap.xml: none in the package')
    robots = root / 'robots.txt'
    if robots.is_file():
        text, utf8 = read(robots)
        if not utf8:
            add('not_utf8', 'robots.txt')
        if blocks_everything(text):
            add('robots_blocks_whole_site', 'robots.txt')
    else:
        not_run.append('robots.txt: none in the package')
    return {'root': str(root.resolve()), 'base_url': base, 'assessment': 'STATIC_SITE_CHECK_ONLY', 'pages': len(url_of),
            'indexable_pages': len(live), 'results': issues, 'checks_passed': not issues, 'not_run': sorted(set(not_run))}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('site', type=pathlib.Path, help='folder that is deployed as the web root')
    ap.add_argument('--base-url', required=True, help='public address of that folder, for example https://example.com')
    ns = ap.parse_args()
    parts = urlsplit(ns.base_url)
    if parts.scheme not in ('http', 'https') or not parts.netloc:
        sys.exit('--base-url must be an absolute http(s) address')
    if not ns.site.is_dir():
        sys.exit('Provide the existing folder that is deployed as the web root')
    out = check(ns.site, ns.base_url)
    if not out['pages']:
        sys.exit('No .html file in that folder: nothing was checked')
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0 if out['checks_passed'] else 2


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
