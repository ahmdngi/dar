#!/usr/bin/env python3
"""Curate rnn-architectures-review-information extraction into final EN blocks.
Blocks: ('p', text) or ('t', html_table_en). Writes /tmp/cur-rnn-architectures-review-information.json
Tables 1-6 rebuilt from flattened extraction (Table 2 cell order vision-verified
against the PDF). Equation fragments split across lines are merged (line-break repair).
Run with /usr/bin/python3.
"""
import json, html, re

d = json.load(open('/tmp/fitz-rnn-architectures-review-information.json'))
S = {s['h']: s for s in d['sections']}


def T(headers, rows):
    h = ''.join(f'<th>{html.escape(x)}</th>' for x in headers)
    r = ''.join('<tr>' + ''.join(f'<td>{html.escape(c)}</td>' for c in row) + '</tr>' for row in rows)
    return f'<table>\n<tr>{h}</tr>\n{r}\n</table>'


def P(lst):
    return [('p', x) for x in lst]


final = []


def sec(h, blocks):
    final.append({'h': h, 'blocks': blocks})


REFY = re.compile(r'\[(\d+)\]\s+(\d{4})\s')
AUTH = re.compile(r'[A-ZÀ-Þ][A-Za-zÀ-ž\-.’\']*(?:\s+(?:et al\.|and|de|La|Fortelle|[A-ZÀ-Þ][A-Za-zÀ-ž\-.’\']*))*\s+\[\d+\]\s+\d{4}\s')


def parse_rows(para, domains=None):
    """Split concatenated 'Author [N] YYYY desc' table text into (ref, year, desc) rows.
    domains: list of known domain labels; text before first row must match one or be ''.
    Returns (first_domain_or_None, rows)."""
    nrefs = len(re.findall(r'\[\d+\]', para))
    ms = list(AUTH.finditer(para))
    assert len(ms) == nrefs, (para[:60], len(ms), nrefs)
    pre = para[:ms[0].start()].strip()
    dom = None
    if domains is not None:
        if pre:
            assert pre in domains, pre
            dom = pre
    else:
        assert pre == '', pre
    rows = []
    for j, m in enumerate(ms):
        end = ms[j + 1].start() if j + 1 < len(ms) else len(para)
        mt = re.match(r'(.+?)\s*\[(\d+)\]\s+(\d{4})\s*$', m.group(0).strip())
        assert mt, m.group(0)
        author = mt.group(1).strip() + f' [{mt.group(2)}]'
        assert 1 <= len(author) <= 45 and author[0].isupper(), (para[:60], author)
        desc = para[m.end():end].strip()
        assert desc, (author, para[:60])
        rows.append((author, mt.group(3), desc))
    return dom, rows


# Abstract: drop journal-name splinter
abs_paras = S['Abstract']['paras']
assert abs_paras[0] == 'information', abs_paras[0]
sec('Abstract', P(abs_paras[1:]))

# 1. Introduction: drop author-name + license-tail splinters
s1 = S['1. Introduction']['paras']
assert s1[1] == 'García', s1[1]
assert s1[3] == '4.0/).', s1[3]
sec('1. Introduction', P([s1[0], s1[2]] + s1[4:]))

# 2. Related Works + Table 1
s2 = S['2. Related Works']['paras']
assert s2[8] == 'Table 1. Summary of related reviews on RNNs.', s2[8]
assert s2[9] == 'Reference Year Description', s2[9]
assert s2[11] == 'Table 1. Cont.', s2[11]
assert s2[12] == 'Reference Year Description', s2[12]
_, r1a = parse_rows(s2[10])
_, r1b = parse_rows(s2[13])
assert len(r1a) == 8 and len(r1b) == 8, (len(r1a), len(r1b))
assert r1a[0][0] == 'Zaremba et al. [30]' and r1a[0][1] == '2014', r1a[0]
assert r1b[-1][0] == 'Al-Selwi et al. [29]' and r1b[-1][1] == '2024', r1b[-1]
t1 = T(['Reference', 'Year', 'Description'], [list(r) for r in r1a + r1b])
b2 = P(s2[:8]) + [('p', s2[8]), ('t', t1)]
sec('2. Related Works', b2)

sec('3. Fundamentals of RNNs', P(S['3. Fundamentals of RNNs']['paras']))
sec('3.1. Basic Architecture and Working Principle of Standard RNNs',
    P(S['3.1. Basic Architecture and Working Principle of Standard RNNs']['paras']))

