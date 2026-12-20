#!/usr/bin/env python3
"""Semantic layer of DAR verification: does the Arabic paragraph say what the English one says?

The deterministic gates count words, sections, citations and source hashes. None of them can see a
mistranslated clause, a dropped sentence inside a paragraph that still has the right word count, or
a number rendered wrongly in Arabic. This script samples EN/AR paragraph pairs deterministically
and asks Jev (TypeSafe System One) three typed questions per pair:

    same_claims    noul   does AR cover every claim of EN and add nothing?
    numbers_match  noul   do the numeric values match?
    verdict        choice faithful | truncated | altered_numbers | extended

Jev is a judge, not a data source: it sees only the pair that is passed to it, and its answers are
probabilities. The thresholds live in this file, verdicts are written to a side file, and nothing
here edits a viewer. A flagged pair goes to a person.

Usage:
  /usr/bin/python3 scripts/jev-semantic.py <slug> [<slug> ...]
  /usr/bin/python3 scripts/jev-semantic.py --all [--max-papers N] [--pairs N]
"""
import html
import json
import os
import re
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPERS = os.path.join(ROOT, 'papers')
REPORT = '/root/user-notes/dar-jev-semantic.json'
ENDPOINT = 'https://api.typesafe.ai/v1/systemone'

SAME_CLAIMS_FLAG = 0.50
NUMBERS_FLAG = 0.50
LEN_RATIO_FLOOR = 0.60      # Arabic runs shorter than English; below this or above the cap is suspicious
LEN_RATIO_CEIL = 1.35
MAX_PAIRS_PER_PAPER = 12
MIN_WORDS = 25
MAX_CHARS = 6000          # pass the WHOLE paragraph or skip it — never a truncated half

TAG = re.compile(r'<div\b[^>]*>|</div\s*>', re.I)
QUESTIONS = {
    'same_claims': {
        'type': 'noul',
        'instructions': 'Does the Arabic paragraph state the same claims as the English paragraph, '
                        'without adding claims of its own and without dropping any claim the English '
                        'paragraph makes?',
        'criteria': {'true': 'the Arabic covers every claim in the English paragraph and adds nothing',
                     'false': 'a claim is missing, altered, or added'}},
    'numbers_match': {
        'type': 'noul',
        'instructions': 'Do the numeric values (counts, percentages, years, sample sizes) in the '
                        'Arabic paragraph match those in the English paragraph?'},
    'verdict': {
        'type': 'choice',
        'instructions': 'Judge the Arabic paragraph purely as a translation of the English paragraph.',
        'criteria': {'faithful': 'same claims and same numbers, nothing added',
                     'truncated': 'the Arabic paragraph stops early or omits a claim',
                     'altered_numbers': 'the Arabic paragraph gives a different numeric value',
                     'extended': 'the Arabic paragraph adds content the English one does not have'}},
}


def api_key():
    key = os.environ.get('TYPESAFE_API_KEY')
    if key:
        return key
    env = '/root/.hermes/.env'
    if os.path.exists(env):
        for line in open(env, encoding='utf-8'):
            if line.startswith('TYPESAFE_API_KEY='):
                return line.split('=', 1)[1].strip().strip('"').strip("'")
    return None


def block(raw, lang):
    m = re.search(r'<div[^>]*class="lang-content %s[^"]*"[^>]*>' % lang, raw)
    if not m:
        return ''
    start, depth, i = m.end(), 1, m.end()
    while depth > 0:
        t = TAG.search(raw, i)
        if not t:
            break
        depth += 1 if t.group(0).lower().startswith('<div') else -1
        i = t.end()
    return raw[start:i]


