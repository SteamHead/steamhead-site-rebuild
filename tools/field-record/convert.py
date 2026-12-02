#!/usr/bin/env python3
"""Import the Field Record design handoff into the site.

    python3 tools/field-record/convert.py "<path>/SteamHead Field Record - Book.dc.html"

Reads the handoff's source file (the `.dc.html`, not the standalone bundle)
and writes src/field-record/book.html (and sources.json), which src/pages/field-record.astro
renders. Standard library only. Re-run it when a revised handoff arrives;
never hand-edit the generated book.html.

What it changes, and nothing else (the copy is fact-checked and final):
  * <image-slot> drop targets become plain <img> frames. Photo paths point at
    public/images/. Crew and resident portraits use the image already on that
    person's profile in src/content/people/, NOT the files the designer
    dropped in from uploads/: new photographs of people need James's
    clearance (CLAUDE.md, "Post header images"). Slots with no cleared image
    stay as empty frames showing their caption.
  * A few agreed copy corrections (CORRECTIONS) are applied, and slots the
    source leaves empty get the photos listed in EXTRA_PHOTOS.
  * Hex colours become tokens from src/styles/global.css (CLAUDE.md rule 6).
  * [S##] source marks become links to /field-record-sources/#sNN.
  * Absolute steamhead.space links become root-relative.
  * Headline divs become <h2>s so the page has a document outline.
  * The <x-import> map becomes a marker the page swaps for a build-time SVG.
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'src', 'field-record', 'book.html')
PEOPLE = os.path.join(ROOT, 'src', 'content', 'people')

# Hex value (lowercase) -> token. Brand tokens where the value already exists
# in global.css; --fr-* tokens for the book's own paper-and-ink palette.
TOKENS = {
    '#f7f5ee': '--fr-paper',
    '#fcfaf3': '--fr-paper-light',
    '#dad7ce': '--fr-desk',
    '#333': '--fr-ink',
    '#3a3a3a': '--fr-rule',
    '#6b675c': '--fr-muted',
    '#9a9a9a': '--fr-muted-dark',
    '#7c4de8': '--fr-violet',
    '#474747': '--color-dark',
    '#d7d7d7': '--color-gray-mid',
    '#ef7b44': '--color-coral',
    '#f4cd15': '--color-yellow',
    '#fabf64': '--color-init-earth',
    '#e88be3': '--color-init-upgrade',
    '#6be0f4': '--color-init-mfedu',
    '#ffffff': '--color-white',
    '#000': '--color-black',
    '#000000': '--color-black',
}

# Portrait slot -> people collection entry (src/content/people/<slug>.md).
PORTRAITS = {
    'bk-crew-candice': 'candice-massey', 'bk-team-candice': 'candice-massey',
    'bk-team-carrie': 'carrie-leung', 'bk-team-james': 'james',
    'bk-team-twila': 'twila-busby', 'bk-team-maria': 'maria-ellena-villagomez',
    'bk-team-shannon': 'shannon-hoover', 'bk-team-christy': 'christy-wang',
    'bk-team-mapet': 'mapet-enriquez', 'bk-team-mike': 'mike-shaw-welcome',
    'bk-team-hardi': 'hardi-huang', 'bk-team-luke': 'luke-henderson',
    'bk-team-elisa': 'elisa-busby', 'bk-team-emma': 'emma',
    'bk-res-natsuko': 'natsuko', 'bk-res-helen': 'helen-steer',
    'bk-res-tommen': 'tommen', 'bk-res-nick': 'nick-shriner',
    'bk-res-zachary': 'zacharys-art-residency', 'bk-res-anina': 'aninas-residency',
    'bk-res-ross': 'ross-atkin-red', 'bk-res-marco': 'marco-bartsch',
    'bk-res-linda': 'linda-jie-ming', 'bk-res-aisling': 'aisling-yue',
    'bk-res-oliver': 'oliver-child-residency', 'bk-res-olivia': 'olivia',
    'bk-res-marc': 'marc-dusseiller', 'bk-res-kaspar': 'pcb-guy',
    'bk-res-fafa': 'fafa', 'bk-res-tszlam': 'tszlam-cheung',
    'bk-res-torrey': 'torrey-nommesen', 'bk-res-pushp': 'pushp-huahua',
    'bk-res-karen': 'karen-nemeth', 'bk-res-michelle': 'michelle',
    'bk-res-jonathan': 'jonathan', 'bk-res-olivier': 'olivier',
    'bk-res-diane': 'diane-hamilton', 'bk-res-paul': 'paul-hamilton',
    'bk-res-julia': 'julia',
}
# The handoff's "Crew Placeholder" is the site's existing no-photo image.
PLACEHOLDER = '/images/2024/01/hr-nologo-1015396-scaled.jpg'

# Photos the handoff's source file leaves empty but its standalone bundle
# fills, added to public/images/field-record/ from that bundle. slot -> (src,
# alt). American Icons 2026 (Ulloa Elementary BSU, published by MakeFashion
# Edu on Instagram): added 2026-12-02 on staff confirmation that media
# releases cover every student pictured.
EXTRA_PHOTOS = {
    'bk-icons-1': ('/images/field-record/american-icons-gavel.webp',
                   'A student in a black robe trimmed with blue lights, holding a gavel'),
    'bk-icons-2': ('/images/field-record/american-icons-runway.webp',
                   'Three students in their American Icons outfits, with light-up trims'),
}

# Copy corrections agreed after the handoff, applied to the source verbatim
# (each must match exactly once). (old, new, why)
CORRECTIONS = [
    (' · <a href="https://steamhead.space/nsmf/">steamhead.space/nsmf</a>', '',
     'S25: /nsmf/ does not exist on the new site; listed as information only '
     'until there is a page to link (decided 2026-12-02)'),
]


def person_image(slug):
    text = open(os.path.join(PEOPLE, slug + '.md'), encoding='utf-8').read()
    m = re.search(r'^image:\s*"([^"]+)"', text, re.M)
    if not m:
        sys.exit(f'people/{slug}.md has no image')
    return m.group(1)


def slot_src(slot_id, src):
    if slot_id in PORTRAITS:
        return person_image(PORTRAITS[slot_id])
    if src.startswith('uploads/') and 'Placeholder' in src:
        return PLACEHOLDER
    if src.startswith('public/images/'):
        path = src[len('public'):]
        if not os.path.isfile(os.path.join(ROOT, 'public', path.lstrip('/'))):
            sys.exit(f'{slot_id}: {src} is not in public/')
        return path
    if src:
        sys.exit(f'{slot_id}: unmapped image {src!r}; map it or clear it first')
    return ''


ATTR = re.compile(r'([a-z-]+)="([^"]*)"')


def image_slot(m):
    a = dict(ATTR.findall(m.group(1)))
    sid = a.get('id', '')
    src = slot_src(sid, a.get('src', ''))
    style = a.get('style', '')
    cap = a.get('placeholder', '')  # already HTML-escaped in the source
    alt = cap
    if sid in EXTRA_PHOTOS and not src:
        src, alt = EXTRA_PHOTOS[sid]
        alt = html.escape(alt)
    style_attr = f' style="{style}"' if style else ''
    if not src:
        return (f'<div class="fr-slot fr-slot-empty" data-slot="{sid}"{style_attr}>'
                f'<span class="fr-slot-cap">{cap}</span></div>')
    fit = ' fr-contain' if a.get('fit') == 'contain' else ''
    credit = a.get('credit', '').strip()
    credit_html = f'<span class="fr-credit">{credit}</span>' if credit else ''
    return (f'<div class="fr-slot{fit}" data-slot="{sid}"{style_attr}>'
            f'<img src="{src}" alt="{alt}" loading="lazy" decoding="async">'
            f'{credit_html}</div>')


def tokenise(m):
    token = TOKENS.get(m.group(0).lower())
    if not token:
        sys.exit(f'no token for {m.group(0)}; add one to TOKENS and global.css')
    return f'var({token})'


def main(src_path):
    doc = open(src_path, encoding='utf-8').read()
    start = doc.index('<div id="bookroot"')
    start = doc.index('>', start) + 1
    end = doc.index('<template id="__bundler_thumbnail">')
    end = doc.rindex('</div>', start, end)  # closes #bookroot
    book = doc[start:end]

    for old, new, why in CORRECTIONS:
        if book.count(old) != 1:
            sys.exit(f'correction no longer matches exactly once: {why}')
        book = book.replace(old, new)

    # Drop the editor's draft note ("Photo frames are drop slots...").
    book = re.sub(r'^\s*<div style="width: 1224px; display: flex; flex-direction: column; gap: 6px;">.*?</div>\s*</div>\s*',
                  '\n', book, count=1, flags=re.S)

    book = re.sub(r'<image-slot\b([^>]*)>\s*</image-slot>', image_slot, book)
    if '<image-slot' in book:
        sys.exit('unconverted <image-slot> left over')

    book = re.sub(r'<x-import component-from-global-scope="network-map"[^>]*></x-import>',
                  '<!--NETWORK_MAP-->', book)

    # Pages get a class so the page stylesheet can scale and print them.
    book = re.sub(r'<div data-screen-label="([^"]*)"',
                  r'<div class="fr-sheet" data-screen-label="\1"', book)

    # Headlines: Montserrat 900 at 30px and up, with no nested blocks.
    def headline(m):
        return f'<h2 class="fr-h"{m.group(1)}>{m.group(3)}</h2>'
    book = re.sub(r'<div( style="font-family: Montserrat, sans-serif; font-weight: 900; font-size: (\d+)px;[^"]*")>((?:(?!</?div).)*?)</div>',
                  lambda m: headline(m) if int(m.group(2)) >= 30 else m.group(0), book, flags=re.S)

    # The cover headline is the page's <h1>.
    book = book.replace('<h2 class="fr-h"', '<h1 class="fr-h"', 1)
    book = re.sub(r'(<h1 class="fr-h".*?)</h2>', r'\1</h1>', book, count=1, flags=re.S)

    book = book.replace('href="https://steamhead.space/', 'href="/')
    book = book.replace('src="public/images/', 'src="/images/')

    # Sources appendix rows -> sources.json for /field-record-sources/.
    sources = [{'id': f'S{n}', 'html': body.strip()} for n, body in re.findall(
        r'>S(\d\d)</div><div style="flex: 1;[^"]*">(.*?)</div></div>', book, flags=re.S)]
    if not sources:
        sys.exit('found no Sources rows')
    with open(os.path.join(os.path.dirname(OUT), 'sources.json'), 'w', encoding='utf-8') as f:
        json.dump(sources, f, ensure_ascii=False, indent=1)
        f.write('\n')

    # Source marks -> links. Only in text, never inside a tag.
    parts = re.split(r'(<[^>]*>)', book)
    for i, part in enumerate(parts):
        if part.startswith('<'):
            continue
        parts[i] = re.sub(r'\[S(\d\d)\]',
                          r'<a class="fr-src" href="/field-record-sources/#s\1">[S\1]</a>', part)
    book = ''.join(parts)

    book = re.sub(r'#[0-9a-fA-F]{3,8}\b', tokenise, book)

    header = ('<!-- GENERATED by tools/field-record/convert.py from the Field Record design\n'
              '     handoff. Do not edit by hand: change the handoff and re-run. -->\n')
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(header + book.strip() + '\n')
    print(f'wrote {os.path.relpath(OUT, ROOT)}: '
          f'{book.count("fr-slot")} frames, {book.count("fr-src")} source marks, '
          f'{book.count("fr-sheet")} sheets, {len(sources)} sources')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
