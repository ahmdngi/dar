#!/usr/bin/env python3
"""Citation-parity gate: compare in-text citations paragraph by paragraph, EN vs AR.

scripts/check-parity.py checks that the two lang-content blocks have the same
sections and paragraph counts, and the whole-file citation check compares
distinct citation numbers over the whole document — so a paragraph whose Arabic
version drops or adds a citation passes both. This gate pairs paragraphs by
(section index, paragraph index) inside the <div class="lang-content en/ar">
blocks of papers/<slug>/index.html and compares the citation sets of each pair:

  1. numeric citations — bracketed groups ([12], [3, 45, 28, 13], [60-63],
     [16,17], with Arabic comma U+060C and en dash / em dash / hyphen as
     separators and ranges; ranges expand to their number sets). A pair is
     flagged (reason 'numbers') when set(EN) != set(AR).
  2. author-year citations — parenthesised (Author, YEAR) groups, counted
     only. A pair whose EN/AR group counts differ is flagged with reason
     'author_year_count'; names are not matched.

Section indices and paragraph indices are 0-based positions in the ordered
<section> / <p> sequences of each language block. A section pair whose EN/AR
paragraph counts differ is skipped and recorded as a structural note, never as
a citation mismatch. Reference-list blocks (<ul>/<ol class="refs"> and
<ol dir="ltr">) are stripped before paragraph extraction: this gate is about
body paragraphs. Each finding carries the slug, section and paragraph indices,
the EN-only and AR-only numbers, and the first 60 characters of the EN
paragraph so the finding is actionable.

Calibration notes (measured over the 416-paper corpus, 2026-08; the tolerances
below were added because the naive forms misfire on real viewer shapes):

  * Reference lists in this corpus live in <li> items (the References section
    of a mirrored viewer has hundreds of <li> and zero <p>), so paragraph
    extraction already excludes them; the strip step is belt-and-braces for
    viewers that wrap references in <p>. It removes the block from both
    languages' section HTML before counting paragraphs.
  * Bracket parsing stops at the first token that is neither a number nor a
    number range. About 98% of digit-bearing brackets in body paragraphs are
    plain number lists/ranges ([12], [3, 45], [60-63], [5,17-19,33] all parse
    whole). The rest are pinpoint locators ([2, p. 1558] -> {2}, which then
    compares equal to its bare form instead of flagging a dropped page
    number) and non-citation brackets (math fragments like [0.0, 1.0],
    '49 CFR 100-180', grant ids), which yield no numbers and are ignored.
  * Arabic-Indic digits (U+0660-U+0669, U+06F0-U+06F9) are normalised to Latin
    before parsing: 267 citation brackets in the corpus use them (one paper
    throughout) and they denote the same reference numbers as the EN side.
  * A range whose span exceeds 500, or a reversed range, contributes only its
    endpoints instead of expanding. No pure citation bracket in the corpus
    hits either guard; it exists so a stray numeric string can never expand
    into a huge set and swamp a comparison.
  * Author-year groups are counted ONLY in the strict (Author, YEAR) shape: a
    parenthesis containing a comma (or Arabic comma) immediately before a
    year, with a name-like token before the comma whose last word is not a
    month name. Bare parenthesised years are mostly access dates
    ((accessed on 22 November 2023)) — about 731 such groups vs about 348
    strict author-year groups in the first 100 papers — so counting them
    would measure bibliography plumbing, not citation drift. Groups are
    counted, not the years inside them: (A, 2006; B, 2004) is one group.
  * Section pairs with differing paragraph counts are skipped with a
    structural note. In the current corpus this never fires: all 416 viewers
    have equal EN/AR section counts and equal per-section paragraph counts
    (scripts/check-parity.py enforces the same invariant).

This is a REPORT gate: it edits no viewer and has no allowlist. Output per
paper is `PASS/FAIL <slug> paragraphs <n> mismatched <m>` where n is the number
of paragraph pairs compared and m the number mismatched. The JSON dump's
flag_counts counts PAPERS per reason (same semantics as dar-structure.json);
per-paper 'mismatched' and the finding list carry the paragraph-pair counts.
Exit 1 if any paper is flagged, else 0.

Usage:
  /usr/bin/python3 scripts/check-citation-parity.py <slug> [<slug> ...]
  /usr/bin/python3 scripts/check-citation-parity.py --all
  /usr/bin/python3 scripts/check-citation-parity.py --all --json

--json writes a machine-readable dump to /root/user-notes/dar-citation-parity.json.
"""
import html
import importlib.util
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPERS = os.path.join(ROOT, 'papers')
JSON_OUT = '/root/user-notes/dar-citation-parity.json'
MAX_RANGE_SPAN = 500

# lang_block is imported from scripts/check-coverage.py by path (house rule:
# one nesting-aware extraction, not a copy that can drift).
_coverage_spec = importlib.util.spec_from_file_location(
    'check_coverage', os.path.join(ROOT, 'scripts', 'check-coverage.py'))
