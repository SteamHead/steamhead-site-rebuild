#!/usr/bin/env python3
"""Build Field Record 2026 (SH-DOC/002), the annual edition.

    python3 tools/field-record/build_2026.py

Writes src/field-record/2026/book.html and src/field-record/2026/sources.json,
which src/pages/field-record/2026/ renders. Standard library only.

SH-DOC/001 (/field-record/) is imported from the designer's handoff by
convert.py. There is no handoff for this edition, so the copy lives HERE, as
data, and the page templates below reproduce the handoff's markup: the same
612 x 792 px pages, inline styles and global.css tokens. Edit this file and
re-run; never hand-edit the generated book.html.

Editorial rules for this edition (agreed 2026-12-02):
  * Programme events only. No board, budget, finance, grades or internal
    negotiations, and not the Drive reorganisation.
  * Only items with a firm source. Unconfirmed items stay out until verified;
    the Field Addenda spread holds blank "reserved" cards for them, unnamed.
  * Every claim carries an [S##] mark. Private Drive records are cited as
    text only ("SteamHead internal record"), the way SH-DOC/001 cites print.
  * No student names anywhere, and no photographs except ones already cleared
    for SH-DOC/001 (CLAUDE.md, "Post header images"; rule 5 for GPS).
"""
import html
import json
import os
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_DIR = os.path.join(ROOT, 'src', 'field-record', '2026')
DOC = 'SH-DOC/002'
SOURCES_URL = '/field-record/2026/sources/'

# --------------------------------------------------------------------------
# Sources. Internal records are SteamHead Projects Drive files: cited, not
# linked, because they are private.
# --------------------------------------------------------------------------
INTERNAL = 'SteamHead internal record (not public) — '
SOURCES = [
    ('S01', 'Field Record (SH-DOC/001) — the network history, 2011 to present · '
            '<a href="/field-record/">steamhead.space/field-record</a>'),
    ('S02', 'Instagram @makefashionedu — "American Icons" Ulloa BSU runway features · 2026'),
    ('S03', INTERNAL + 'Ulloa Black Student Union project agenda, "American Excellence" · Jan–Mar 2026'),
    ('S04', INTERNAL + 'Ulloa Maker Faire 2026 sign-up sheet: activities, volunteers, Shark Shop · Apr 2026'),
    ('S05', INTERNAL + 'Sunset Elementary "Maker Mondays" open-make schedule · Jan 2026'),
    ('S06', INTERNAL + 'SHTeam Labs Hexagons #1–25, Sunset 2025–26 lesson deck · rev. Apr 2026'),
    ('S07', INTERNAL + 'Summer 2026 Blue House activities summary (journal and voice notes) · Jul 2026'),
    ('S08', INTERNAL + 'Maker Educators Summit: Facilitation Protocols Quick Guide and Guided '
            'Reflection Questions (working drafts) · Jul 2026'),
    ('S09', INTERNAL + 'Sunset Elementary makerspace teaching journal, Fall 2026: index and '
            'ten-week plan'),
    ('S10', INTERNAL + 'Sunset teaching journal — Rollers, Grades 2, 3 and 4 · 24, 25 and 27 Aug 2026'),
    ('S11', INTERNAL + 'Sunset teaching journal — Mood Wheels, Grades 2 and 3 · 31 Aug and 1 Sep 2026'),
    ('S12', INTERNAL + 'Sunset OctoStudio stop-motion session, recording and transcript · 27 Oct 2026'),
    ('S13', 'steamhead.space — the rebuilt site, serving the live domain since Aug 2026 · '
            '<a href="/">steamhead.space</a>'),
    ('S14', 'System Upgrade — initiative page (SFUSD, SHTEAM Labs) · '
            '<a href="/system-upgrade/">steamhead.space/system-upgrade</a>'),
]
SOURCE_IDS = {s[0] for s in SOURCES}


def src(*ids):
    """Inline source mark(s): [S03] or [S03, S04], each linked."""
    for i in ids:
        if i not in SOURCE_IDS:
            raise SystemExit(f'unknown source {i}')
    links = ', '.join(f'<a class="fr-src" href="{SOURCES_URL}#{i.lower()}">{i}</a>' for i in ids)
    return f'[{links}]'


def mark(*ids, size=11):
    return (f'<span style="color: var(--fr-violet); font-family: \'Space Mono\', monospace; '
            f'font-size: {size}px;">{src(*ids)}</span>')


# --------------------------------------------------------------------------
# Shared pieces of the handoff's markup.
# --------------------------------------------------------------------------
MONO = "font-family: 'Space Mono', monospace;"
GRID = ('<div style="position: absolute; inset: 0; background-image: '
        'linear-gradient(rgba(94,177,191,0.08) 1px, transparent 1px), '
        'linear-gradient(90deg, rgba(94,177,191,0.08) 1px, transparent 1px); '
        'background-size: 24px 24px;"></div>')
GRID_DARK = GRID.replace('0.08', '0.16')
GUTTER = ('<div style="position: absolute; left: 611px; top: 0; bottom: 0; width: 2px; '
          'background: linear-gradient(rgba(0,0,0,0.10), rgba(0,0,0,0.02));"></div>')
INIT = {
    'org': ('THE ORGANISATION', '--color-yellow'),
    'earth': ('NEIGHBORHOOD EARTH', '--color-init-earth'),
    'upgrade': ('SYSTEM UPGRADE', '--color-init-upgrade'),
    'mfedu': ('MAKEFASHION EDU', '--color-init-mfedu'),
}


def spread(label, left, right):
    return f'''  <div class="fr-sheet" data-screen-label="{label}" style="width: 1224px; height: 792px; background: var(--fr-paper); box-shadow: 0 12px 40px rgba(0,0,0,0.18); position: relative; overflow: hidden; display: flex; flex: 0 0 auto;">
    {GRID}
    {GUTTER}
    <div style="width: 612px; position: relative; padding: 56px 48px 48px 56px; box-sizing: border-box; display: flex; flex-direction: column; gap: 16px;">
{left}
    </div>
    <div style="width: 612px; position: relative; padding: 56px 56px 48px 48px; box-sizing: border-box; display: flex; flex-direction: column; gap: 14px;">
{right}
    </div>
  </div>
'''