# 3.2: merge equation line-break splits (eq 5 complete; eq 6 fragment joins its block)
s32 = S['3.2. Activation Functions']['paras']
assert s32[2] == '( z if z > 0', s32[2]
assert s32[3] == '(5) σh(z) = αz otherwise', s32[3]
assert s32[4] == '( z if z > 0', s32[4]
assert s32[5].startswith('(6) σh(z) = α(ez −1) otherwise where'), s32[5][:40]
b32 = P(s32[:2]) + [('p', s32[2] + ' ' + s32[3]), ('p', s32[4] + ' ' + s32[5])] + P(s32[6:])
sec('3.2. Activation Functions', b32)

# 3.3: merge display-equation fragments into one paragraph
s33 = S['3.3. The Vanishing and Exploding Gradient Problems']['paras']
assert s33[1].endswith('many Jacobian matrices:'), s33[1][-40:]
assert s33[2] == '=', s33[2]
assert s33[3] == 'Jk, (10)', s33[3]
assert s33[4].startswith('∂ht ∂ht−n t−1 ∏ k=t−n where Jk is the Jacobian'), s33[4][:50]
b33 = P(s33[:2]) + [('p', s33[2] + ' ' + s33[3] + ' ' + s33[4])] + P(s33[5:])
sec('3.3. The Vanishing and Exploding Gradient Problems', b33)

# 3.4: merge equation (11)/(12) line splits
s34 = S['3.4. Bidirectional RNNs']['paras']
assert s34[1].startswith('−→ h t = σh(Wxhxt + Whh'), s34[1][:40]
assert s34[2].endswith('←− h t = σh(Wxhxt + Whh'), s34[2][-40:]
assert s34[3].startswith('←− h t+1 + bh). (12)'), s34[3][:40]
b34 = P(s34[:1]) + [('p', s34[1] + ' ' + s34[2] + ' ' + s34[3])] + P(s34[4:])
sec('3.4. Bidirectional RNNs', b34)

sec('3.5. Deep RNNs', P(S['3.5. Deep RNNs']['paras']))
sec('4. Advanced Variants of RNNs', P(S['4. Advanced Variants of RNNs']['paras']))
sec('4.1. Long Short-Term Memory Networks',
    P(S['4.1. Long Short-Term Memory Networks']['paras']))
sec('4.2. Bidirectional LSTM', P(S['4.2. Bidirectional LSTM']['paras']))
sec('4.3. Gated Recurrent Units', P(S['4.3. Gated Recurrent Units']['paras']))

# 4.4 + Table 2 (cell order vision-verified against PDF page 12)
s44 = S['4.4. Other Notable Variants']['paras']
assert s44[9] == 'The various RNN architectures are summarized in Table 2.', s44[9]
assert s44[10] == 'Table 2. Comparative overview of RNN architectures.', s44[10]
assert s44[11] == 'RNN Type Key Features Gradient Stability Typical Applications', s44[11]
cells = s44[12:42]
assert len(cells) == 30, len(cells)
assert cells[0] == 'Basic RNN Simple structure with short-term memory', cells[0]
assert cells[3] == 'LSTM', cells[3]
t2rows = [
    ['Basic RNN', 'Simple structure with short-term memory',
     'High risk of vanishing gradients', 'Simple sequence tasks like text generation'],
    ['LSTM', 'Long-term memory with input, forget, and output gates',
     'Stable, handles vanishing gradients well', 'Language translation, speech recognition'],
    ['GRU', 'Simplified LSTM with fewer gates',
     'Stable, handles vanishing gradients effectively', 'Tasks requiring faster training than LSTM'],
    ['Bidirectional RNN', 'Processes data in both forward and backward directions for better context understanding',
     'Medium stability, depends on depth', 'Speech recognition and sentiment analysis'],
    ['Deep RNN', 'Multiple RNN layers are stacked to learn hierarchical features',
     'Variable, and the risk of vanishing gradients increases with depth',
     'Complex sequence modeling like video processing'],
    ['ESN', 'Fixed hidden layer weights, trained only at the output',
     'Not applicable as training bypasses typical gradient issues',
     'Time series prediction and system control'],
    ['Peephole LSTM', 'Adds peephole connections to LSTM gates',
     'Stable and similar to LSTM', 'Recognition of complex temporal patterns like musical notation'],
    ['IndRNN', 'Allows training of deeper networks by maintaining independence between time steps',
     'Reduces risk of vanishing and exploding gradients',
     'Very long sequences, such as in video processing or long text generation'],
]
flat = [c for r in t2rows for c in r]
# extraction glues type+features for Basic RNN and GRU into one para
glued = [c for c in cells]
assert glued[0] == 'Basic RNN Simple structure with short-term memory', glued[0]
assert 'GRU Simplified LSTM with fewer gates' in glued, glued
exp = flat[:]
exp.remove('Basic RNN')
exp[exp.index('Simple structure with short-term memory')] = 'Basic RNN Simple structure with short-term memory'
exp.remove('GRU')
exp[exp.index('Simplified LSTM with fewer gates')] = 'GRU Simplified LSTM with fewer gates'
assert sorted(exp) == sorted(glued), 'T2 cell mismatch'
t2 = T(['RNN Type', 'Key Features', 'Gradient Stability', 'Typical Applications'], t2rows)
sec('4.4. Other Notable Variants', P(s44[:10]) + [('p', s44[10]), ('t', t2)])