def clean(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


def sections(text):
    return [m.group(1) for m in re.finditer(r'<section[^>]*>(.*?)</section>', text, re.S)]


def paras(chunk):
    return [clean(p) for p in re.findall(r'<p[^>]*>(.*?)</p>', chunk, re.S)]


def sample_pairs(raw, limit):
    """Deterministic: section order, paragraph 0 of every section, then the middle paragraph of
    the longer sections. Alignment is by section and index — never by a filtered global list."""
    en_secs, ar_secs = sections(block(raw, 'en')), sections(block(raw, 'ar'))
    out = []
    for si, (ce, ca) in enumerate(zip(en_secs, ar_secs)):
        pe, pa = paras(ce), paras(ca)
        if len(pe) != len(pa) or not pe:   # parity gate's business; skip rather than mispair
            continue
        picks = [0]
        if len(pe) >= 4:
            picks.append(len(pe) // 2)
        for pi in picks:
            e, a = pe[pi], pa[pi]
            if len(e.split()) < MIN_WORDS or len(a.split()) < MIN_WORDS:
                continue
            if len(e) > MAX_CHARS or len(a) > MAX_CHARS:
                continue
            out.append({'ref': f's{si}p{pi}', 'en': e, 'ar': a})
            if len(out) >= limit:
                return out
    return out


def deterministic_signals(pair):
    """Cheap evidence computed in code, printed beside a Jev flag so triage is one glance.

    A citation-dense paragraph can score a low `same_claims` while being a faithful translation;
    identical citation groups and a normal Arabic/English length ratio are the counter-evidence.
    """
    grp = re.compile(r'\[[0-9,\u2013\u2014\-\s]+\]')
    cites_en, cites_ar = grp.findall(pair['en']), grp.findall(pair['ar'])
    nums_en = set(re.findall(r'\d+(?:\.\d+)?', re.sub(r'\[[^\]]*\]', ' ', pair['en'])))
    nums_ar = set(re.findall(r'\d+(?:\.\d+)?', re.sub(r'\[[^\]]*\]', ' ', pair['ar'])))
    len_ratio = len(pair['ar']) / max(1, len(pair['en']))
    return {'cites_match': cites_en == cites_ar,
            'cites': len(cites_en),
            'numbers_en_not_ar': sorted(nums_en - nums_ar)[:5],
            'len_ratio': round(len_ratio, 3)}


def ask(key, pair):
    payload = {'model': 'jev-latest',
               'state': {'english_paragraph': pair['en'], 'arabic_paragraph': pair['ar']},
               'questions': QUESTIONS}
    req = urllib.request.Request(ENDPOINT, data=json.dumps(payload).encode(),
                                 headers={'Authorization': 'Bearer ' + key,
                                          'Content-Type': 'application/json'}, method='POST')
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read().decode())


def judge_paper(key, slug, pairs):
    viewer = os.path.join(PAPERS, slug, 'index.html')
    raw = open(viewer, encoding='utf-8').read()
    picked = sample_pairs(raw, pairs)
    rows, errors = [], []
    for pair in picked:
        for attempt in (1, 2):
            try:
                rows.append(evaluate(key, pair))
                break
            except Exception as exc:
                if attempt == 2:
                    errors.append('%s/%s: %s %s' % (slug, pair['ref'], type(exc).__name__, exc))
                else:
                    time.sleep(2)
    return rows, errors


def is_flagged(r):
    """Threshold logic in code. Calibration note (2026-12-20, 22 rebuilt viewers, ~260 pairs):
    two faithful paragraphs scored same_claims 0.49 and 0.28 while the verdict said `faithful` —
    an Arabic sentence that is restructured trips the "adds nothing" clause. So same_claims alone
    is not a flag: it flags only alongside an abnormal length ratio. A non-faithful verdict or a
    low numbers_match always flags."""
    sig = r.get('signals') or {}
    ratio = sig.get('len_ratio', 1.0)
    if r['verdict'] != 'faithful' or r['numbers_match'] < NUMBERS_FLAG:
        return True
    return r['same_claims'] < SAME_CLAIMS_FLAG and not (LEN_RATIO_FLOOR <= ratio <= LEN_RATIO_CEIL)


def evaluate(key, pair):
    res = ask(key, pair)
    a = res['answers']
    return {'ref': pair['ref'],
            'same_claims': round(a['same_claims']['noul'], 3),
            'numbers_match': round(a['numbers_match']['noul'], 3),
            'verdict': a['verdict']['choice'],
            'confidence': round(a['verdict']['confidence'], 3),
            'model': res.get('model'),
            'signals': deterministic_signals(pair),
            'en_head': pair['en'][:90], 'ar_head': pair['ar'][:60]}


def self_test(key):
    """Prove the checks fire: a truncated Arabic paragraph and an altered number must both flag."""
    slug = 'ais-ship-behavior-jmse'
    raw = open(os.path.join(PAPERS, slug, 'index.html'), encoding='utf-8').read()
    pairs = sample_pairs(raw, 3)
    assert len(pairs) >= 2, 'no pairs to build controls from'
    base = pairs[0]
    trunc = {'ref': 'control-truncated', 'en': base['en'],
             'ar': base['ar'][: max(80, int(len(base['ar']) * 0.55))]}
    assert trunc['ar'] != base['ar']
    src = next((p for p in pairs if re.search(r'\d', p['ar'])), pairs[1])
    m = re.search(r'\d+', src['ar'])
    if m:
        altered = src['ar'][:m.start()] + str(int(m.group(0)) + 7) + src['ar'][m.end():]
    else:
        altered = src['ar'] + ' 1970'
    changed = {'ref': 'control-number-changed', 'en': src['en'], 'ar': altered}
    assert changed['ar'] != src['ar']
    ok = True
    for ctl in (trunc, changed):
        r = evaluate(key, ctl)
        flagged = is_flagged(r)
        ok = ok and flagged
        print('  %-22s verdict %-16s same_claims %.2f numbers %.2f -> %s'
              % (ctl['ref'], r['verdict'], r['same_claims'], r['numbers_match'],
                 'FLAGGED (correct)' if flagged else 'MISSED — threshold too loose'))
    print('self-test:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


def main():
    if '--self-test' in sys.argv:
        key = api_key()
        if not key:
            print('FAIL: TYPESAFE_API_KEY not found (env or /root/.hermes/.env)', file=sys.stderr)
            return 2
        return self_test(key)

    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    pairs = MAX_PAIRS_PER_PAPER
    max_papers = None
    for a in sys.argv[1:]:
        if a.startswith('--pairs='):
            pairs = int(a.split('=', 1)[1])
        if a.startswith('--max-papers='):
            max_papers = int(a.split('=', 1)[1])

    if '--all' in sys.argv:
        args = sorted(d for d in os.listdir(PAPERS)
                      if os.path.isfile(os.path.join(PAPERS, d, 'index.html')))
        if max_papers:
            args = args[:max_papers]
    if not args:
        print('usage: jev-semantic.py <slug> ... | --all [--max-papers=N] [--pairs=N]')
        return 2

    key = api_key()
    if not key:
        print('FAIL: TYPESAFE_API_KEY not found (env or /root/.hermes/.env)', file=sys.stderr)
        return 2

    report = {}
    if os.path.exists(REPORT):
        try:
            report = json.load(open(REPORT, encoding='utf-8'))
        except Exception:
            report = {}

    flagged, all_errors, total_pairs = [], [], 0
    for slug in args:
        rows, errors = judge_paper(key, slug, pairs)
        total_pairs += len(rows)
        all_errors += errors
        bad = [r for r in rows if is_flagged(r)]
        report[slug] = {'judged_at': time.strftime('%Y-%m-%dT%H:%M:%S'),
                        'pairs': len(rows), 'flagged': len(bad), 'rows': rows}
        print('%-46s pairs %2d  flagged %d' % (slug, len(rows), len(bad)))
        for r in bad:
            sig = r.get('signals', {})
            print('    %-8s same_claims %.2f numbers %.2f verdict %s (conf %.2f)'
                  % (r['ref'], r['same_claims'], r['numbers_match'], r['verdict'], r['confidence']))
            print('       code: cites_match=%s (%d groups) len_ratio=%.2f numbers_EN_not_AR=%s'
                  % (sig.get('cites_match'), sig.get('cites', 0), sig.get('len_ratio', 0),
                     sig.get('numbers_en_not_ar') or 'none'))
            print('       EN: %s' % r['en_head'])
            print('       AR: %s' % r['ar_head'])
            flagged.append((slug, r))

    json.dump(report, open(REPORT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('\n%d paper(s), %d pair(s) judged, %d flagged for review, %d request error(s)'
          % (len(args), total_pairs, len(flagged), len(all_errors)))
    for e in all_errors[:5]:
        print('  ERROR', e)
    print('report: %s' % REPORT)
    return 1 if all_errors else 0


if __name__ == '__main__':
    sys.exit(main())