def eyebrow(text, tab=None, loc=None):
    tab_html = ''
    if tab:
        tab_html = (f'<div style="position: absolute; top: 0; left: 56px; background: var(--fr-violet); '
                    f'color: var(--fr-paper); {MONO} font-weight: 700; font-size: 9px; letter-spacing: 2px; '
                    f'padding: 6px 12px;">{tab}</div>')
    loc_html = (f'<div style="{MONO} font-size: 10px; color: var(--color-coral);">{loc}</div>' if loc else '')
    return (f'      <div style="display: flex; justify-content: space-between; align-items: baseline;">\n'
            f'        <div style="{MONO} font-size: 10px; letter-spacing: 1.5px; color: var(--fr-muted);">{text}</div>'
            f'{tab_html}\n        {loc_html}\n      </div>')


def headline(lines, colour, size=42):
    return (f'      <h2 class="fr-h" style="font-family: Montserrat, sans-serif; font-weight: 900; '
            f'font-size: {size}px; line-height: 0.98; color: var(--fr-ink);">{"<br>".join(lines)}</h2>\n'
            f'      <div style="height: 6px; width: 140px; background: var({colour}); flex-shrink: 0;"></div>')


def para(text, size=14):
    lh = 1.78 if size >= 14 else 1.65
    return f'      <div style="font-size: {size}px; line-height: {lh}; color: var(--color-dark);">{text}</div>'


def folio_left(n):
    return (f'      <div style="display: flex; justify-content: space-between; {MONO} font-size: 10px; '
            f'color: var(--fr-muted); margin-top: auto;"><span>{n:02d}</span><span>{DOC}</span></div>')


def folio_right(section, n):
    return (f'      <div style="display: flex; gap: 12px; align-items: center; margin-top: auto;">\n'
            f'        <div style="margin-left: auto; {MONO} font-size: 10px; color: var(--fr-muted);">'
            f'{section} · {n:02d}</div>\n      </div>')


def stamp(text, rotate=-3):
    return (f'<div style="border: 2.5px solid var(--color-coral); color: var(--color-coral); {MONO} '
            f'font-weight: 700; font-size: 10px; letter-spacing: 1.5px; padding: 9px 14px; '
            f'box-shadow: inset 0 0 0 2.5px var(--fr-paper), inset 0 0 0 4px var(--color-coral); '
            f'mix-blend-mode: multiply; opacity: 0.93; white-space: nowrap; transform: rotate({rotate}deg); '
            f'flex: 0 0 auto;">{text}</div>')


def frame(fig, colour, caption=None, img=None, alt='', credit='', flex='1 1 0', contain=False):
    """A photo frame. With no cleared photo, it shows its caption, as the
    handoff's empty drop slot does (styled by .fr-slot-empty)."""
    if img:
        cls = 'fr-slot fr-contain' if contain else 'fr-slot'
        inner = (f'<div class="{cls}"><img src="{img}" alt="{html.escape(alt)}" loading="lazy" '
                 f'decoding="async"><span class="fr-credit">{credit}</span></div>')
    else:
        inner = f'<div class="fr-slot fr-slot-empty"><span class="fr-slot-cap">{caption}</span></div>'
    return (f'        <div style="flex: {flex}; min-height: 0; overflow: hidden; border: 2px solid var(--fr-rule); '
            f'position: relative;">\n          {inner}\n'
            f'          <div style="position: absolute; top: -2px; left: -2px; background: var({colour}); {MONO} '
            f'font-weight: 700; font-size: 10px; color: var(--fr-ink); padding: 6px 10px; '
            f'pointer-events: none;">{fig}</div>\n        </div>')


def figure_caption(text):
    return (f'      <div style="{MONO} font-size: 10.5px; line-height: 1.7; color: var(--color-dark);">'
            f'{text}</div>')


def tally(title, cells, source_ids):
    cols = len(cells)
    out = [f'      <div style="border: 2px solid var(--fr-rule);">',
           f'        <div style="background: var(--fr-rule); color: var(--fr-paper); {MONO} font-size: 10px; '
           f'letter-spacing: 2px; padding: 7px 12px;">FIELD TALLY · {title} {src(*source_ids)}</div>',
           f'        <div style="display: grid; grid-template-columns: repeat({cols}, 1fr);">']
    for i, (big, small) in enumerate(cells):
        border = ' border-right: 1px solid rgba(58,58,58,0.35);' if i < cols - 1 else ''
        out.append(f'          <div style="padding: 12px 10px;{border} text-align: center;">'
                   f'<div style="font-family: Montserrat, sans-serif; font-weight: 900; font-size: 22px; '
                   f'color: var(--fr-ink);">{big}</div><div style="{MONO} font-size: 8.5px; '
                   f'color: var(--fr-muted);">{small}</div></div>')
    out += ['        </div>', '      </div>']
    return '\n'.join(out)


def card(title, body, stamp_text='LOGGED', rotate=4):
    return f'''      <div style="border: 2px solid var(--fr-rule); padding: 14px 18px; display: flex; gap: 16px; align-items: flex-start; background: var(--fr-paper-light);">
        <div style="flex: 1; min-width: 0;">
        <div style="font-family: Montserrat, sans-serif; font-weight: 800; font-size: 15px; color: var(--fr-ink);">{title}</div>
        <div style="font-size: 12.5px; line-height: 1.6; color: var(--color-dark); margin-top: 6px;">{body}</div>
        </div>
        <div style="border: 2.5px solid var(--fr-violet); color: var(--fr-violet); {MONO} font-weight: 700; font-size: 10px; letter-spacing: 1.5px; padding: 11px 20px; border-radius: 50%; box-shadow: inset 0 0 0 2.5px var(--fr-paper-light), inset 0 0 0 4px var(--fr-violet); mix-blend-mode: multiply; opacity: 0.93; white-space: nowrap; transform: rotate({rotate}deg); flex: 0 0 auto;">{stamp_text}</div>
      </div>'''


def reserved_card(flex='1'):
    lines = ''.join(
        f'          <div style="border-bottom: 1.5px dashed rgba(58,58,58,0.35); padding-bottom: 4px; {MONO} '
        f'font-size: 9px; color: rgba(58,58,58,0.45);">{t}</div>\n'
        for t in ('WHO / WHAT', 'WHERE / WHEN', 'SOURCE'))
    return f'''      <div style="border: 2px dashed rgba(58,58,58,0.45); padding: 14px 18px; flex: {flex}; display: flex; flex-direction: column; gap: 8px; min-height: 0;">
        <div style="{MONO} font-size: 9px; letter-spacing: 1.5px; color: var(--fr-muted);">NEXT ENTRY — RESERVED</div>
        <div style="display: flex; flex-direction: column; gap: 12px; flex: 1; justify-content: center;">
{lines}        </div>
      </div>'''


