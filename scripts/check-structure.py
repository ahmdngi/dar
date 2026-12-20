#!/usr/bin/env python3
"""Structure gate: compare each viewer against its SOURCE PDF, element by element.

scripts/check-coverage.py measures EN word counts against paper.pdf. That cannot
see a dropped table, a dropped section, a missing figure caption or a lost
equation, because those change the word count very little. This gate compares
STRUCTURE instead, per papers/<slug>/ (index.html + paper.pdf), source PDF text
against the EN lang-content block of the viewer:

  1. section headings — numbered headings in the PDF body (text cut at the last
     standalone REFERENCES line, case-insensitive, because IEEE prints
     REFERENCES) vs <h2>/<h3> headings in the viewer. Flag when the viewer has
     fewer than pdf_headings - max(3, 25% of pdf_headings).
  2. tables — distinct `Table N.` captions in the PDF vs the viewer (max of its
     <table> tags and distinct `Table N` numbers). Flag on any shortfall.
  3. figure captions — `Figure N.` occurrences in the PDF vs `Fig(ure)? N`
     occurrences in the viewer. Flag below 80% of the PDF count (raster-only
     figures are legitimately caption-only).
  4. equation tags — `(N)` at end of line in the PDF vs `(N)` occurrences in the
     viewer. Flag when the viewer has fewer than half.
  5. Arabic length — AR block words / EN block words. Flag below 0.55: parity
     counts <p> elements, not words, so a truncated Arabic translation passes it.

Calibration notes (measured over the 416-paper corpus, 2026-08; the naive forms
of these rules are not credible, hence the adjustments):

  * Headings: the bare spec regex `^\\s*(\\d{1,2})(\\.\\d{1,2})*\\.?\\s+[A-Z]`
    matches across newlines, so it eats affiliation lines ("1\\nADAPT Centre..."),
    dates ("22 November 2023") and table cells ("7 B/32 B") — with raw <h2>/<h3>
    counts it flags 272/416 papers. Headings are therefore required on one line,
    with a >= 2-word title not starting with a month or a digit, deduplicated
    (running heads repeat them). Only depth <= 2 counts toward the PDF total:
    viewers legitimately fold level-3 headings into sub-headings or lead-ins.
    IEEE papers number sections in roman numerals (I. INTRODUCTION) with lettered
    subsections (A. MOTIVATION...), which the digit regex finds none of; distinct
    roman/letter titles are added. On the viewer side, boilerplate <h2>s
    (Abstract, Keywords, back-matter) are excluded, and a heading that folds a
    subsection into its parent ("2. Related Work — 2.1. Transformer Architecture")
    is credited with both. Flat tolerance 2 is replaced by max(3, 25%) because
    residual extraction noise (headings split across lines, enumeration lists)
    scales with paper length. With these adjustments 37/416 flag, and spot checks
    show real flattening (e.g. viewers keeping the level-1 sections only) and
    genuinely condensed viewers, not extraction noise.
  * Tables: PDF `Table N.` occurrences run ~2x the distinct count (caption plus
    in-text references), and most viewers render tables as divs, not <table>
    (median <table> count is 0) — an occurrence-vs-tag comparison flags 342/416.
    Distinct caption numbers on both sides flag 8/416 at tolerance 0.

This is a REPORT gate: it edits no viewer and has no allowlist. A mismatch is a
finding to report, not to suppress. Exit 1 if any paper is flagged, else 0.

Usage:
  /usr/bin/python3 scripts/check-structure.py <slug> [<slug> ...]
  /usr/bin/python3 scripts/check-structure.py --all
  /usr/bin/python3 scripts/check-structure.py --all --json

--json writes a machine-readable dump to /root/user-notes/dar-structure.json.

Needs PyMuPDF, which lives in the SYSTEM python (/usr/bin/python3).
"""
import html
import json
import os
import re
import sys
import warnings

warnings.filterwarnings('ignore')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPERS = os.path.join(ROOT, 'papers')
JSON_OUT = '/root/user-notes/dar-structure.json'

AR_MIN = 0.55
FIG_MIN_FRACTION = 0.8

SCRIPT_STYLE = re.compile(r'<script.*?</script>|<style.*?</style>', re.S | re.I)
TAG_RE = re.compile(r'<div\b[^>]*>|</div\s*>', re.I)

