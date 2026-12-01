#!/usr/bin/env python3
"""Verbatim section/paragraph extraction via PyMuPDF (line-level, font-aware).
Usage: w7a-fitz.py <paper.pdf> <out.json>   (run with /usr/bin/python3)
"""
import re, json, sys

pdf_path, out_path = sys.argv[1], sys.argv[2]
TITLE = sys.argv[3] if len(sys.argv) > 3 else ''
import fitz
doc = fitz.open(pdf_path)

LIG = {'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬀ': 'ff', 'ﬃ': 'ffi', 'ﬄ': 'ffl', 'MartÎnez': 'Martínez'}

def fix(s):
    for k, v in LIG.items():
        s = s.replace(k, v)
    return s

HEAD_RE = re.compile(
    r'^(Abstract|Keywords\s*:.*|Appendix\s+[A-Z].*|References|Acknowledgments?|Author Contributions.*|'
    r'Funding.*|Conflicts of Interest.*|Institutional Review.*|Informed Consent.*|Data Availability.*|'
    r'Artificial Intelligence.*|Abbreviations.*|Nomenclature.*|\d+(\.\d+)*\.\s+\S.*)$')

DROP_RE = [
    re.compile(r'^(Sensors|Appl\.\s*Sci\.|Information|Sustainability|Energies|Electronics|Future Internet|Mathematics|JMSE|J\.\s*Mar\.\s*Sci\.\s*Eng\.)\s*,?\s*\d{4}'),
    re.compile(r'^\d+\s+of\s+\d+$'),
    re.compile(r'^https?://doi\.org/\S+$'),
    re.compile(r'^(Article|Review|Communication)$'),
    re.compile(r'^(Academic Editors?|Received|Revised|Accepted|Published)\s*:'),
    re.compile(r'^(Copyright|Licensee MDPI|This article is an open access|distributed under the terms|conditions of the Creative|Attribution \(CC BY\)|licenses/by)'),
    re.compile(r'^\d+,\s*\d+\.\s*(https?://|$)'),
    re.compile(r'^Citation\s*:'),
    re.compile(r'^\(https?://'),
    re.compile(r'^.{0,50}(Sensors|Appl\.\s*Sci\.|Information|Sustainability|Energies|Electronics|Future Internet)\s+20\d{2}\s*,\s*\d+'),
]

def is_frag(t):
    """Margin splinters: short author-fragment lines etc."""
    if 'creativecommons.org' in t:
        return True
    if len(t) < 70 and t.endswith(';') and ',' in t:
        return True
    if TITLE and len(t) > 12 and t.lower() in TITLE.lower():
        return True
    if len(t) < 60 and re.search(r'[A-ZÀ-Ž][a-zà-žéèê]+,\s+[A-Z]\.', t):
        return True
    if len(t) < 80 and 'doi.org/10' in t:
        return True
    if len(t) < 80 and re.search(r'(Sustainability|Sensors|Information|Energies|Electronics|Appl\.\s*Sci\.)\s+20\d{2}', t):
        return True
    if len(t) < 20 and re.match(r'^[a-z]{2,4}\d{5,}$', t):
        return True
    if (len(t) < 40 and re.match(r'^[A-Z][a-z]+ [A-Z][a-zé]+$', t)
            and not t.endswith(('.', '!', '?', ':', ';'))):
        return True
    return False

def is_drop(t):
    return any(r.match(t) for r in DROP_RE)

def line_style(spans):
    """'bold' if all bold, 'ital' if all italic, else 'mixed'."""
    kinds = set()
    for s in spans:
        if not s['text'].strip():
            continue
        f = s['font']
        if 'Bold' in f or 'bold' in f:
            kinds.add('b')
        elif 'Ital' in f or 'Oblique' in f or 'ital' in f:
            kinds.add('i')
        else:
            kinds.add('r')
    if kinds == {'b'}:
        return 'bold'
    if kinds == {'i'}:
        return 'ital'
    return 'mixed'

def is_heading_line(text, style):
    if len(text) >= 170:
        return False
    if text.startswith('Figure') or text.startswith('Table'):
        return False
    if style not in ('bold', 'ital'):
        return False
    return bool(HEAD_RE.match(text))

