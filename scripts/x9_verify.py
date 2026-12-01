#!/usr/bin/env python3
"""Verify EN paragraphs are verbatim substrings of the paper PDF text.
Usage: verify9.py <slug> <txtpath>
Normalizes whitespace, hyphen/dash variants, quotes, ligatures before matching.
Prints PASS/FAIL per paragraph. Run with /usr/bin/python3.
"""
import re
import sys
import unicodedata

slug, txtpath = sys.argv[1], sys.argv[2]
exempt = set(int(x) for x in (sys.argv[3].split(',') if len(sys.argv) > 3 else []))


def norm(s):
    s = unicodedata.normalize('NFKD', s)
    s = s.replace('\u00ad', '')
    for ch in '\u2010\u2011\u2012\u2013\u2014\u2015\u2212-':
        s = s.replace(ch, '')
    for ch in '\u2018\u2019\u201a\u201b\u02bc\'':
        s = s.replace(ch, "'")
    for ch in '\u201c\u201d\u201e\u201f"':
        s = s.replace(ch, '"')
    for ch in '•◦▪▫':
        s = s.replace(ch, '')
    s = re.sub(r'\s+', '', s)
    return s


src_raw = open(txtpath).read().split('\n')
clean = []
for l in src_raw:
    s = l.strip()
    if re.fullmatch(r'https?://doi\.org/\S*|\d+ of \d+|\f.*|©.*|Academic Editor:.*|Received:.*|Revised:.*|Accepted:.*|Published:.*|Copyright:.*|Licensee MDPI.*|This article is an open access.*|conditions of the Creative Commons.*|Attribution \(CC BY.*|\(https?://creativecommons\.org.*|licenses/by/.*', s):
        continue
    if re.fullmatch(r'[A-Z][A-Za-z .&]+20\d\d, \d+, \d+', s):
        continue  # running journal header
    clean.append(l)
src = norm('\n'.join(clean))
c = open(f'papers/{slug}/index.html').read()
en = c.split('<div class="lang-content en">')[1].split('</div><!-- /paper-content -->')[0]
paras = re.findall(r'<p>(.*?)</p>', en, re.S)
bad = 0
import html as _html
par = 0
for i, p in enumerate(paras):
    p = _html.unescape(re.sub(r'<[^>]+>', '', p))
    if not p.strip():
        continue
    if i in exempt:
        continue
    if norm(p) not in src:
        bad += 1
        print(f'  MISS para {i}: {p[:140]}...')
print(f'{slug}: {len(paras)} EN paras checked, {bad} misses')
