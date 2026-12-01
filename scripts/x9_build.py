#!/usr/bin/env python3
"""In-place body rebuild for DAR paper viewers (wave 9b).
Replaces AR/EN lang-div innards + ref <ol> + ref-note <p>. Header/footer/toggle/scripts untouched.
Usage (from per-paper script): x9_build.build(slug, sections, refs)
  sections: list of (h_en, h_ar, [en_paras...], [ar_paras...]) — counts must match; plain text (escaped).
  refs: list of plain-text entries in original order/numbering, complete.
Run with /usr/bin/python3.
"""
import html
import re


def render_secs(sections, ar):
    out = []
    for he, ha, en, arp in sections:
        assert len(en) == len(arp) and len(en) > 0, (he, len(en), len(arp))
        h = ha if ar else he
        paras = arp if ar else en
        d = ' dir="rtl"' if ar else ' dir="ltr"'
        out.append('  <section>')
        out.append(f'    <h2{d}>{html.escape(h, quote=False)}</h2>')
        for p in paras:
            out.append(f'    <p>{html.escape(p, quote=False)}</p>')
        out.append('  </section>')
    return '\n'.join(out)


def build(slug, sections, refs):
    path = f'papers/{slug}/index.html'
    c = open(path).read()

    ar_html = render_secs(sections, True)
    en_html = render_secs(sections, False)

    # AR div: content between open tag and its closing </div> before ENGLISH marker
    m = re.search(r'(<div class="lang-content ar active">)(.*?)(</div>\s*\n\s*<!-- =+ ENGLISH)', c, re.S)
    assert m, f'{slug}: AR div seam not found'
    c = c[:m.start(2)] + '\n' + ar_html + '\n' + c[m.end(2):]

    # EN div: content between open tag and closing </div> before /paper-content
    mref = re.search(r'</div><!-- /paper-content -->', c)
    assert mref, f'{slug}: paper-content seam not found'
    en_open = c.find('<div class="lang-content en">')
    assert en_open != -1, f'{slug}: EN div not found'
    en_open_end = c.find('>', en_open) + 1
    en_close = c.rfind('</div>', en_open_end, mref.start())
    c = c[:en_open_end] + '\n' + en_html + '\n' + c[en_close:]

    # ref note -> complete-list wording
    n = len(refs)
    note = f'Complete reference list as in the original paper (refs 1\u2013{n}).'
    c2 = re.sub(r'(<section class="ref-section">\s*<h2 dir="ltr">References</h2>\s*<p dir="ltr"[^>]*>).*?(</p>)',
                lambda m: m.group(1) + note + m.group(2), c, count=1, flags=re.S)
    if c2 != c:
        c = c2
    assert note in c, f'{slug}: ref-note missing'

    # refs
    ref_html = '\n'.join('      <li>' + html.escape(r, quote=False) + '</li>' for r in refs)
    c2 = re.sub(r'(<ol dir="ltr">).*?(</ol>)', lambda m: m.group(1) + '\n' + ref_html + '\n    ' + m.group(2),
                c, count=1, flags=re.S)
    if c2 != c:
        c = c2
    assert html.escape(refs[0][:40], quote=False) in c, f'{slug}: refs missing'

    open(path, 'w').write(c)
    print(f'{slug}: wrote {len(c)} bytes, {len(sections)} sections, '
          f'{sum(len(s[2]) for s in sections)} paras/lang, {len(refs)} refs')