# --------------------------------------------------------------------------
# Cover + How to read
# --------------------------------------------------------------------------
def cover_pair():
    cover_tallies = [('SFUSD SCHOOLS', '02'), ('MAKER FAIRE ACTIVITIES', '34'), ('WEEKS OF MOTION', '10')]
    cells = []
    for i, (small, big) in enumerate(cover_tallies):
        border = ' border-right: 1px solid rgba(247,245,238,0.25);' if i < 2 else ''
        cells.append(f'      <div style="padding: 12px 10px;{border}"><div style="{MONO} font-size: 9px; '
                     f'letter-spacing: 1px; color: var(--fr-muted-dark);">{small}</div><div style="font-family: '
                     f'Montserrat, sans-serif; font-weight: 800; font-size: 20px; color: var(--fr-paper);">{big}</div></div>')
    dark_stamp = ('border: 2.5px solid var(--color-coral); color: var(--color-coral); ' + MONO +
                  ' font-weight: 700; font-size: 10px; letter-spacing: 1.5px; padding: 10px 15px; '
                  'box-shadow: inset 0 0 0 2.5px var(--color-black), inset 0 0 0 4px var(--color-coral); '
                  'mix-blend-mode: screen; white-space: nowrap;')
    legend = [
        ('<div style="background: var(--color-yellow); ' + MONO + ' font-weight: 700; font-size: 10px; '
         'padding: 6px 10px; color: var(--fr-ink); flex: 0 0 auto;">FIG. XX</div>',
         'Figure labels tag every frame with its chapter. A dashed frame is a photo this record does not have, '
         'and says why.'),
        ('<div style="border: 2px solid var(--fr-rule); ' + MONO + ' font-size: 9px; padding: 6px 10px; '
         'color: var(--fr-ink); flex: 0 0 auto;">FIELD TALLY</div>',
         'Boxed counts, each with its source. APPROX. means rounded from a schedule, not counted on the day.'),
        (stamp('SF ★ 2026', -3), 'Orange stamps are passport stamps — a place and a date.'),
        ('<div style="' + MONO + ' font-weight: 700; font-size: 11px; color: var(--fr-violet); flex: 0 0 auto;">'
         + src('S09') + '</div>',
         'Source marks. Many 2026 sources are internal records — cited, not linked — listed at the back.'),
        ('<div style="background: var(--fr-violet); color: var(--fr-paper); ' + MONO + ' font-weight: 700; '
         'font-size: 8px; letter-spacing: 1.5px; padding: 4px 8px; flex: 0 0 auto;">PROJECT LOG</div>',
         'Violet tabs mark the project logs.'),
    ]
    legend_html = '\n'.join(
        f'        <div style="display: flex; gap: 14px; align-items: center;">\n          {k}\n'
        f'          <div style="font-size: 12.5px; color: var(--color-dark);">{v}</div>\n        </div>'
        for k, v in legend)
    contents = [('The Year, Charted', '02'), ('American Icons · Ulloa BSU', '04'),
                ('Ulloa Maker Faire', '06'), ('Summer in the Field', '08'),
                ('Sunset: A Semester of Motion', '10'), ('Sunset: Ten Weeks', '12'),
                ('Field Addenda', '14'), ('Sources', '16')]
    contents_html = '\n'.join(
        f'          <div>{t}</div><div style="{MONO} font-size: 10px;">{p}</div>' for t, p in contents)
    return f'''<!-- ============ COVER + HOW TO READ ============ -->
  <div style="display: flex; gap: 24px;">
  <div class="fr-sheet" data-screen-label="Cover" style="width: 612px; height: 792px; background: var(--color-black); box-shadow: 0 12px 40px rgba(0,0,0,0.25); position: relative; overflow: hidden; flex: 0 0 auto;">
    {GRID_DARK}
    <div style="position: absolute; inset: 20px; border: 2px solid rgba(247,245,238,0.35);"></div>
    <div style="position: absolute; top: 48px; left: 56px; right: 56px; display: flex; justify-content: space-between; {MONO} font-size: 10px; letter-spacing: 1.5px; color: var(--color-gray-mid);">
      <span>{DOC} · FIELD RECORD</span><span>ANNUAL EDITION · 2026</span>
    </div>
    <div style="position: absolute; top: 140px; left: 56px; right: 56px; display: flex; flex-direction: column; gap: 18px;">
      <img src="/images/branding/sh-logo-horizontal.png" alt="SteamHead — Make Great Things" style="width: 300px; display: block;">
      <div style="height: 6px; width: 140px; background: var(--color-yellow); flex-shrink: 0;"></div>
      <h1 class="fr-h" style="font-family: Montserrat, sans-serif; font-weight: 900; font-size: 62px; line-height: 1.0; color: var(--fr-paper); letter-spacing: -1px;">FIELD<br>RECORD<br><span style="color: var(--color-yellow);">2026</span></h1>
      <div style="{MONO} font-size: 13px; line-height: 1.7; color: var(--color-gray-mid); max-width: 320px;">One year of the SteamHead network, logged as it happened.<br>Classrooms, a runway, a faire and a summer — January to December.</div>
    </div>
    <div style="position: absolute; bottom: 210px; right: 48px; display: flex; flex-direction: column; gap: 14px; align-items: flex-end;">
      <div style="border: 2px solid var(--color-yellow); color: var(--color-yellow); {MONO} font-weight: 700; font-size: 11px; letter-spacing: 2px; padding: 8px 12px; transform: rotate(-4deg);">MAKE GREAT THINGS</div>
      <div style="{dark_stamp} transform: rotate(3deg);">ULLOA ★ 25 APR</div>
      <div style="{dark_stamp} transform: rotate(-2deg);">SUNSET ★ 24 AUG</div>
    </div>
    <div style="position: absolute; bottom: 110px; left: 56px; right: 56px; display: grid; grid-template-columns: 1fr 1fr 1fr; border-top: 2px solid rgba(247,245,238,0.4); border-bottom: 2px solid rgba(247,245,238,0.4);">
{chr(10).join(cells)}
    </div>
    <div style="position: absolute; bottom: 56px; left: 56px; {MONO} font-size: 10px; line-height: 1.8; color: var(--color-gray-mid);">JAN → RUNWAY → FAIRE → SUMMIT → SEMESTER → DEC</div>
  </div>

  <div class="fr-sheet" data-screen-label="How To Read This Log" style="width: 612px; height: 792px; background: var(--fr-paper); box-shadow: 0 12px 40px rgba(0,0,0,0.18); position: relative; overflow: hidden; flex: 0 0 auto; padding: 52px 56px 46px 56px; box-sizing: border-box;">
    {GRID}
    <div style="position: relative; display: flex; flex-direction: column; height: 100%; box-sizing: border-box;">
      <div style="{MONO} font-size: 10px; letter-spacing: 1.5px; color: var(--fr-muted);">ORIENTATION // THE ANNUAL EDITION</div>
      <h2 class="fr-h" style="font-family: Montserrat, sans-serif; font-weight: 900; font-size: 42px; line-height: 0.98; color: var(--fr-ink); margin-top: 10px;">HOW TO READ<br>THIS YEAR</h2>
      <div style="height: 6px; width: 140px; background: var(--color-yellow); flex-shrink: 0; margin-top: 16px;"></div>
      <div style="margin-top: 16px; font-size: 14px; line-height: 1.7; color: var(--color-dark);"><a href="/field-record/">SH-DOC/001</a> tells the whole story, 2011 to present {mark('S01', size=10)}. This record keeps one year: what the network did in 2026, entry by entry, from the notes people wrote at the time. Nothing goes in without a source, and no student is named.</div>
      <div style="display: flex; flex-direction: column; gap: 6px; margin-top: 14px;">
{legend_html}
      </div>
      <div style="border: 2px solid var(--fr-rule); padding: 12px 18px 13px; margin-top: 14px;">
        <div style="{MONO} font-size: 9px; letter-spacing: 1.5px; color: var(--fr-muted); margin-bottom: 8px;">CONTENTS</div>
        <div style="display: grid; grid-template-columns: 1fr auto; column-gap: 12px; row-gap: 2px; font-size: 12.1px; color: var(--color-dark); align-items: baseline;">
{contents_html}
        </div>
      </div>
      <div style="display: flex; justify-content: space-between; {MONO} font-size: 10px; color: var(--fr-muted); margin-top: auto;"><span>01</span><span>{DOC}</span></div>
    </div>
  </div>
  </div>
'''