HEADING_BOILERPLATE = {
    'abstract', 'keywords', 'index terms', 'references',
    'acknowledgments', 'acknowledgement', 'acknowledgements',
    'author contributions', 'funding', 'conflicts of interest',
    'conflict of interest', 'data availability', 'data availability statement',
    'abbreviations', 'appendix', 'appendices', "publisher's note",
    'publishers note', 'supplementary materials',
    'institutional review board statement', 'informed consent statement',
}
MONTHS = {'January', 'February', 'March', 'April', 'May', 'June', 'July',
          'August', 'September', 'October', 'November', 'December'}


def lang_block(raw, lang):
    """Inner HTML of the <div class="lang-content <lang> ..."> block, by div depth.

    Same extraction as scripts/check-coverage.py: the audit found that splitting
    at the first `</div>` cut the block short whenever a nested div (a table
    wrapper, say) appeared inside it.
    """
    open_tag = re.search(r'<div[^>]*class="lang-content %s[^"]*"[^>]*>' % lang, raw)
    if not open_tag:
        return ''
    start = open_tag.end()
    skip = [(m.start(), m.end()) for m in SCRIPT_STYLE.finditer(raw)]
    depth, i = 1, start
    while depth > 0:
        m = TAG_RE.search(raw, i)
        if not m:
            break
        if any(a <= m.start() < b for a, b in skip):
            i = m.end()
            continue
        depth += 1 if m.group(0).lower().startswith('<div') else -1
        i = m.end()
    inner = raw[start:i]
    cut = inner.rfind('</div>')
    return inner[:cut] if cut != -1 else inner


def block_text(segment):
    """Plain text of an HTML block: scripts/styles stripped, tags -> spaces."""
    seg = SCRIPT_STYLE.sub(' ', segment)
    return html.unescape(re.sub(r'<[^>]+>', ' ', seg))


def block_words(segment):
    return len(block_text(segment).split())


def pdf_body(text):
    """PDF text up to the LAST standalone REFERENCES line (case-insensitive).

    IEEE prints REFERENCES in caps; other publishers print References. Taking the
    last match avoids cutting at an earlier in-body mention, and taking any match
    at all avoids counting the reference list's numbered entries as headings.
    """
    cuts = [m.start() for m in re.finditer(r'^\s*REFERENCES\s*$', text, re.M | re.I)]
    return (text[:cuts[-1]] if cuts else text), len(cuts)


def _title_ok(title):
    words = title.split()
    if len(words) < 2:
        return False
    if words[0].strip('.,') in MONTHS:
        return False
    if re.match(r'\d', words[0]):
        return False
    # Affiliations, footnotes and numbered lists also begin with a number at line start.
    # Requiring a clean title cut heading flags from 37 to 28 across 416 papers while still
    # catching the real case (a rebuilt viewer that dropped its 1.1/1.2/1.2.x subsections).
    if re.search(r'\b\d{4,6}\b', title):        # postal codes, page ranges, years
        return False
    if ',' in title and re.search(r'\d', title):  # "1 School of ..., Guangzhou 510725, China"
        return False
    if title.rstrip().endswith(';'):
        return False
    return True


def pdf_headings(body):
    """(total, digit_le2, digit_all, roman_distinct, letter_distinct) for the body.

    See the calibration note in the module docstring: one-line numbered headings
    only, deduplicated, depth <= 2 for the comparison total, plus distinct IEEE
    roman-numeral section titles and lettered subsection titles.
    """
    seen = set()
    digit_le2 = digit_all = 0
    for m in re.finditer(r'^\s*(\d{1,2}(?:\.\d{1,2})*)\.?[ \t]+([A-Z][^\n]*)$',
                         body, re.M):
        num, title = m.group(1), m.group(2).strip()
        if not _title_ok(title):
            continue
        key = re.sub(r'\s+', ' ', num + ' ' + title).lower()
        if key in seen:
            continue
        seen.add(key)
        digit_all += 1
        if num.count('.') + 1 <= 2:
            digit_le2 += 1

    roman = set()
    for m in re.finditer(r'^\s*[IVX]{1,4}\.?[ \t]+([A-Z][^\n]{2,80})$', body, re.M):
        title = re.sub(r'\s+', ' ', m.group(1)).strip()
        if _title_ok(title):
            roman.add(title.lower())

    letters = set()
    for m in re.finditer(r'^\s*[A-Z]\.[ \t]+([A-Z][^\n]{2,80})$', body, re.M):
        title = re.sub(r'\s+', ' ', m.group(1)).strip()
        if not _title_ok(title):
            continue
        if re.match(r'^[A-Z]\.\s', title):        # author initials / running head
            continue
        if title.split()[1].endswith('.'):        # journal abbrev, e.g. "Mar. Sci."
            continue
        if 'doi.org' in title.lower():
            continue
        letters.add(title.lower())

    return digit_le2 + len(roman) + len(letters), digit_le2, digit_all, len(roman), len(letters)


