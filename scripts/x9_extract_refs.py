#!/usr/bin/env python3
"""Extract complete reference list from pdftotext -layout output.
Usage: extract_refs.py <txt> <start_line:References> <expected_count>
Prints entries, one per line, joined. Review output, then save.
Run with /usr/bin/python3.
"""
import re, sys

path, start, expected = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
headers = sys.argv[4:]  # exact running-header strings to drop
lines = open(path).read().split('\n')

# take from References heading to end, cut disclaimer tail
body = lines[start:]  # start = 0-based index of 'References' line
cut = len(body)
for i, l in enumerate(body):
    if re.match(r"Disclaimer/Publisher", l):
        cut = i
        break
body = body[:cut]

junk = re.compile(
    r'^(https?://doi\.org/\S*|\d+ of \d+|©.*|This article is an open access.*|conditions of the Creative Commons.*|Attribution \(CC BY.*|\(https?://creativecommons\.org.*|licenses/by/.*|\f)$'
)
txt = []
for l in body[1:]:
    s = l.strip()
    if not s:
        continue
    if s in headers:
        continue
    if junk.match(s):
        continue
    if re.fullmatch(r'\d+\.', s):
        txt.append(f'@@{s}@@')  # standalone number: boundary or DOI-suffix; decided below
        continue
    txt.append(s)

# de-hyphenate / URL-join: line ends '-' and next starts lowercase -> join directly;
# line ends ':' or '/' (split URL/DOI) -> join directly; line is bare digits+dot after
# digit-ending line (split DOI suffix) -> join directly.
joined = []
for i, s in enumerate(txt):
    nxt = txt[i + 1] if i + 1 < len(txt) else ''
    if s.endswith('-') and nxt and nxt[0].islower():
        joined.append(s[:-1])
    elif s.endswith((':', '/')):
        joined.append(s)
    elif re.fullmatch(r'\d+\.', s) and joined and re.search(r'\d$', joined[-1].rstrip()):
        joined[-1] = joined[-1] + s + ' '
    else:
        joined.append(s + ' ')

# reassemble; entry starts: author-pattern line following text ending in . or ]
entries = []
cur = ''
prev_end = ''
for s in joined:
    mn = re.fullmatch(r'@@(\d+)\.@@', s.strip())
    if mn:
        n = int(mn.group(1))
        if n in (len(entries) + 1, len(entries) + 2) and (not cur.strip() or prev_end.rstrip().endswith(('.', ']'))):
            if cur.strip():  # numbers column after texts: close current entry
                entries.append(cur.strip())
                cur = ''
            prev_end = s
            continue
        if cur.strip():  # DOI-suffix fragment like "440." -> join directly
            cur = cur.rstrip() + f'{n}. '
        prev_end = s
        continue
    m = re.match(r'^([A-ZÀ-ŽĀ-žŠšČčĆćŁłŃńŌōÜüÄäÖößÐðÞþ][A-Za-zÀ-ž\-\.’ʼ\u0300-\u036f]{1,40}, (?:[A-Z]\.)+;?)', s)
    if not m:
        m = re.match(r'^[A-Z][A-Za-z .&’\-]{3,60}Inc\.\. ', s)  # corporate author (e.g. Primary Research Group Inc..)
    prev_ok = prev_end.rstrip().endswith(('.', ']')) or re.fullmatch(r'@@\d+\.@@', prev_end.strip())
    if m and prev_ok and cur:
        entries.append(cur.strip())
        cur = ''
    cur += s
    prev_end = s
if cur.strip():
    entries.append(cur.strip())

entries = [re.sub(r'\s+', ' ', e) for e in entries]
print(f'# count={len(entries)} expected={expected}', file=sys.stderr)
for i, e in enumerate(entries, 1):
    print(f'[{i}] {e[:90]}', file=sys.stderr)
print('\n'.join(entries))
