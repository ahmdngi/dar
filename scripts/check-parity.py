#!/usr/bin/env python3
"""Verify paragraph parity across all paper pages.

Hardened after the pipeline audit: the language blocks are extracted with a
nesting-aware scan instead of splitting at the first `</div>`. That split made
everything after a nested `<div>` invisible to the gate (a viewer could carry
unpaired paragraphs there and still pass), and it could not tell a nested div
from the block's own close.
"""
import sys, os, glob, re

SCRIPT_STYLE = re.compile(r'<script.*?</script>|<style.*?</style>', re.S | re.I)


def lang_block(c, lang):
    """Inner HTML of the <div class="lang-content <lang> ..."> block, by div depth."""
    masked = c
    open_tag = re.search(r'<div[^>]*class="lang-content %s[^"]*"[^>]*>' % lang, c)
    if not open_tag:
        raise ValueError('no lang-content %s block' % lang)
    start = open_tag.end()
    # walk forward counting <div ...> and </div>, ignoring any inside script/style
    skip = [(m.start(), m.end()) for m in SCRIPT_STYLE.finditer(c)]
    depth = 1
    i = start
    tag_re = re.compile(r'<div\b[^>]*>|</div\s*>', re.I)
    while depth > 0:
        m = tag_re.search(c, i)
        if not m:
            raise ValueError('unclosed lang-content %s block' % lang)
        if any(a <= m.start() < b for a, b in skip):
            i = m.end()
            continue
        depth += 1 if m.group(0).lower().startswith('<div') else -1
        i = m.end()
    inner = c[start:i]
    inner = inner[:inner.rfind('</div>')]
    return inner


errors = []
warnings = []
for path in sorted(glob.glob('papers/*/index.html')):
    slug = os.path.dirname(path).split('/')[-1]
    with open(path, encoding='utf-8', errors='ignore') as f:
        c = f.read()
    try:
        ar_inner = lang_block(c, 'ar')
        en_inner = lang_block(c, 'en')
    except Exception as e:
        errors.append(f'{slug}: {e}')
        continue

    for name, inner in (('AR', ar_inner), ('EN', en_inner)):
        nested = len(re.findall(r'<div\b', inner, re.I))
        if nested:
            warnings.append(f'{slug}: {nested} nested <div> inside the {name} block '
                            f'(the old gate stopped scanning there)')

    ar = ar_inner.split('<section')
    en = en_inner.split('<section')
    if len(ar) != len(en):
        errors.append(f'{slug}: section count AR={len(ar)-1} EN={len(en)-1}')
        continue
    for i in range(1, len(ar)):
        ap = ar[i].count('<p>') + ar[i].count('<p ')
        ep = en[i].count('<p>') + en[i].count('<p ')
        if ap != ep:
            errors.append(f'{slug}: Section {i} AR={ap} EN={ep}')
    print(f'  OK: {slug} ({len(ar)-1} sections)')

if warnings:
    print('\nWARNINGS (structure, not a parity break):')
    for w in warnings:
        print(f'  {w}')

if errors:
    print('\nFAILURES:')
    for e in errors:
        print(f'  {e}')
    sys.exit(1)
else:
    print('\nAll papers passed.')