# --------------------------------------------------------------------------
# Timeline: one lane per initiative, January to December.
# --------------------------------------------------------------------------
YEAR = 2026
LANES = [
    ('org', 'THE ORGANISATION'),
    ('earth', 'NEIGHBORHOOD EARTH'),
    ('ulloa', 'SFUSD · ULLOA'),
    ('sunset', 'SFUSD · SUNSET'),
    ('mfedu', 'MAKEFASHION EDU'),
]
LANE_COLOUR = {'org': '--color-yellow', 'earth': '--color-init-earth', 'ulloa': '--color-init-upgrade',
               'sunset': '--color-init-upgrade', 'mfedu': '--color-init-mfedu'}
# (lane, start, end or None, label, text, above?)
EVENTS = [
    ('mfedu', date(YEAR, 1, 30), date(YEAR, 3, 13), '30 JAN – 13 MAR',
     'Ulloa BSU builds American Icons; on the runway 25 Feb.', True),
    ('mfedu', date(YEAR, 2, 25), None, None, None, False),
    ('sunset', date(YEAR, 1, 16), None, 'JAN', 'Maker Mondays: open make at recess and lunch.', True),
    ('ulloa', date(YEAR, 4, 25), None, '25 APR', 'Ulloa Maker Faire: 34 activities, a student market.', True),
    ('earth', date(YEAR, 7, 1), date(YEAR, 7, 31), 'JULY',
     'Summer residency and the Maker Educators Summit.', True),
    ('org', date(YEAR, 8, 8), None, 'AUG', 'steamhead.space moves to the rebuilt site.', True),
    ('sunset', date(YEAR, 8, 24), date(YEAR, 10, 29), '24 AUG →',
     'A semester of motion: ten weeks, Grades 2–4.', False),
    ('sunset', date(YEAR, 10, 27), None, '27 OCT', 'Stop-motion week on OctoStudio.', True),
    ('org', date(YEAR, 12, 2), None, 'DEC', 'This record, SH-DOC/002.', False),
]
EVENT_SOURCES = [('S03', 'S02'), None, ('S05',), ('S04',), ('S07', 'S08'), ('S13',), ('S09',), ('S12',),
                 ('S01',)]


def x(d):
    """Position of a date across the chart, 2%..98%."""
    start = date(YEAR, 1, 1)
    return 2 + 96 * (d - start).days / 365


