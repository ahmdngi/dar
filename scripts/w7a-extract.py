#!/usr/bin/env python3
"""Extract clean verbatim sections+paragraphs from pdftotext output of an MDPI paper.
Usage: extract.py <txt> <out.json>
Output: {"sections": [{"h": heading, "paras": [...]}], "refs": [...]}
"""
import re, json, sys

txt_path, out_path = sys.argv[1], sys.argv[2]
raw = open(txt_path, encoding='utf-8', errors='replace').read()

lines = raw.split('\n')
clean = []
for ln in lines:
    s = ln.strip()
    if not s:
        clean.append('')
        continue
    # drop formfeeds/page artifacts
    if s == '\x0c' or s == '':
        clean.append(''); continue
    # running heads like "Sensors 2025, 25, 3923"
    if re.match(r'^(Sensors|Appl\. Sci\.|Information|Sustainability|Energies|JMSE|J\. Mar\. Sci\. Eng\.|Electronics|Future Internet|Mathematics|Machines)\s+\d{4}\s*,', s):
        continue
    if re.match(r'^\d+\s+of\s+\d+$', s):
        continue
    if re.match(r'^https://doi\.org/\S+$', s):
        continue
    if re.match(r'^(Article|Review|Communication)$', s):
        continue
    if re.match(r'^(Academic Editor|Received|Revised|Accepted|Published)\s*:', s):
        continue
    if re.match(r'^(Copyright|Licensee MDPI|This article is an open access|distributed under the terms|conditions of the Creative|Attribution \(CC BY\)|licenses/by)', s):
        continue
    if re.match(r'^(Citation|Affiliation|Correspondence)\s*:', s):
        continue
    clean.append(ln.rstrip())

text = '\n'.join(clean)

# Cut front matter before Abstract
m = re.search(r'\nAbstract\n', text)
if m:
    text = text[m.start()+1:]

# Cut publisher disclaimer at end
m2 = re.search(r'Disclaimer/Publisher', text)
if m2:
    text = text[:m2.start()]

# Split off references
mref = re.search(r'\nReferences\n', text)
body, reftext = text, ''
if mref:
    body = text[:mref.start()]
    reftext = text[mref.end():]

# De-hyphenate: line ends with letter+hyphen, next line starts lowercase
body = re.sub(r'(\w)-\n([a-zà-ž0-9])', r'\1\2', body)
# Join single newlines within paragraphs (keep blank-line breaks)
paras = re.split(r'\n\s*\n', body)
joined = []
for p in paras:
    p = re.sub(r'(?<!\n)\n(?!\n)', ' ', p)
    p = re.sub(r'[ \t]+', ' ', p).strip()
    if p:
        joined.append(p)

# Heading detection
HEAD = re.compile(r'^(Abstract|Keywords\s*:.*|Appendix\b.*|References|Acknowledgments|Author Contributions.*|Funding.*|Conflicts of Interest.*|Institutional Review.*|Informed Consent.*|Data Availability.*|Abbreviations.*|\d+(\.\d+)*\.\s+\S.*)$')
sections = []
cur = {'h': '', 'paras': []}
for p in joined:
    # headings are short single lines
    if len(p) < 140 and HEAD.match(p) and not p.startswith('Figure') and not p.startswith('Table'):
        if cur['h'] or cur['paras']:
            sections.append(cur)
        if p.startswith('Keywords'):
            cur = {'h': '', 'paras': [p]}
        else:
            cur = {'h': p, 'paras': []}
    else:
        if not cur['h'] and not cur['paras']:
            cur['h'] = 'Abstract'
        cur['paras'].append(p)
if cur['h'] or cur['paras']:
    sections.append(cur)

# Reassemble refs: number-alone lines start new ref
refs = []
if reftext.strip():
    reftext = re.sub(r'(\w)-\n([a-zà-ž0-9])', r'\1\2', reftext)
    rparas = [re.sub(r'\s+', ' ', q).strip() for q in re.split(r'\n\s*\n', reftext) if q.strip()]
    buf = ''
    for q in rparas:
        if re.match(r'^\d+\.\s*$', q):
            if buf: refs.append(buf.strip())
            buf = q
        elif re.match(r'^\d+\.\s+\S', q) and buf and re.match(r'^\d+\.\s*$', buf):
            buf = (buf + ' ' + q).strip()
        elif re.match(r'^\d+\.\s+\S', q):
            if buf: refs.append(buf.strip())
            buf = q
        else:
            buf = (buf + ' ' + q).strip()
    if buf: refs.append(buf.strip())

json.dump({'sections': sections, 'refs': refs}, open(out_path, 'w'), ensure_ascii=False, indent=1)
print(f'sections={len(sections)} refs={len(refs)}')
for s in sections:
    print(f"  [{s['h'][:60]}] paras={len(s['paras'])} words={sum(len(p.split()) for p in s['paras'])}")