_coverage = importlib.util.module_from_spec(_coverage_spec)
_coverage_spec.loader.exec_module(_coverage)
lang_block = _coverage.lang_block

SECTION_RE = re.compile(r'<section\b[^>]*>(.*?)</section\s*>', re.S | re.I)
P_RE = re.compile(r'<p\b[^>]*>(.*?)</p\s*>', re.S | re.I)
REFS_RES = [
    re.compile(r'<(?:ul|ol)\b[^>]*class\s*=\s*(?:"[^"]*\brefs\b[^"]*"|\'[^\']*\brefs\b[^\']*\')[^>]*>'
               r'.*?</(?:ul|ol)\s*>', re.S | re.I),
    re.compile(r'<ol\b[^>]*dir\s*=\s*"ltr"[^>]*>.*?</ol\s*>', re.S | re.I),
]
BRACKET_RE = re.compile(r'\[([^\[\]]{1,80})\]')
NUM_RE = re.compile(r'\d+')
RANGE_RE = re.compile(r'(\d+)\s*[–—\-‐‑]\s*(\d+)')
SEP_RE = re.compile(r'[,،;؛]')
PAREN_RE = re.compile(r'\(([^()]*)\)')
YEAR_OK_RE = re.compile(r'[,،]\s*(?:19|20)\d\d(?!\d)')
WORD_RE = re.compile(r'[^\W\d_]+', re.U)

MONTHS = {
    'january', 'february', 'march', 'april', 'may', 'june', 'july', 'august',
    'september', 'october', 'november', 'december',
    'jan', 'feb', 'mar', 'apr', 'jun', 'jul', 'aug', 'sep', 'sept', 'oct', 'nov', 'dec',
    'يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس',
    'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر',
}

_DIGIT_TABLE = {}
for _i in range(10):
    _DIGIT_TABLE[0x0660 + _i] = str(_i)   # Arabic-Indic digits
    _DIGIT_TABLE[0x06F0 + _i] = str(_i)   # Extended Arabic-Indic digits


def normalize_digits(text):
    """Arabic-Indic digits -> Latin digits (same reference numbers)."""
    return text.translate(_DIGIT_TABLE)


def paragraph_texts(section_html):
    """Plain texts of the <p> elements in one section, refs blocks stripped."""
    cleaned = section_html
    for rx in REFS_RES:
        cleaned = rx.sub(' ', cleaned)
    return [html.unescape(re.sub(r'<[^>]+>', ' ', m))
            for m in P_RE.findall(cleaned)]


def citation_numbers(text):
    """Reference numbers cited in one paragraph's plain text.

    Each bracket group is tokenised on , ، ; ؛. Number tokens add their value,
    range tokens (a-b with en dash / em dash / hyphen) add the expanded set
    (span > 500 or reversed ranges add endpoints only). Parsing of a bracket
    stops at the first token that is neither (pinpoint locators such as
    'p. 1558', decimals, words, math fragments), so locator numbers never
    enter the set and non-citation brackets contribute nothing.
    """
    nums = set()
    for m in BRACKET_RE.finditer(text):
        for tok in SEP_RE.split(m.group(1)):
            tok = tok.strip()
            if not tok:
                continue
            if NUM_RE.fullmatch(tok):
                nums.add(int(tok))
                continue
            rm = RANGE_RE.fullmatch(tok)
            if rm:
                a, b = int(rm.group(1)), int(rm.group(2))
                if 0 <= b - a <= MAX_RANGE_SPAN:
                    nums.update(range(a, b + 1))
                else:
                    nums.update((a, b))
                continue
            break
    return nums


def author_year_groups(text):
    """Count strict parenthesised (Author, YEAR) groups in one paragraph.

    A group counts when it contains a comma (or Arabic comma) immediately
    before a year, a name-like token precedes that comma, and the last word
    before the comma is not a month name (which would make it a date such as
    (22 November, 2023)). Bare parenthesised years — access dates above all —
    do not count. The year must not be part of a longer number
    (YEAR_OK_RE carries a negative lookahead), so (e.g., 20191014103714) is
    not counted, and a token check excludes the 'e.g' abbreviation.
    """
    count = 0
    for m in PAREN_RE.finditer(text):
        inner = m.group(1)
        ym = YEAR_OK_RE.search(inner)
        if not ym:
            continue
        words = WORD_RE.findall(inner[:ym.start()])
        if not words or words[-1].lower() in MONTHS or words[-1].lower() == 'eg':
            continue
        count += 1
    return count