# Pass 1: ordered items: ('h', text) or ('p', text)
items = []
for pno in range(len(doc)):
    page = doc[pno]
    d = page.get_text('dict', sort=True)
    for b in d['blocks']:
        if b.get('type', 0) != 0:
            continue
        blines = []
        for l in b.get('lines', []):
            lt = fix(''.join(s['text'] for s in l['spans']))
            # de-hyphenate wrap within block: handle at join time
            blines.append((lt, line_style(l['spans'])))
        # split block into heading lines + body
        i = 0
        while i < len(blines):
            lt = re.sub(r'[ \t]+', ' ', blines[i][0]).strip()
            st = blines[i][1]
            if lt and is_heading_line(lt, st):
                items.append(('h', lt))
                i += 1
            else:
                # rest of block = one paragraph
                rest = []
                while i < len(blines):
                    t = re.sub(r'[ \t]+', ' ', blines[i][0]).strip()
                    if t and is_heading_line(t, blines[i][1]):
                        break
                    rest.append(blines[i][0])
                    i += 1
                para = '\n'.join(r.strip() for r in rest)
                para = fix(para)
                para = re.sub(r'(\w)-\n([A-Za-z0-9])', r'\1\2', para)
                para = re.sub(r'\s+', ' ', para).strip()
                if para and not is_drop(para) and not is_frag(para):
                    items.append(('p', para))

# Cut front matter before Abstract
start = 0
for i, (k, t) in enumerate(items):
    if k == 'h' and t == 'Abstract':
        start = i
        break
items = items[start:]

# Cut publisher disclaimer
end = len(items)
for i, (k, t) in enumerate(items):
    if t.startswith('Disclaimer/Publisher'):
        end = i
        break
items = items[:end]

# Split off references (use the LAST References heading: table interiors
# may contain a bold 'References' column header)
ref_idx = None
for i, (k, t) in enumerate(items):
    if k == 'h' and t == 'References':
        ref_idx = i
body = items[:ref_idx] if ref_idx is not None else items
refitems = items[ref_idx + 1:] if ref_idx is not None else []

# Merge continuation paragraphs: a body para starting with a lowercase letter
# continues the previous para (figure/table split the block), unless previous
# is a caption or list item.
CAP_RE = re.compile(r'^(Figure|Table)\s+\d+[A-Za-z]?\.\s')
merged = []
for k, t in body:
    if (k == 'p' and merged and merged[-1][0] == 'p' and t and t[0].islower()
            and not CAP_RE.match(merged[-1][1])
            and not CAP_RE.match(t)
            and not t.startswith(('•', '-', '–'))):
        merged[-1] = ('p', merged[-1][1] + ' ' + t)
    else:
        merged.append((k, t))
body = merged

sections = []
cur = {'h': '', 'paras': []}
for k, t in body:
    if k == 'h':
        if t.startswith('Keywords'):
            cur['paras'].append(t)
            continue
        if cur['h'] or cur['paras']:
            # dedupe repeated identical heading (running heads)
            if not (sections and cur['h'] == '' and not cur['paras']):
                sections.append(cur)
        # skip duplicate heading equal to previous section heading
        if sections and sections[-1]['h'] == t and not cur['paras'] and not cur['h']:
            cur = {'h': '', 'paras': []}
            continue
        cur = {'h': t, 'paras': []}
    else:
        if t == cur['h']:
            continue
        if cur['paras'] and t == cur['paras'][-1]:
            continue
        cur['paras'].append(t)
if cur['h'] or cur['paras']:
    sections.append(cur)
# drop empty sections
sections = [s for s in sections if s['h'] or s['paras']]
if sections and not sections[0]['h']:
    sections[0]['h'] = 'Abstract'

# Reassemble refs: concatenate, split on strict sequential numbers 1..N
reftext = ' '.join(t for k, t in refitems)
reftext = re.sub(r'\s+', ' ', reftext)
refs = []
matches = list(re.finditer(r'(?:(?<=\s)|^)(\d{1,3})\.\s+(?=\S)', reftext))
expected = 1
bounds = []
for m in matches:
    if int(m.group(1)) == expected:
        bounds.append((m.start(), m.end()))
        expected += 1
out = []
if bounds:
    for j, (s, e) in enumerate(bounds):
        ns = bounds[j + 1][0] if j + 1 < len(bounds) else len(reftext)
        out.append(reftext[e:ns].strip())
    print(f'refs parsed 1..{expected-1}', file=sys.stderr)
else:
    print('WARN: ref parse failed, head=', repr(reftext[:120]), file=sys.stderr)
    out = [reftext]

json.dump({'sections': sections, 'refs': out}, open(out_path, 'w'), ensure_ascii=False, indent=1)
print(f'sections={len(sections)} refs={len(out)}')
for s in sections:
    print(f"  [{s['h'][:70]}] paras={len(s['paras'])} words={sum(len(p.split()) for p in s['paras'])}")