def timeline():
    lanes_html = '\n'.join(
        f'          <div style="flex: 1; display: flex; align-items: center; min-height: 0;">\n'
        f'            <div style="background: var({LANE_COLOUR[k]}); border: 2px solid var(--fr-rule); '
        f'padding: 5px 8px; {MONO} font-weight: 700; font-size: 8.5px; letter-spacing: 1px; '
        f'color: var(--fr-ink); white-space: nowrap;">{name}</div>\n          </div>'
        for k, name in LANES)
    months = [date(YEAR, m, 1) for m in range(1, 13)] + [date(YEAR + 1, 1, 1)]
    grid = '\n'.join(
        f'          <div style="position: absolute; left: {x(m):.2f}%; top: 0; bottom: 0; width: 1px; '
        f'background: rgba(58,58,58,{0.20 if m.month in (1, 7) else 0.09});"></div>' for m in months)
    axis = []
    for m in months[:12]:
        mid = m.replace(day=15)
        axis.append(f'          <div style="position: absolute; left: {x(mid):.2f}%; top: 0; transform: '
                    f'translateX(-50%); {MONO} font-size: 9px; letter-spacing: 0.5px; color: var(--fr-ink); '
                    f'font-weight: {700 if m.month in (1, 7) else 400};">{m.strftime("%b").upper()}</div>')
    rows = []
    for k, _ in LANES:
        parts = []
        colour = LANE_COLOUR[k]
        for (lane, start, end, label, text, above), sid in zip(EVENTS, EVENT_SOURCES):
            if lane != k:
                continue
            left = x(start)
            if end:
                parts.append(f'            <div style="position: absolute; left: {left:.2f}%; width: '
                             f'{x(end) - left:.2f}%; top: 50%; transform: translateY(-50%); height: 11px; '
                             f'background: var({colour}); border: 2px solid var(--fr-rule); '
                             f'box-sizing: border-box;"></div>')
            parts.append(f'            <div style="position: absolute; left: {left:.2f}%; top: 50%; '
                         f'transform: translate(-50%,-50%); width: 13px; height: 13px; border-radius: 50%; '
                         f'background: var({colour}); border: 2.5px solid var(--fr-rule); box-sizing: border-box; '
                         f'box-shadow: 0 0 0 2.5px var(--fr-paper);"></div>')
            if label is None:
                continue
            side = 'bottom' if above else 'top'
            gap = 'margin-bottom' if above else 'margin-top'
            shift, align = ('0', 'left') if left < 12 else (('-100%', 'right') if left > 86 else ('-50%', 'left'))
            parts.append(f'            <div style="position: absolute; left: {left:.2f}%; {side}: 50%; '
                         f'{gap}: 8px; width: 1px; height: 11px; background: rgba(58,58,58,0.45);"></div>')
            parts.append(f'''            <div style="position: absolute; left: {left:.2f}%; {side}: 50%; {gap}: 19px; transform: translateX({shift}); width: 150px; text-align: {align};">
              <div style="{MONO} font-weight: 700; font-size: 8.5px; letter-spacing: 1px; color: var(--fr-muted);">{label} <span style="color: var(--fr-violet);">{src(*sid)}</span></div>
              <div style="font-family: Montserrat, sans-serif; font-weight: 800; font-size: 10.5px; line-height: 1.32; color: var(--fr-ink); text-wrap: pretty;">{text}</div>
            </div>''')
        rows.append('          <div style="flex: 1; position: relative; min-height: 0;">\n'
                    + '\n'.join(parts) + '\n          </div>')
    return f'''<!-- ============ THE YEAR, CHARTED ============ -->
  <div class="fr-sheet" data-screen-label="Timeline 2026" style="width: 1224px; height: 792px; background: var(--fr-paper); box-shadow: 0 12px 40px rgba(0,0,0,0.18); position: relative; overflow: hidden; flex: 0 0 auto; padding: 50px 56px 46px 56px; box-sizing: border-box;">
    {GRID}
    {GUTTER}
    <div style="position: relative; display: flex; flex-direction: column; height: 100%;">
      <div style="display: flex; justify-content: space-between; align-items: flex-end;">
        <div>
          <div style="{MONO} font-size: 10px; letter-spacing: 1.5px; color: var(--fr-muted);">CHART 01 // TWELVE MONTHS, IN ORDER</div>
          <h2 class="fr-h" style="font-family: Montserrat, sans-serif; font-weight: 900; font-size: 34px; line-height: 1.0; color: var(--fr-ink); margin-top: 6px;">THE YEAR, CHARTED</h2>
        </div>
        <div style="{MONO} font-size: 10px; line-height: 1.6; color: var(--color-dark); text-align: right; max-width: 360px;">2026, lane by lane. Dots are days; bars run for as long as a thing ran. Items still waiting for a source are held in the Field Addenda.</div>
      </div>
      <div style="display: flex; gap: 16px; flex: 1; margin-top: 26px; min-height: 0;">
        <div style="width: 148px; flex: 0 0 auto; display: flex; flex-direction: column; padding-bottom: 24px;">
{lanes_html}
        </div>
        <div style="flex: 1; position: relative; min-width: 0; display: flex; flex-direction: column;">
          <div style="position: absolute; left: 0; right: 0; top: 0; bottom: 24px; pointer-events: none;">
{grid}
          </div>
{chr(10).join(rows)}
          <div style="height: 24px; position: relative; flex: 0 0 auto; border-top: 2px solid var(--fr-rule); padding-top: 6px; box-sizing: border-box;">
{chr(10).join(axis)}
          </div>
        </div>
      </div>
      <div style="display: flex; justify-content: space-between; {MONO} font-size: 10px; color: var(--fr-muted); margin-top: 14px;"><span>02</span><span>{DOC}</span><span>THE YEAR, CHARTED · 03</span></div>
    </div>
  </div>
'''


# --------------------------------------------------------------------------
# Chapter spreads
# --------------------------------------------------------------------------
def american_icons():
    c = '--color-init-mfedu'
    left = '\n'.join([
        eyebrow('MAKEFASHION EDU // PROJECT: ULLOA BSU', 'PROJECT LOG', 'LOC: SAN FRANCISCO · JAN–MAR'),
        headline(['AMERICAN', 'ICONS'], c, 48),
        para('Ulloa Elementary’s Black Student Union set its own brief: show <strong>“American Excellence”</strong> — '
             'on an outfit and on umbrellas, with lights if there was time. Two fifth-grade BSU members led it, '
             'meeting on Fridays from 30 January. ' + mark('S03')),
        para('Week one was purpose: what it means to advocate and to inspire, and how a runway could do both. '
             'Then the short version of a long process — pick one idea, design, make, take feedback, iterate. '
             'The working question by week three: <em>how do we use the lights to express the excellence — '
             'colour, tempo?</em> Then music, posters, MC lines, a running order and rehearsal. ' + mark('S03')),
        para('On 25 February it walked at the upper grades’ Black History Month assembly as '
             '<strong>American Icons</strong>: a runway celebration of Black history, where powerful words met '
             'powerful art. ' + mark('S02', 'S03') + ' The plan closed on 13 March with a celebration and '
             'the obvious next question: what do we want to do next year? ' + mark('S03')),
        folio_left(4),
    ])
    right = '\n'.join([
        '      <div style="display: flex; gap: 14px; flex: 1; min-height: 0;">',
        frame('FIG. 04-A', c, img='/images/field-record/american-icons-gavel.webp',
              alt='A student in a black robe trimmed with blue lights, holding a gavel',
              credit='MakeFashion Edu · American Icons 2026'),
        frame('FIG. 04-B', c, img='/images/field-record/american-icons-runway.webp',
              alt='Three students in their American Icons outfits, with light-up trims',
              credit='MakeFashion Edu · American Icons 2026'),
        '      </div>',
        figure_caption('FIG. 04-A/B — American Icons, Ulloa Elementary BSU, 2026. Published by MakeFashion Edu; '
                       'media releases cover every student pictured. ' + mark('S02', size=10)),
        tally('AMERICAN ICONS', [('4', 'FRIDAYS TO SHOWTIME'), ('2', 'STUDENT LEADS'), ('1', 'ASSEMBLY RUNWAY'),
                                 ('25 FEB', 'SHOWTIME')], ['S03']),
        folio_right('MAKEFASHION EDU', 5),
    ])
    return '<!-- ============ AMERICAN ICONS ============ -->\n' + spread('American Icons', left, right)