def viewer_headings(en_html):
    """(count, raw_tag_count, merged_credit) for <h2>/<h3> in the EN block.

    Boilerplate headings (Abstract, Keywords, back-matter) are not body sections
    and are excluded; a folded subsection ("2. Related Work — 2.1. ...") counts
    as the extra heading it carries.
    """
    texts = [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', m))).strip()
             for m in re.findall(r'<h[23][^>]*>(.*?)</h[23]>', en_html, re.S | re.I)]
    count = merged = 0
    for t in texts:
        low = t.lower().rstrip(':')
        if low in HEADING_BOILERPLATE or low.startswith(
                ('abstract', 'keywords', 'index terms')):
            continue
        count += 1
        merged += len(re.findall(
            r'[—–]\s*(?:\d{1,2}(?:\.\d{1,2})*\.|[IVX]{1,4}\.|[A-Z]\.)\s+', t))
    return count + merged, len(texts), merged


def measure(slug, fitz):
    """All five measures for one paper, plus its flag list."""
    pdir = os.path.join(PAPERS, slug)
    viewer = os.path.join(pdir, 'index.html')
    pdf = os.path.join(pdir, 'paper.pdf')
    rec = {'slug': slug, 'status': 'ok', 'error': None, 'flags': []}
    try:
        if not os.path.isfile(viewer):
            raise ValueError('no index.html')
        if not os.path.isfile(pdf):
            raise ValueError('no paper.pdf')
        raw = open(viewer, encoding='utf-8', errors='ignore').read()
        en_html = lang_block(raw, 'en')
        ar_html = lang_block(raw, 'ar')
        en_text = block_text(en_html)
        en_words = len(en_text.split())
        ar_words = block_words(ar_html)

        doc = fitz.open(pdf)
        pdf_text = ''.join(p.get_text() for p in doc)
        doc.close()
        if not pdf_text.split():
            raise ValueError('paper.pdf has no text layer')
        body, refs_cuts = pdf_body(pdf_text)
    except Exception as exc:
        rec['status'] = 'error'
        rec['error'] = str(exc)[:120]
        rec['flags'] = ['error']
        return rec

    pdf_head, dig_le2, dig_all, roman_n, letter_n = pdf_headings(body)
    view_head, view_head_raw, view_merged = viewer_headings(en_html)

    pdf_tab_numbers = set(re.findall(r'\bTable\s+(\d+)\s*\.', body))
    pdf_tab_occ = len(re.findall(r'\bTable\s+\d+\s*\.', body))
    view_tab_tags = en_html.lower().count('<table')
    view_tab_numbers = set(re.findall(r'\bTable\s+(\d+)\b', en_text, re.I))
    view_tables = max(view_tab_tags, len(view_tab_numbers))

    pdf_figs = len(re.findall(r'\bFigure\s+\d+\s*\.', body, re.I))
    view_figs = len(re.findall(r'\bFig(?:ure)?\.?\s*\d+', en_text, re.I))

    pdf_eq = len(re.findall(r'\(\d{1,3}\)\s*$', body, re.M))
    view_eq = len(re.findall(r'\(\d{1,3}\)', en_text))

    ar_ratio = round(ar_words / en_words, 3) if en_words else 0.0

    rec.update({
        'pdf_words': len(pdf_text.split()),
        'body_words': len(body.split()),
        'references_cuts': refs_cuts,
        'en_words': en_words,
        'ar_words': ar_words,
        'ar_en_ratio': ar_ratio,
        'headings': {'pdf': pdf_head, 'viewer': view_head,
                     'pdf_digit_le2': dig_le2, 'pdf_digit_all_depths': dig_all,
                     'pdf_roman': roman_n, 'pdf_letter': letter_n,
                     'viewer_raw_tags': view_head_raw, 'viewer_merged_credit': view_merged},
        'tables': {'pdf': len(pdf_tab_numbers), 'viewer': view_tables,
                   'pdf_caption_occurrences': pdf_tab_occ,
                   'viewer_table_tags': view_tab_tags,
                   'viewer_table_numbers': len(view_tab_numbers)},
        'figures': {'pdf': pdf_figs, 'viewer': view_figs},
        'equations': {'pdf': pdf_eq, 'viewer': view_eq, 'diff': view_eq - pdf_eq},
    })

    flags = []
    if pdf_head > 0 and view_head < pdf_head - max(3, round(0.25 * pdf_head)):
        flags.append('headings')
    if view_tables < len(pdf_tab_numbers):
        flags.append('tables')
    if pdf_figs > 0 and view_figs < FIG_MIN_FRACTION * pdf_figs:
        flags.append('figures')
    if pdf_eq > 0 and view_eq * 2 < pdf_eq:
        flags.append('equations')
    if not en_words or ar_ratio < AR_MIN:
        flags.append('ar_ratio')
    rec['flags'] = flags
    rec['status'] = 'flagged' if flags else 'pass'
    return rec