def measure(slug):
    """Compare every paragraph pair of one paper; return its record."""
    rec = {'slug': slug, 'status': 'ok', 'error': None, 'flags': [],
           'paragraphs': 0, 'mismatched': 0, 'structural_notes': [], 'findings': []}
    viewer = os.path.join(PAPERS, slug, 'index.html')
    try:
        if not os.path.isfile(viewer):
            raise ValueError('no index.html')
        raw = open(viewer, encoding='utf-8', errors='ignore').read()
        en_html = lang_block(raw, 'en')
        ar_html = lang_block(raw, 'ar')
        if not en_html or not ar_html:
            raise ValueError('missing lang-content block')
    except Exception as exc:
        rec['status'] = 'error'
        rec['error'] = str(exc)[:120]
        rec['flags'] = ['error']
        return rec

    en_secs = [paragraph_texts(s) for s in SECTION_RE.findall(en_html)]
    ar_secs = [paragraph_texts(s) for s in SECTION_RE.findall(ar_html)]

    compared = mismatched = 0
    for i in range(max(len(en_secs), len(ar_secs))):
        if i >= len(en_secs) or i >= len(ar_secs):
            rec['structural_notes'].append({
                'section': i,
                'en_paragraphs': len(en_secs[i]) if i < len(en_secs) else None,
                'ar_paragraphs': len(ar_secs[i]) if i < len(ar_secs) else None})
            continue
        en_ps, ar_ps = en_secs[i], ar_secs[i]
        if len(en_ps) != len(ar_ps):
            rec['structural_notes'].append({
                'section': i, 'en_paragraphs': len(en_ps), 'ar_paragraphs': len(ar_ps)})
            continue
        for j, (et, at) in enumerate(zip(en_ps, ar_ps)):
            compared += 1
            en_norm, ar_norm = normalize_digits(et), normalize_digits(at)
            en_nums, ar_nums = citation_numbers(en_norm), citation_numbers(ar_norm)
            en_ay, ar_ay = author_year_groups(en_norm), author_year_groups(ar_norm)
            excerpt = re.sub(r'\s+', ' ', et).strip()[:60]
            flagged_here = False
            if en_nums != ar_nums:
                rec['findings'].append({
                    'slug': slug, 'section': i, 'paragraph': j, 'reason': 'numbers',
                    'en_only': sorted(en_nums - ar_nums),
                    'ar_only': sorted(ar_nums - en_nums),
                    'en_numbers': sorted(en_nums), 'ar_numbers': sorted(ar_nums),
                    'en_excerpt': excerpt})
                flagged_here = True
            if en_ay != ar_ay:
                rec['findings'].append({
                    'slug': slug, 'section': i, 'paragraph': j,
                    'reason': 'author_year_count',
                    'en_only': sorted(en_nums - ar_nums),
                    'ar_only': sorted(ar_nums - en_nums),
                    'en_numbers': sorted(en_nums), 'ar_numbers': sorted(ar_nums),
                    'en_groups': en_ay, 'ar_groups': ar_ay,
                    'en_excerpt': excerpt})
                flagged_here = True
            if flagged_here:
                mismatched += 1

    rec['paragraphs'] = compared
    rec['mismatched'] = mismatched
    rec['flags'] = [r for r in ('numbers', 'author_year_count')
                    if any(f['reason'] == r for f in rec['findings'])]
    rec['status'] = 'flagged' if rec['findings'] else 'pass'
    return rec


def print_line(rec):
    slug = rec['slug']
    if rec['status'] == 'error':
        print('FAIL %s paragraphs 0 mismatched 0 ERROR %s' % (slug, rec['error']))
        return
    print('%s %s paragraphs %d mismatched %d' % (
        'FAIL' if rec['flags'] else 'PASS', slug, rec['paragraphs'], rec['mismatched']))


def main():
    argv = sys.argv[1:]
    want_json = '--json' in argv
    args = [a.strip('/') for a in argv if not a.startswith('--')]

    if '--all' in argv:
        slugs = sorted(d for d in os.listdir(PAPERS)
                       if os.path.isfile(os.path.join(PAPERS, d, 'index.html')))
    elif args:
        slugs = args
    else:
        print('usage: check-citation-parity.py <slug> [...] | --all [--json]', file=sys.stderr)
        return 2

    records = [measure(slug) for slug in slugs]
    for rec in records:
        print_line(rec)

    flagged = [r for r in records if r['flags']]
    counts = {}
    for name in ('numbers', 'author_year_count', 'error'):
        counts[name] = sum(1 for r in records if name in r['flags'])

    if want_json:
        os.makedirs(os.path.dirname(JSON_OUT), exist_ok=True)
        with open(JSON_OUT, 'w', encoding='utf-8') as fh:
            json.dump({'gate': 'check-citation-parity',
                       'checked': len(records),
                       'flagged': len(flagged),
                       'flag_counts': counts,
                       'papers': records}, fh, indent=1, ensure_ascii=False)
            fh.write('\n')
        print('wrote %s (%d papers)' % (JSON_OUT, len(records)))

    print('Citation-parity gate: %d papers checked, %d flagged '
          '(numbers %d, author_year_count %d)'
          % (len(records), len(flagged), counts['numbers'], counts['author_year_count']))
    return 1 if flagged else 0


if __name__ == '__main__':
    sys.exit(main())