def maker_faire():
    c = '--color-init-upgrade'
    left = '\n'.join([
        eyebrow('SYSTEM UPGRADE // PROJECT: SFUSD · ULLOA', 'PROJECT LOG', 'LOC: ULLOA ELEMENTARY · 25 APR'),
        headline(['A WHOLE', 'SCHOOL,', 'ONE SATURDAY'], c),
        para('Saturday 25 April: the Ulloa Maker Faire. Set-up at ten, two hours of booths from eleven, clean-up '
             'at one. The sign-up sheet logged <strong>34 activities and exhibits</strong> across the cafeteria, '
             'gym, balcony, hallways and library, zoned so the bubble wands and the lip-balm table landed in the '
             'quiet zone. ' + mark('S04')),
        para('Most of it was student-run. Kindergarten and first grade ran seed-slide and circuit tables. Third graders '
             'taught lip-balm ethnobotany and ran a sew-a-bag station. Second graders hosted make-your-own '
             'Artemis II rockets; fifth graders showed Scratch games, a science fair and the first edition of a student newspaper, '
             '<em>What Sparks a Revolution?</em> The makerspace crew ran ramp-and-roll cars, a cardboard arcade '
             'and a trellis build for the planters. ' + mark('S04')),
        para('In the hallway, the <strong>Shark Shop</strong>: nine student businesses, each with a signed shop '
             'agreement and a business plan, selling cup phones, keychains, fidget boards and hand-made flowers. '
             'Student government ran the currency exchange. ' + mark('S04')),
        folio_left(6),
    ])
    right = '\n'.join([
        '      <div style="display: flex; flex-direction: column; gap: 14px; flex: 1; min-height: 0;">',
        frame('FIG. 06-A', c, caption='NO CLEARED PHOTO YET<br>Maker Faire, gym and cafeteria'),
        '      </div>',
        figure_caption('FIG. 06-A — Reserved for a photo whose media releases have been checked. Until one is '
                       'cleared, this frame stays empty.'),
        tally('ULLOA MAKER FAIRE', [('34', 'ACTIVITIES SIGNED UP'), ('9', 'SHARK SHOPS'), ('K–5', 'GRADES HOSTING'),
                                    ('2 HRS', 'OF BOOTHS')], ['S04']),
        '      <div style="display: flex; gap: 14px; align-items: center;">',
        '        ' + stamp('ULLOA ★ 25 APR 2026', -3),
        f'        <div style="font-size: 12px; line-height: 1.55; color: var(--color-dark);">The '
        f'SFUSD chapter, year four. {mark("S01", size=10)}</div>',
        '      </div>',
        folio_right('SYSTEM UPGRADE', 7),
    ])
    return '<!-- ============ ULLOA MAKER FAIRE ============ -->\n' + spread('Ulloa Maker Faire', left, right)


def summer():
    c = '--color-init-earth'
    protocols = ['Open Space', 'Lean Coffee', 'World Café', 'Fishbowl', 'Birds of a Feather', 'Problem Clinic',
                 'Lightning Talks', 'Gallery Walk', 'Affinity Mapping', 'Dot Voting', '1-2-4-All',
                 'Appreciative Inquiry', 'Future Back', 'Start / Stop / Keep / Change', 'Silent Brainwriting',
                 'Design Studio', 'Hack Session', 'Campfire Reflection']
    chips = ''.join(
        f'<span style="display: inline-block; border: 1.5px solid var(--fr-rule); padding: 3px 7px; '
        f'margin: 0 5px 5px 0; {MONO} font-size: 9px; color: var(--fr-ink); background: var(--fr-paper-light);">'
        f'{p}</span>' for p in protocols)
    left = '\n'.join([
        eyebrow('NEIGHBORHOOD EARTH // VISIT: SUMMER RESIDENCY', 'PROJECT LOG', 'LOC: BLUE HOUSE · JULY'),
        headline(['SUMMER IN', 'THE FIELD'], c),
        para('July at Blue House was part workshop, part work party. One participant flew the drone over the '
             'site, then taught everyone else to fly it. Another ran an instructional on air-pressure tools. '
             'Volunteers took on the yard work, and a weeding project started for fire safety, following the '
             'county’s recommendations. ' + mark('S07')),
        para('The <strong>Maker Educators Summit</strong> ran as an unconference. Participants decided how to run '
             'each session from a protocol booklet of eighteen formats. ' + mark('S07', 'S08') + ' A reflection '
             'workbook drafted for the summit sets out three steps: understand the future, understand ourselves, '
             'design practical actions. ' + mark('S08')),
        para('The notes are frank about why it worked: these were people who had been with SteamHead for some '
             'time and could facilitate on the fly. ' + mark('S07')),
        folio_left(8),
    ])
    right = '\n'.join([
        f'      <div style="{MONO} font-size: 10px; letter-spacing: 1.5px; color: var(--fr-muted);">'
        f'FIG. 08-A // THE PROTOCOL BOOKLET {src("S08")}</div>',
        f'      <div style="border: 2px solid var(--fr-rule); padding: 14px 14px 9px; background: var(--fr-paper);">'
        f'{chips}</div>',
        frame('FIG. 08-B', c, caption='NO PHOTO — BY REQUEST<br>Several participants asked not to be '
              'photographed or named.<br>This spread has neither, by design.'),
        tally('SUMMER 2026', [('18', 'PROTOCOLS ON OFFER'), ('3', 'REFLECTION STEPS'), ('0', 'NAMES PRINTED')],
              ['S07', 'S08']),
        folio_right('NEIGHBORHOOD EARTH', 9),
    ])
    return '<!-- ============ SUMMER IN THE FIELD ============ -->\n' + spread('Summer in the Field', left, right)


