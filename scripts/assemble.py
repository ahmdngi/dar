#!/usr/bin/env python3
"""Assemble final bilingual viewer.
Usage: assemble.py <slug> <cur-en.json> <ar1.json> [<ar2.json> ...]
Reads papers/<slug>/index.html, replaces AR/EN lang-div innards + ref <ol>.
Run with /usr/bin/python3 (or any python3).
"""
import json, re, sys, html

slug, cur_path, *ar_paths = sys.argv[1:]
en = json.load(open(cur_path))
arsecs = []
for p in ar_paths:
    arsecs.extend(json.load(open(p))['sections'])

assert len(arsecs) == len(en['sections']), (len(arsecs), len(en['sections']))
for i, (es, an) in enumerate(zip(en['sections'], arsecs)):
    assert len(es['blocks']) == len(an['blocks']), (i, es['h'], len(es['blocks']), len(an['blocks']))
    for j, (eb, ab) in enumerate(zip(es['blocks'], an['blocks'])):
        assert eb[0] == ab['t'], (i, j, es['h'], eb[0], ab['t'])

def render(sections, ar):
    out = []
    for es, an in zip(sections, arsecs if ar else sections):
        h = an['h'] if ar else es['h']
        blocks = an['blocks'] if ar else es['blocks']
        out.append('  <section>')
        out.append(f'    <h2>{html.escape(h)}</h2>')
        for b in blocks:
            t, x = (b['t'], b['x']) if ar else (b[0], b[1])
            if t in ('t', 'h'):
                out.append('    ' + x)
            else:
                out.append(f'    <p>{html.escape(x)}</p>')
        out.append('  </section>')
    return '\n'.join(out)

ar_html = render(en['sections'], True)
en_html = render(en['sections'], False)

path = f'papers/{slug}/index.html'
c = open(path).read()

def sub_lang(c, lang, new_inner):
    if lang == 'ar':
        m = re.search(r'(<div class="lang-content ar active">)(.*?)(</div>\s*\n\s*<!--)', c, re.S)
    else:
        m = re.search(r'(<div class="lang-content en">)(.*?)(</div>\s*\n\s*</div><!-- /paper-content -->|</div>\s*\n\s*\n</div><!-- /container -->)', c, re.S)
        if not m:
            m = re.search(r'(<div class="lang-content en">)(.*?)(</div>)', c, re.S)
            # must match the LAST </div> before /paper-content or refs; find by locating ref-section
    assert m, f'lang div not found: {lang}'
    return c[:m.start(2)] + '\n' + new_inner + '\n' + c[m.end(2):]

c = sub_lang(c, 'ar', ar_html)

# EN div: replace content between its open tag and the div-close preceding /paper-content or References
mref = re.search(r'<!-- References -->', c)
assert mref
en_open = c.find('<div class="lang-content en">')
assert en_open != -1
en_open_end = c.find('>', en_open) + 1
# find last </div> before mref
en_close = c.rfind('</div>', en_open_end, mref.start())
c = c[:en_open_end] + '\n' + en_html + '\n' + c[en_close:]

# refs
ref_html = '\n'.join('      <li>' + html.escape(r) + '</li>' for r in en['refs'])
c2 = re.sub(r'(<ol dir="ltr">).*?(</ol>)', lambda m: m.group(1) + '\n' + ref_html + '\n    ' + m.group(2), c, flags=re.S)
if c2 == c:
    assert ref_html.split('\n')[0] in c, 'ref ol missing and not replaced'
    print('(refs already current)', file=sys.stderr)
c = c2

open(path, 'w').write(c)
print(f'{slug}: wrote {len(c)} bytes, {len(en["sections"])} sections, {len(en["refs"])} refs')
