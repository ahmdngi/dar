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
    """{slug: section}.

    The baseline has two headings and they mean different things:
      'below threshold'  -> measured, condensed, owed a rebuild
      'no paper.pdf'     -> never measured, faithfulness unknown
    A flat set of slugs is what let 30 viewers with no source PDF hide inside
    the exemption count for months: every exemption looked alike.
    """
    if not os.path.exists(BASELINE):
        return {}
    out, section = {}, 'condensed'
    for line in open(BASELINE, encoding='utf-8'):
        if line.lstrip().startswith('# ---'):
            section = 'unmeasurable' if 'no paper.pdf' in line else 'condensed'
            continue
        slug = line.split('#', 1)[0].strip()
        if slug:
            out[slug] = section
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
    stale = []
    measured = 0
    rows = []
    total_viewers = 0

    for slug in sorted(os.listdir(PAPERS)):
        pdir = os.path.join(PAPERS, slug)
        viewer = os.path.join(pdir, 'index.html')
        pdf = os.path.join(pdir, 'paper.pdf')
        if not os.path.isfile(viewer):
            continue
        total_viewers += 1
        section = baseline.get(slug)

        if not os.path.isfile(pdf):
            rows.append((slug, None, 0, 0, 'no_pdf'))
            if section is None:
                failures.append((slug, 'missing paper.pdf (cannot verify faithfulness)'))
            elif section != 'unmeasurable':
                failures.append((slug, 'missing paper.pdf but listed under '
                                        '"below threshold" — it has never been measured'))
            continue

        try:
            doc = fitz.open(pdf)
            pdf_words = len(''.join(p.get_text() for p in doc).split())
            doc.close()
        except Exception as exc:                     # unreadable PDF
            rows.append((slug, None, 0, 0, 'pdf_error'))
            if section is None:
                failures.append((slug, 'paper.pdf unreadable: %s' % str(exc)[:60]))
            continue

        if not pdf_words:
            rows.append((slug, None, 0, 0, 'empty_pdf'))
            if section is None:
                failures.append((slug, 'paper.pdf has no text layer '
                                       '(unmeasurable — add to the baseline or replace the PDF)'))
            continue

        viewer_words = en_words(viewer)
        ratio = round(viewer_words / pdf_words, 3)
        measured += 1
        rows.append((slug, ratio, viewer_words, pdf_words, 'ok'))

        if ratio < THRESHOLD and section is None:
            failures.append(
                (slug, 'ratio %.3f (%d EN words vs %d PDF words)'
                 % (ratio, viewer_words, pdf_words)))
        elif ratio > UPPER and section is None:
            failures.append(
                (slug, 'ratio %.3f is ABOVE the %.2f ceiling (%d EN words vs %d PDF words)'
                 % (ratio, UPPER, viewer_words, pdf_words)))
        elif THRESHOLD <= ratio <= UPPER and section is not None:
            stale.append((slug, ratio, section))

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
    in_unmeasurable = sum(1 for s, sec in baseline.items() if sec == 'unmeasurable')
    print('Coverage gate: band %.2f-%.2f' % (THRESHOLD, UPPER))
    print('  viewers on disk        : %d' % total_viewers)
    print('  measured against PDF   : %d' % measured)
    print('  exemptions, condensed  : %d  (measured, ratio below %.2f, owed a rebuild)'
          % (measured - sum(1 for r in rows if r[4] == 'ok' and r[0] not in baseline),
             THRESHOLD))
    print('  exemptions, unmeasured : %d  (no usable paper.pdf: faithfulness UNKNOWN)'
          % len(skipped))
    if skipped:
        print('  NOT MEASURED (%d): %s'
              % (len(skipped), ', '.join('%s[%s]' % (r[0], r[4]) for r in skipped)))
    if stale:
        print('  STALE EXEMPTIONS (%d) — listed in the baseline but now inside the band: %s'
              % (len(stale), ', '.join('%s %.3f' % (s, r) for s, r, _ in stale)))
    orphans = sorted(set(baseline) - {r[0] for r in rows})
    if orphans:
        print('  ORPHAN BASELINE ENTRIES (%d) — no viewer on disk: %s'
              % (len(orphans), ', '.join(orphans)))

    missing_from_baseline = [r[0] for r in skipped
                             if baseline.get(r[0]) != 'unmeasurable']
    if missing_from_baseline:
        failures.append(('%d unmeasured viewer(s)' % len(missing_from_baseline),
                         'not declared under the "no paper.pdf" heading: '
                         + ', '.join(missing_from_baseline[:6])
                         + (' ...' if len(missing_from_baseline) > 6 else '')))

    if measured + len(skipped) != total_viewers:
        failures.append(('accounting', 'measured (%d) + unmeasured (%d) != viewers on disk (%d)'
                         % (measured, len(skipped), total_viewers)))

    if failures:
        print('\nFAIL: %d problem(s) — every viewer must be either measured inside the band, '
              'or named in scripts/coverage-baseline.txt under the right heading:'
              % len(failures))
        for slug, why in failures:
            print('  %s -- %s' % (slug, why))
        return 1

    print('All %d viewers accounted for: %d measured (inside the band or listed as condensed '
          'debt), %d unmeasured and declared.' % (total_viewers, measured, len(skipped)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