def sunset_motion():
    c = '--color-init-upgrade'
    left = '\n'.join([
        eyebrow('SYSTEM UPGRADE // PROJECT: SFUSD · SUNSET', 'PROJECT LOG', 'LOC: SUNSET ELEMENTARY · FALL'),
        headline(['A SEMESTER', 'OF MOTION'], c),
        para('Spring at Sunset had been open make — <strong>Maker Mondays</strong> at recess and lunch '
             + mark('S05') + ' — and the SHTeam Labs hexagon challenges. ' + mark('S06') + ' In the autumn '
             'the makerspace ran one subject for ten weeks, for every second, third and fourth grader: '
             '<strong>motion</strong>. Things that roll, then mechanisms, then motors, then movement on a screen, '
             'frame by frame. James taught all three grades, solo. ' + mark('S09')),
        para('Day one, Monday 24 August, was the first time the Grade 2 <strong>Rollers</strong> lesson had ever '
             'run — and it was rebuilt twice that day, between back-to-back classes. The first class ignored the paper tubes and '
             'built ramp obstacle courses. The second had the recycled tubes held back, and made their own. The '
             'third got a race with two prizes, <em>fastest tube</em> and <em>slowest tube</em>, and that is the '
             'version Grades 3 and 4 got that week. ' + mark('S10')),
        folio_left(10),
    ])
    right = '\n'.join([
        f'      <div style="{MONO} font-size: 10px; letter-spacing: 1.5px; color: var(--fr-muted);">'
        f'FROM THE TEACHING JOURNAL // WHAT THE NOTES KEEP</div>',
        card('Make one faster than the other.',
             '“Make one X faster than another X” was the prompt that worked: a comparison built into the task, '
             'at table level, so students had to change the design rather than pick a winner. '
             + mark('S10', size=10), 'FINDING', 3),
        card('A mistake, left in.',
             'Weight was taught as what makes a roller faster. It isn’t: weight cancels out, and what matters is '
             'where the mass sits. The journal kept the error, and it became the standing correction for every '
             'later class. ' + mark('S10', size=10), 'CORRECTED', -3),
        card('Scissors at the tables.',
             'No incidents in any section. The planned scissor station was retired from the lesson. '
             + mark('S10', size=10), 'RETIRED', 4),
        tally('SUNSET, FALL', [('3', 'GRADES (2–4)'), ('8', 'SECTIONS A WEEK'), ('~200', 'STUDENTS A WEEK, APPROX.'),
                               ('10', 'WEEKS')], ['S09']),
        folio_right('SYSTEM UPGRADE', 11),
    ])
    return '<!-- ============ SUNSET: A SEMESTER OF MOTION ============ -->\n' + spread(
        'Sunset — A Semester of Motion', left, right)


def sunset_weeks():
    c = '--color-init-upgrade'
    plan = [
        (1, 'Rollers', 'Rollers', 'Rollers'),
        (2, 'Mood Wheels', 'Mood Wheels', 'Choice Wheels'),
        (3, 'Workstation Buildout', 'Workstation Buildout', 'Workstation Buildout'),
        (4, 'Automata, part 1', 'Automata, part 1', 'Automata, part 1'),
        (5, 'Automata, part 2', 'Automata, part 2', 'Automata, part 2'),
        (6, 'TT Motor Vehicles', 'TT Motor Vehicles', 'TT Motor Vehicles'),
        (7, 'BeeBot maps', 'BeeBot maps', 'TinkerCAD intro'),
        (8, 'OctoStudio walk loops', 'OctoStudio walk loops', 'TinkerCAD buttons'),
        (9, 'OctoStudio sound boards', 'OctoStudio sound boards', 'TinkerCAD Sim Lab'),
        (10, 'OctoStudio stop motion', 'OctoStudio stop motion', 'Adobe Express posters'),
    ]
    cell = (f'padding: 5px 8px; border-top: 1px solid rgba(58,58,58,0.25); font-size: 11px; '
            f'color: var(--color-dark);')
    head = (f'padding: 6px 8px; background: var(--fr-rule); color: var(--fr-paper); {MONO} font-size: 9px; '
            f'letter-spacing: 1.5px;')
    rows = '\n'.join(
        f'          <div style="{cell} {MONO} font-weight: 700; color: var(--fr-violet);">{w:02d}</div>'
        f'<div style="{cell}">{a}</div><div style="{cell}">{b}</div><div style="{cell}">{g4}</div>'
        for w, a, b, g4 in plan)
    left = '\n'.join([
        eyebrow('SYSTEM UPGRADE // FIG. 12-A: THE PLAN', None, 'LOC: SUNSET · 24 AUG → 29 OCT'),
        headline(['TEN WEEKS,', 'THREE GRADES'], c, 36),
        f'      <div style="border: 2px solid var(--fr-rule); background: var(--fr-paper-light); display: grid; '
        f'grid-template-columns: 34px 1fr 1fr 1fr;">\n'
        f'          <div style="{head}">WK</div><div style="{head}">GRADE 2 · MON</div>'
        f'<div style="{head}">GRADE 3 · TUE</div><div style="{head}">GRADE 4 · THU</div>\n{rows}\n      </div>',
        figure_caption('FIG. 12-A — The autumn plan: roll, crank, drive, then program and animate. ' + mark('S09', size=10)),
        folio_left(12),
    ])
    right = '\n'.join([
        para('<strong>Week two</strong>, Mood Wheels: a paper wheel turning inside an envelope, so one feeling '
             'shows through a window at a time. The morning class’s list of emotions stayed on the board, and the '
             'next two classes argued with it — adding machines and animals. It was the first time in this '
             'programme that a piece of classroom work travelled between sections. ' + mark('S11'), 13),
        para('The plan said build several spinners. Most students built one bad one and fixed it until it spun '
             'true, which taught the centre of rotation better than the plan would have. ' + mark('S11'), 13),
        para('<strong>Weeks four to six</strong>: hand-crank cardboard automata, then two-wheeled motor vehicles '
             'with cardboard wheels on 3D-printed adapters — each carrying a stuffed-animal passenger. Grade 4 went '
             'on to TinkerCAD and printed the wearable buttons they designed. ' + mark('S09'), 13),
        para('<strong>Week ten</strong>, 27 October: stop-motion animation on iPads with OctoStudio, for three '
             'third-grade classes; the second graders had done it the day before. ' + mark('S12'), 13),
        frame('FIG. 12-B', c, caption='NO PHOTOS — A KNOWN GAP<br>No photographs were taken of these sessions.<br>'
              'The work went home; these notes are the record.', flex='1 1 0'),
        folio_right('SYSTEM UPGRADE', 13),
    ])
    return '<!-- ============ SUNSET: TEN WEEKS ============ -->\n' + spread('Sunset — Ten Weeks', left, right)