sec('5. Innovations in RNN Architectures and Training Methodologies',
    P(S['5. Innovations in RNN Architectures and Training Methodologies']['paras']))
sec('5.1. Hybrid Architectures', P(S['5.1. Hybrid Architectures']['paras']))

# 5.2: merge optimization-problem equation split
s52 = S['5.2. Neural Architecture Search']['paras']
assert s52[1] == 'A∗= arg max', s52[1]
assert s52[2].startswith('A∈S Accuracy(A), (35) where'), s52[2][:40]
sec('5.2. Neural Architecture Search',
    P(s52[:1]) + [('p', s52[1] + ' ' + s52[2])] + P(s52[3:]))

sec('5.3. Advanced Optimization Techniques',
    P(S['5.3. Advanced Optimization Techniques']['paras']))
sec('5.4. RNNs with Attention Mechanisms',
    P(S['5.4. RNNs with Attention Mechanisms']['paras']))

# 5.5: merge attention-equation fragments into one paragraph
s55 = S['5.5. RNNs Integrated with Transformer Models']['paras']
assert s55[1] == '!', s55[1]
assert s55[2] == 'QKT', s55[2]
assert s55[3] == 'Attention(Q, K, V) = softmax', s55[3]
assert s55[4] == 'V, (41)', s55[4]
assert s55[5].startswith('√dk where Q, K, and V are the query'), s55[5][:40]
merged55 = ' '.join(s55[1:6])
sec('5.5. RNNs Integrated with Transformer Models',
    P(s55[:1]) + [('p', merged55)] + P(s55[6:]))

# 6 + Table 3 (cont. part merged)
s6 = S['6. Public Datasets for RNN Research']['paras']
assert s6[1] == 'Table 3. Public datasets for studying RNNs.', s6[1]
assert s6[2] == 'Dataset Name Application Description', s6[2]
assert s6[3] == 'Penn Treebank [105]', s6[3]
assert s6[4] == 'Natural language processing', s6[4]
assert s6[6] == 'IMDB Reviews [106] Sentiment analysis', s6[6]
assert s6[8] == 'MNIST Sequential [107] Image recognition', s6[8]
assert s6[10] == 'Table 3. Cont.', s6[10]
assert s6[11] == 'Dataset Name Application Description', s6[11]
assert s6[12] == ('TIMIT Speech Corpus [108] Speech recognition '
                  'An annotated speech database used for automatic speech recognition systems'), s6[12][:60]
assert s6[13] == 'Text categorization', s6[13]
assert s6[15] == 'Reuters-21578 Text Categorization Collection [109]', s6[15]
assert s6[16] == 'Time series analysis', s6[16]
assert s6[17] == 'UCI ML Repository: Time Series Data [110]', s6[17]
assert s6[19] == 'CORe50 Dataset [111] Object Recognition', s6[19]
t3rows = [
    ['Penn Treebank [105]', 'Natural language processing', s6[5]],
    ['IMDB Reviews [106]', 'Sentiment analysis', s6[7]],
    ['MNIST Sequential [107]', 'Image recognition', s6[9]],
    ['TIMIT Speech Corpus [108]', 'Speech recognition',
     'An annotated speech database used for automatic speech recognition systems'],
    ['Reuters-21578 Text Categorization Collection [109]', 'Text categorization', s6[14]],
    ['UCI ML Repository: Time Series Data [110]', 'Time series analysis', s6[18]],
    ['CORe50 Dataset [111]', 'Object Recognition', s6[20]],
]
t3 = T(['Dataset Name', 'Application', 'Description'], t3rows)
sec('6. Public Datasets for RNN Research', P(s6[:1]) + [('p', s6[1]), ('t', t3)])