def print_line(rec):
    slug = rec['slug']
    if rec['status'] == 'error':
        print('FAIL  %-46s  ERROR %s' % (slug, rec['error']))
        return
    def cell(name, pair):
        mark = '!' if name in rec['flags'] else ' '
        return '%s %s/%s%s' % (name, pair[0], pair[1], mark)
    print('%s  %-46s  %s  %s  %s  %s  ar %.3f%s' % (
        'FAIL' if rec['flags'] else 'PASS', slug,
        cell('head', (rec['headings']['pdf'], rec['headings']['viewer'])),
        cell('tab', (rec['tables']['pdf'], rec['tables']['viewer'])),
        cell('fig', (rec['figures']['pdf'], rec['figures']['viewer'])),
        cell('eq', (rec['equations']['pdf'], rec['equations']['viewer'])),
        rec['ar_en_ratio'], '!' if 'ar_ratio' in rec['flags'] else ''))


def main():
    argv = sys.argv[1:]
    want_json = '--json' in argv
    args = [a.strip('/') for a in argv if not a.startswith('--')]
    try:
        import pymupdf as fitz
    except ImportError:
        try:
            import fitz
        except ImportError:
            print('SKIP: PyMuPDF missing — run with /usr/bin/python3', file=sys.stderr)
            return 0

    if '--all' in argv:
        slugs = sorted(d for d in os.listdir(PAPERS)
                       if os.path.isfile(os.path.join(PAPERS, d, 'index.html'))
                       and os.path.isfile(os.path.join(PAPERS, d, 'paper.pdf')))
    elif args:
        slugs = args
    else:
        print('usage: check-structure.py <slug> [...] | --all [--json]', file=sys.stderr)
        return 2

    records = [measure(slug, fitz) for slug in slugs]
    for rec in records:
        print_line(rec)

    flagged = [r for r in records if r['flags']]
    counts = {}
    for name in ('headings', 'tables', 'figures', 'equations', 'ar_ratio', 'error'):
        counts[name] = sum(1 for r in records if name in r['flags'])

    if want_json:
        os.makedirs(os.path.dirname(JSON_OUT), exist_ok=True)
        with open(JSON_OUT, 'w', encoding='utf-8') as fh:
            json.dump({'gate': 'check-structure',
                       'checked': len(records),
                       'flagged': len(flagged),
                       'flag_counts': counts,
                       'papers': records}, fh, indent=1, ensure_ascii=False)
            fh.write('\n')
        print('wrote %s (%d papers)' % (JSON_OUT, len(records)))

    print('Structure gate: %d papers checked, %d flagged '
          '(headings %d, tables %d, figures %d, equations %d, ar_ratio %d, errors %d)'
          % (len(records), len(flagged), counts['headings'], counts['tables'],
             counts['figures'], counts['equations'], counts['ar_ratio'], counts['error']))
    return 1 if flagged else 0


if __name__ == '__main__':
    sys.exit(main())
