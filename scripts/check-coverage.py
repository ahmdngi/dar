#!/usr/bin/env python3
"""Coverage gate: detect condensed ("summary") paper viewers.

check-parity.py compares the AR block to the EN block, so a viewer that
summarises the paper in English and translates the summary into Arabic passes
it at 100%. This gate compares the EN block against the SOURCE PDF instead, so
a viewer that drops most of the paper fails.

Ratio = EN viewer words / source PDF words.
  faithful viewers cluster near or above 0.9
  condensed viewers fall well below

Two-sided threshold, after the pipeline audit: below 0.70 is condensed debt, and
above 1.10 means the viewer carries substantially more running text than the
source PDF, which is the signature of the wrong PDF, a duplicated block, or a
viewer rendering its own boilerplate as body text. An empty-text PDF (a scan with
no text layer) is unmeasurable and fails rather than passing silently.

Papers breaking either bound, missing paper.pdf, carrying an unreadable or
empty-text PDF, must be listed in scripts/coverage-baseline.txt (the known-debt
allowlist). Anything not in the baseline fails the build, so new debt cannot
land silently.

Usage:
  /usr/bin/python3 scripts/check-coverage.py            # gate (exit 1 on new debt)
  /usr/bin/python3 scripts/check-coverage.py --report   # print every paper's ratio

Needs PyMuPDF, which lives in the SYSTEM python (/usr/bin/python3), not the
Hermes venv.
"""
import os
import re
import html
import sys
import warnings

warnings.filterwarnings('ignore')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPERS = os.path.join(ROOT, 'papers')
BASELINE = os.path.join(ROOT, 'scripts', 'coverage-baseline.txt')
THRESHOLD = 0.7
UPPER = 1.10

SCRIPT_STYLE = re.compile(r'<script.*?</script>|<style.*?</style>', re.S | re.I)
TAG_RE = re.compile(r'<div\b[^>]*>|</div\s*>', re.I)


def lang_block(raw, lang):
    """Inner HTML of the <div class="lang-content <lang> ..."> block, by div depth.

    The audit found the old version split at the first `</div>`, so any nested
    div (a table wrapper, say) cut the block short, and when the EN block came
    last the fallback `start + 400000` swallowed the trailing <script> and
    <footer> text into the word count.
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


def en_words(path):
    """Word count of the English language block only."""
    raw = open(path, encoding='utf-8', errors='ignore').read()
    seg = lang_block(raw, 'en')
    seg = SCRIPT_STYLE.sub(' ', seg)
    return len(html.unescape(re.sub(r'<[^>]+>', ' ', seg)).split())


def load_baseline():
    if not os.path.exists(BASELINE):
        return set()
    out = set()
    for line in open(BASELINE, encoding='utf-8'):
        line = line.split('#', 1)[0].strip()
        if line:
            out.add(line)
    return out


def main():
    report = '--report' in sys.argv
    try:
        import fitz  # PyMuPDF
    except ImportError:
        print('SKIP: PyMuPDF not available in this interpreter. '
              'Run with /usr/bin/python3.', file=sys.stderr)
        return 0

    baseline = load_baseline()
    failures = []
    measured = 0
    rows = []

    for slug in sorted(os.listdir(PAPERS)):
        pdir = os.path.join(PAPERS, slug)
        viewer = os.path.join(pdir, 'index.html')
        pdf = os.path.join(pdir, 'paper.pdf')
        if not os.path.isfile(viewer):
            continue

        if not os.path.isfile(pdf):
            rows.append((slug, None, 0, 0, 'no_pdf'))
            if slug not in baseline:
                failures.append((slug, 'missing paper.pdf (cannot verify faithfulness)'))
            continue

        try:
            doc = fitz.open(pdf)
            pdf_words = len(''.join(p.get_text() for p in doc).split())
            doc.close()
        except Exception as exc:                     # unreadable PDF
            rows.append((slug, None, 0, 0, 'pdf_error'))
            if slug not in baseline:
                failures.append((slug, 'paper.pdf unreadable: %s' % str(exc)[:60]))
            continue

        if not pdf_words:
            rows.append((slug, None, 0, 0, 'empty_pdf'))
            if slug not in baseline:
                failures.append((slug, 'paper.pdf has no text layer '
                                       '(unmeasurable — add to the baseline or replace the PDF)'))
            continue

        viewer_words = en_words(viewer)
        ratio = round(viewer_words / pdf_words, 3)
        measured += 1
        rows.append((slug, ratio, viewer_words, pdf_words, 'ok'))

        if ratio < THRESHOLD and slug not in baseline:
            failures.append(
                (slug, 'ratio %.3f (%d EN words vs %d PDF words)'
                 % (ratio, viewer_words, pdf_words)))
        elif ratio > UPPER and slug not in baseline:
            failures.append(
                (slug, 'ratio %.3f is ABOVE the %.2f ceiling (%d EN words vs %d PDF words)'
                 % (ratio, UPPER, viewer_words, pdf_words)))

    if report:
        for slug, ratio, vw, pw, status in sorted(
                rows, key=lambda r: (r[1] is None, r[1] or 0)):
            if status == 'ok':
                mark = '  ' if ratio <= UPPER else '! '
                print('%s%-6.3f  %6d/%-6d  %s' % (mark, ratio, vw, pw, slug))
            else:
                print('  --                        %s  [%s]' % (slug, status))
        print()

    skipped = [r for r in rows if r[4] != 'ok']
    print('Coverage gate: %d papers measured, band %.2f-%.2f, '
          '%d baseline exemptions' % (measured, THRESHOLD, UPPER, len(baseline)))
    if skipped:
        print('  NOT MEASURED (%d): faithfulness unverified -- %s'
              % (len(skipped), ', '.join('%s[%s]' % (r[0], r[4]) for r in skipped[:8])
                 + (' ...' if len(skipped) > 8 else '')))

    if failures:
        print('\nFAIL: %d paper(s) outside the coverage band and not in '
              'scripts/coverage-baseline.txt:' % len(failures))
        for slug, why in failures:
            print('  %s -- %s' % (slug, why))
        return 1

    print('All measured papers pass, or are recorded in the baseline.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