DOMS = ['Text generation', 'Sentiment analysis', 'Machine Translation',
        'Speech recognition', 'Time series forecasting',
        'Signal processing', 'Bioinformatics', 'Autonomous vehicles', 'Anomaly detection']


def table_from_paras(paras, caption, header, domains):
    assert paras[0].startswith(caption), paras[0][:60]
    assert paras[1] == header, paras[1]
    cur, rows = None, []
    for p in paras[2:]:
        if p.startswith(('Table ',)) and 'Cont.' in p:
            continue
        if p == header:
            continue
        forced = None
        for dd in domains:
            if p == dd:
                cur = dd
                forced = dd
                p = ''
                break
            if p.startswith(dd + ' '):
                forced = dd
                p = p[len(dd):].strip()
                break
        if not p:
            continue
        _, rs = parse_rows(p, None)
        cur = forced or cur
        assert cur, p[:60]
        rows.extend([(cur,) + r for r in rs])
    return rows


# 7.1 + Table 4
s71 = S['7.1. Natural Language Processing']['paras']
i19 = next(i for i, p in enumerate(s71) if p.startswith('Table 4.'))
assert i19 == 19, i19
t4rows = table_from_paras(s71[i19:], 'Table 4. Summary of applications of RNNs in natural language processing.',
                          'Application Domain Reference Year Methods and Application',
                          ['Text generation', 'Sentiment analysis', 'Machine Translation'])
assert len(t4rows) == 27, len(t4rows)
assert t4rows[0] == ('Text generation', 'Souri et al. [112]', '2018',
                     'RNNs for generating coherent and contextually relevant Arabic text'), t4rows[0]
assert t4rows[6] == ('Text generation', 'Islam [113]', '2019',
                     'Sequence-to-sequence framework using LSTM for improved text generation quality'), t4rows[6]
assert t4rows[7] == ('Text generation', 'Yin et al. [117]', '2018',
                     'Attention mechanisms with RNNs for improved text generation quality'), t4rows[7]
assert t4rows[10][0] == 'Sentiment analysis' and t4rows[10][1] == 'He and McAuley [128]', t4rows[10]
assert t4rows[-1] == ('Machine Translation', 'Zulqarnain et al. [124]', '2024',
                      'Multi-stage feature attention mechanism model using GRU'), t4rows[-1]
assert [r[0] for r in t4rows].count('Text generation') == 10, [r[0] for r in t4rows]
assert [r[0] for r in t4rows].count('Sentiment analysis') == 10, [r[0] for r in t4rows]
assert [r[0] for r in t4rows].count('Machine Translation') == 7, [r[0] for r in t4rows]
t4 = T(['Application Domain', 'Reference', 'Year', 'Methods and Application'],
       [list(r) for r in t4rows])
sec('7.1. Natural Language Processing', P(s71[:i19]) + [('p', s71[i19]), ('t', t4)])

# 7.2, 7.3 + Table 5
sec('7.2. Speech Recognition', P(S['7.2. Speech Recognition']['paras']))
s73 = S['7.3. Time Series Forecasting']['paras']
i10 = next(i for i, p in enumerate(s73) if p.startswith('Table 5.'))
assert i10 == 10, i10
t5rows = table_from_paras(s73[i10:], 'Table 5. Summary of RNNs in speech recognition and time series forecasting.',
                          'Application Domain Reference Year Methods and Application',
                          ['Speech recognition', 'Time series forecasting'])
assert len(t5rows) == 27, len(t5rows)
assert t5rows[0] == ('Speech recognition', 'Hinton et al. [137]', '2012',
                     'Deep neural networks, including RNNs, for speech-to-text systems'), t5rows[0]
assert t5rows[11] == ('Time series forecasting', 'Nelson et al. [149]', '2017',
                      'Hybrid CNN-RNN model for stock price prediction'), t5rows[11]
assert t5rows[-1] == ('Time series forecasting', 'Bhambu et al. [161]', '2024',
                      'Recurrent ensemble deep random vector functional link neural network for financial time series forecasting'), t5rows[-1]
assert [r[0] for r in t5rows].count('Speech recognition') == 11, [r[0] for r in t5rows]
assert [r[0] for r in t5rows].count('Time series forecasting') == 16, [r[0] for r in t5rows]
t5 = T(['Application Domain', 'Reference', 'Year', 'Methods and Application'],
       [list(r) for r in t5rows])
sec('7.3. Time Series Forecasting', P(s73[:i10]) + [('p', s73[i10]), ('t', t5)])