def addenda():
    left = '\n'.join([
        f'      <div style="{MONO} font-size: 10px; letter-spacing: 1.5px; color: var(--fr-muted);">'
        f'FIELD ADDENDA // A LIVING DOCUMENT</div>',
        headline(['HOW TO ADD', 'TO THIS', 'YEAR'], '--color-yellow'),
        para('This edition is behind by at least a few great things. Some 2026 entries are logged but not yet '
             'verified; they wait on the opposite page, unnamed, until they have a source.'),
        '      <div style="display: flex; flex-direction: column; gap: 12px;">',
        *[f'''        <div style="display: flex; gap: 14px;">
          <div style="font-family: Montserrat, sans-serif; font-weight: 900; font-size: 22px; color: var(--color-coral); width: 34px; flex: 0 0 auto;">{n}</div>
          <div style="font-size: 13px; line-height: 1.65; color: var(--color-dark);"><strong>{t}</strong> {d}</div>
        </div>''' for n, t, d in [
            ('01', 'Log it.', 'Send the who / what / where / when and a source to the team — a post, a photo with '
                              'releases checked, or the notes you wrote at the time.'),
            ('02', 'Verify.', 'Someone who was there confirms it, and it gets an [S##] mark. Unconfirmed is fine; '
                              'unsourced does not print.'),
            ('03', 'Print.', 'The web edition updates when an entry is verified. Students are never named.'),
        ]],
        '      </div>',
        folio_left(14),
    ])
    right = '\n'.join([
        f'      <div style="{MONO} font-size: 10px; letter-spacing: 1.5px; color: var(--fr-muted);">'
        f'FIELD ADDENDA // HELD FOR VERIFICATION</div>',
        reserved_card(), reserved_card(), reserved_card(),
        f'      <div style="text-align: right; {MONO} font-size: 10px; color: var(--fr-muted);">FIELD ADDENDA · 15</div>',
    ])
    return '<!-- ============ FIELD ADDENDA ============ -->\n' + spread('Field Addenda', left, right)


def sources_spread():
    def row(i, sid, body):
        bg = 'rgba(124,77,232,0.045)' if i % 2 else 'transparent'
        return (f'        <div id="book-{sid.lower()}" style="display: flex; gap: 10px; align-items: baseline; '
                f'padding: 3px 6px; background: {bg};"><div style="{MONO} font-weight: 700; font-size: 9.5px; '
                f'color: var(--fr-violet); width: 34px; flex: 0 0 auto;">{sid}</div><div style="flex: 1; '
                f'font-size: 11px; line-height: 1.45; color: var(--color-dark); text-wrap: pretty;">{body}</div></div>')
    half = (len(SOURCES) + 1) // 2
    col = lambda items, off: '\n'.join(row(i + off, s, b) for i, (s, b) in enumerate(items))
    left = '\n'.join([
        f'      <div style="{MONO} font-size: 10px; letter-spacing: 1.5px; color: var(--fr-muted);">'
        f'SOURCES // EVERY CLAIM HAS A PAPER TRAIL</div>',
        f'      <h2 class="fr-h" style="font-family: Montserrat, sans-serif; font-weight: 900; font-size: 30px; '
        f'color: var(--fr-ink);">SOURCES <span style="color: var(--color-coral);">S01–S{len(SOURCES):02d}</span></h2>',
        para('Internal records are files in the SteamHead Projects drive. They are cited so the claim can be '
             'checked, not linked, because they are private. Full entries: '
             f'<a href="{SOURCES_URL}">steamhead.space/field-record/2026/sources</a>.', 12),
        '      <div style="display: flex; flex-direction: column;">',
        col(SOURCES[:half], 0),
        '      </div>',
        folio_left(16),
    ])
    right = '\n'.join([
        '      <div style="display: flex; flex-direction: column; margin-top: 86px;">',
        col(SOURCES[half:], half),
        '      </div>',
        folio_right('SOURCES', 17),
    ])
    return '<!-- ============ SOURCES ============ -->\n' + spread('Sources', left, right)


def back_cover():
    return f'''<!-- ============ BACK COVER ============ -->
  <div class="fr-sheet" data-screen-label="Back Cover" style="width: 612px; height: 792px; background: var(--color-black); box-shadow: 0 12px 40px rgba(0,0,0,0.25); position: relative; overflow: hidden; flex: 0 0 auto;">
    {GRID_DARK}
    <div style="position: absolute; inset: 20px; border: 2px solid rgba(247,245,238,0.35);"></div>
    <div style="position: absolute; top: 110px; left: 0; right: 0; display: flex; flex-direction: column; align-items: center; gap: 30px;">
      <img src="/images/branding/sh-logo-horizontal.png" alt="SteamHead — Make Great Things" style="width: 220px; display: block;">
      <div style="width: 280px; height: 1px; background: rgba(247,245,238,0.35);"></div>
      <div style="text-align: center; max-width: 400px;">
        <div style="{MONO} font-size: 12.5px; line-height: 2.0; color: var(--color-gray-mid);">A year is a short record<br>and this one is still being written.<br><br>If you were there and it isn’t here,<br>the addenda are waiting for you.</div>
      </div>
    </div>
    <div style="position: absolute; bottom: 150px; left: 0; right: 0; display: flex; justify-content: center;">
      <div style="border: 2px solid var(--color-yellow); color: var(--color-yellow); {MONO} font-weight: 700; font-size: 11px; letter-spacing: 2px; padding: 10px 16px; transform: rotate(-4deg);">MAKE GREAT THINGS</div>
    </div>
    <div style="position: absolute; bottom: 52px; left: 56px; right: 56px; text-align: center; {MONO} font-size: 9.5px; line-height: 1.8; color: var(--fr-muted-dark);">SteamHead is a 501(c)(3) nonprofit · Public charity in California since 2018 · EIN 82-4533355<br>steamhead.space · {DOC} · Annual edition, 2026</div>
  </div>
'''


def main():
    parts = [
        '<!-- GENERATED by tools/field-record/build_2026.py. Do not edit by hand:\n'
        '     change the copy in that script and re-run. -->\n',
        cover_pair(), timeline(), american_icons(), maker_faire(), summer(),
        sunset_motion(), sunset_weeks(), addenda(), sources_spread(), back_cover(),
    ]
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, 'book.html'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(parts))
    with open(os.path.join(OUT_DIR, 'sources.json'), 'w', encoding='utf-8') as f:
        json.dump([{'id': i, 'html': h} for i, h in SOURCES], f, ensure_ascii=False, indent=1)
        f.write('\n')
    print(f'wrote {os.path.relpath(OUT_DIR, ROOT)}/book.html and sources.json')


if __name__ == '__main__':
    main()
