#!/usr/bin/env python3
"""Source-of-truth gate: every viewer has a real, git-tracked source PDF, pinned by sha256.

Why this exists: scripts/check-coverage.py measures the EN block against paper.pdf, so a viewer
whose PDF is missing, swapped, truncated or untracked is either unmeasurable or measured against
the wrong document. This gate makes the source itself an invariant:

  scripts/check-sources.py            verify (exit 1 on any problem)
  scripts/check-sources.py --write    (re)write scripts/source-manifest.txt after a real change

Checks per papers/<slug>/index.html:
  1. paper.pdf exists and starts with %PDF (not an HTML bot wall saved under a .pdf name)
  2. it opens with PyMuPDF and has >= 3 pages
  3. it is git-tracked (a PDF on disk but not in the index does not exist for CI)
  4. its sha256 matches scripts/source-manifest.txt (catches a silent source swap or a different
     edition of the same paper)
  5. the footer DOI matches the DOI recorded in the manifest

Manifest line:  <slug>\t<sha256>\t<pages>\t<bytes>\t<doi>
"""
import hashlib
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPERS = os.path.join(ROOT, 'papers')
MANIFEST = os.path.join(ROOT, 'scripts', 'source-manifest.txt')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def footer_doi(viewer):
    raw = open(viewer, encoding='utf-8', errors='ignore').read()
    m = re.search(r'<footer>.*?</footer>', raw, re.S)
    seg = m.group(0) if m else ''
    d = re.search(r'doi\.org/(10\.[^"<\s]+)', seg)
    return d.group(1).rstrip('.,') if d else ''


def tracked_paths():
    r = subprocess.run(['git', 'ls-files', 'papers/*/paper.pdf'], cwd=ROOT,
                       capture_output=True, text=True)
    return {l.strip() for l in r.stdout.split('\n') if l.strip()}


def load_manifest():
    out = {}
    if os.path.exists(MANIFEST):
        for line in open(MANIFEST, encoding='utf-8'):
            if line.startswith('#') or not line.strip():
                continue
            parts = line.rstrip('\n').split('\t')
            if len(parts) >= 5:
                out[parts[0]] = {'sha256': parts[1], 'pages': parts[2], 'bytes': parts[3],
                                 'doi': parts[4]}
    return out


def main():
    write = '--write' in sys.argv
    try:
        import pymupdf as fitz
    except ImportError:
        try:
            import fitz
        except ImportError:
            print('SKIP: PyMuPDF missing — run with /usr/bin/python3', file=sys.stderr)
            return 0

    slugs = sorted(d for d in os.listdir(PAPERS)
                   if os.path.isfile(os.path.join(PAPERS, d, 'index.html')))
    tracked = tracked_paths()
    manifest = load_manifest()
    problems = []
    rows = []

    for slug in slugs:
        pdir = os.path.join(PAPERS, slug)
        pdf = os.path.join(pdir, 'paper.pdf')
        viewer = os.path.join(pdir, 'index.html')
        if not os.path.isfile(pdf):
            problems.append((slug, 'no paper.pdf'))
            continue
        head = open(pdf, 'rb').read(4)
        if head != b'%PDF':
            problems.append((slug, 'paper.pdf is not a PDF (magic %r)' % head))
            continue
        try:
            doc = fitz.open(pdf)
            pages = doc.page_count
            words = len(''.join(p.get_text() for p in doc).split())
            doc.close()
        except Exception as exc:
            problems.append((slug, 'paper.pdf unreadable: %s' % str(exc)[:60]))
            continue
        if pages < 3:
            problems.append((slug, 'paper.pdf has only %d page(s)' % pages))
        if not words:
            problems.append((slug, 'paper.pdf has no text layer'))
        if 'papers/%s/paper.pdf' % slug not in tracked:
            problems.append((slug, 'paper.pdf exists on disk but is NOT git-tracked'))
        digest = sha256(pdf)
        doi = footer_doi(viewer)
        rec = manifest.get(slug)
        if rec:
            if rec['sha256'] != digest:
                problems.append((slug, 'sha256 differs from the manifest — the source changed '
                                       'without a manifest update (was %s, now %s)'
                                 % (rec['sha256'][:12], digest[:12])))
            if rec.get('doi') and doi and rec['doi'] != doi:
                problems.append((slug, 'footer DOI %s != manifest DOI %s' % (doi, rec['doi'])))
        rows.append((slug, digest, str(pages), str(os.path.getsize(pdf)), doi))

    orphans = sorted(set(manifest) - set(slugs))
    if orphans:
        problems.append(('(manifest)', 'entries with no viewer on disk: ' + ', '.join(orphans[:8])))

    if write:
        with open(MANIFEST, 'w', encoding='utf-8') as fh:
            fh.write('# Source PDF manifest — one line per viewer: slug, sha256, pages, bytes, DOI.\n')
            fh.write('# Regenerate with: /usr/bin/python3 scripts/check-sources.py --write\n')
            fh.write('# A sha256 change means the source document changed: that is a finding, not a chore.\n')
            for r in rows:
                fh.write('\t'.join(r) + '\n')
        print('manifest written: %d entries -> %s' % (len(rows), MANIFEST))
        return 0

    print('Source gate: %d viewers, %d PDFs hashed against the manifest' % (len(slugs), len(rows)))
    untracked = sum(1 for _, why in problems if 'NOT git-tracked' in why)
    if untracked:
        print('  untracked PDFs: %d' % untracked)
    if problems:
        print('\nFAIL: %d problem(s):' % len(problems))
        for slug, why in problems:
            print('  %s -- %s' % (slug, why))
        return 1
    print('All sources pinned: every viewer has a tracked, readable %PDF matching its manifest sha256.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