# 7.4-7.7 + Table 6
sec('7.4. Signal Processing', P(S['7.4. Signal Processing']['paras']))
sec('7.5. Bioinformatics', P(S['7.5. Bioinformatics']['paras']))
sec('7.6. Autonomous Vehicles', P(S['7.6. Autonomous Vehicles']['paras']))
s77 = S['7.7. Anomaly Detection']['paras']
i5 = next(i for i, p in enumerate(s77) if p.startswith('Table 6.'))
assert i5 == 5, i5
t6rows = table_from_paras(s77[i5:], 'Table 6. Summary of RNNs in signal processing, bioinformatics, autonomous vehicles, and anomaly detection.',
                          'Application Domain Reference Year Methods and Application',
                          ['Signal processing', 'Bioinformatics', 'Autonomous vehicles', 'Anomaly detection'])
assert len(t6rows) == 22, len(t6rows)
assert t6rows[0] == ('Signal processing', 'Mastoi et al. [163]', '2019',
                     'ESNs for real-time heart rate variability monitoring'), t6rows[0]
assert t6rows[3] == ('Bioinformatics', 'Li et al. [165]', '2019',
                     'RNNs for gene prediction and protein-structure prediction'), t6rows[3]
assert t6rows[8][0] == 'Autonomous vehicles' and t6rows[8][1] == 'Altché and de La Fortelle [173]', t6rows[8]
assert t6rows[14] == ('Anomaly detection', 'Zhou and Paffenroth [182]', '2017',
                      'RNNs in unsupervised anomaly detection with deep autoencoders'), t6rows[14]
assert t6rows[-1] == ('Anomaly detection', 'Altindal et al. [177]', '2024',
                      'LSTM for anomaly detection in time series data'), t6rows[-1]
t6 = T(['Application Domain', 'Reference', 'Year', 'Methods and Application'],
       [list(r) for r in t6rows])
sec('7.7. Anomaly Detection', P(s77[:i5]) + [('p', s77[i5]), ('t', t6)])

sec('8. Challenges and Future Research Directions',
    P(S['8. Challenges and Future Research Directions']['paras']))
for h in ['8.1. Scalability and Efficiency', '8.2. Interpretability and Explainability',
          '8.3. Bias and Fairness', '8.4. Data Dependency and Quality',
          '8.5. Overfitting and Generalization']:
    sec(h, P(S[h]['paras']))

# 9: split Conclusions vs back matter
s9 = S['9. Conclusions']['paras']
assert s9[3].startswith('Institutional Review Board Statement:'), s9[3][:40]
assert s9[4].startswith('Informed Consent Statement:'), s9[4][:40]
assert s9[5].startswith('Data Availability Statement:'), s9[5][:40]
sec('9. Conclusions', P(s9[:3]))
sec('Author Contributions, Funding and Statements', P(s9[3:]))

# Abbreviations -> table
ab = S['Abbreviations']['paras']
assert ab[0] == 'The following abbreviations are used in this manuscript:', ab[0]
terms = ['AI', 'ANN', 'BiLSTM', 'CNN', 'DL', 'GRU', 'LSTM', 'ML', 'NAS', 'NLP',
         'RNN', 'RL', 'SHAPs', 'TPU', 'VAE']
blob = ab[1]
rows, i = [], 0
for t in terms:
    j = blob.find(t, i)
    assert j >= 0, t
    k = blob.find(terms[terms.index(t) + 1], j + 1) if t != terms[-1] else len(blob)
    assert k > j, (t, j, k)
    rows.append([t, blob[j + len(t):k].strip()])
    i = k
assert [blob.find(t) for t in ['AI', 'BiLSTM', 'VAE']] == [0, 57, 405]
assert rows[0] == ['AI', 'Artificial intelligence'], rows[0]
assert rows[-1] == ['VAE', 'Variational autoencoder'], rows[-1]
sec('Abbreviations', [('p', ab[0]), ('t', T(['Abbreviation', 'Definition'], rows))])

refs = d['refs']
assert len(refs) == 196, len(refs)
json.dump({'sections': final, 'refs': refs},
          open('/tmp/cur-rnn-architectures-review-information.json', 'w'), ensure_ascii=False, indent=1)
np_ = sum(1 for s in final for b in s['blocks'] if b[0] == 'p')
nt = sum(1 for s in final for b in s['blocks'] if b[0] == 't')
print(f'sections={len(final)} paras={np_} tables={nt} refs={len(refs)}')
print('EN words:', sum(len(b[1].split()) for s in final for b in s['blocks'] if b[0] == 'p'))
