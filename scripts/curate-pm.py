#!/usr/bin/env python3
"""Curate predictive-maintenance-smart-ports-sensors extraction into final EN blocks.
Blocks: ('p', text) or ('t', html_table_en). Writes /tmp/cur-pm.json
Run with /usr/bin/python3.
"""
import json, copy, html

d = json.load(open('/tmp/fitz-predictive-maintenance-smart-ports-sensors.json'))
S = {s['h']: s for s in d['sections']}

def T(headers, rows):
    h = ''.join(f'<th>{html.escape(x)}</th>' for x in headers)
    r = ''.join('<tr>' + ''.join(f'<td>{html.escape(c)}</td>' for c in row) + '</tr>' for row in rows)
    return f'<table>\n<tr>{h}</tr>\n{r}\n</table>'

ops = {}

# ---- 5.2 merge paras 0+1 (sentence split across blocks)
s = S['5.2. Methodology']['paras']
assert s[0].endswith('contains') and s[1].startswith('20,210'), (s[0][-40:], s[1][:40])
ops['5.2. Methodology'] = [('p', s[0] + ' ' + s[1])] + [('p', x) for x in s[2:]]

# ---- 4.2 equation fix
s = S['4.2. Methodology']['paras']
EQ = '{ |F<sub>ref</sub>(x) \u2212 F<sub>obs</sub>(x)| : x \u2208 [0, 1] }'
ieq = next(i for i, p in enumerate(s) if p.endswith('distribution of o'))
assert 'quantiles of the absolute' in s[ieq], s[ieq][:60]
para5 = s[ieq][:-2]  # strip stray glyph (opening brace of display equation misread as 'o')
new42 = [('p', x) for x in s[:ieq]] + [('p', para5), ('h', EQ)] + [('p', x) for x in s[ieq + 2:]]
ops['4.2. Methodology'] = new42

# ---- 4.3 Table 1 -> two tables
s = S['4.3. Experimental Setting and Results']['paras']
icap = next(i for i, p in enumerate(s) if p.startswith('Table 1.'))
ilast = next(i for i, p in enumerate(s) if p.startswith('These results demonstrate'))
t1a = T(['', 'Predicted Positive', 'Predicted Negative', 'Total'],
        [['Actual', 'Positive', 'Negative', 'Total'],
         ['Positive', '5', '1', '6'],
         ['Negative', '40', '453', '493'],
         ['Total', '45', '454', '499']])
t1b = T(['Metric', 'Value'],
        [['Accuracy', '0.918'], ['Precision', '0.833'],
         ['Recall (Sensitivity)', '0.111'], ['Specificity', '0.998']])
ops['4.3. Experimental Setting and Results'] = (
    [('p', x) for x in s[:icap]] + [('p', s[icap]), ('t', t1a), ('t', t1b), ('p', s[ilast])]
)

# ---- 5.3 curation (content-based lookup, robust to shifts)
s = S['5.3. Experimental Setting and Results']['paras']
def find(prefix, start=0):
    for i in range(start, len(s)):
        if s[i].startswith(prefix):
            return i
    raise AssertionError('not found: ' + prefix)
i_t2 = find('Table 2. Feature importance')
i_t2row = find('H1InverterTemperature')
i_fig6 = find('Figure 6. SHAP')
i_t3 = find('Table 3. Hyperparameter')
i_t3row = find('ANN batch_size')
i_lc = find('Learning curves provide')
i_fig7 = find('Figure 7. Training')
i_t4txt = find('Table 4 shows')
i_t4 = find('Table 4. Performance')
i_t4row = find('ANN 0.9873')
i_fig8 = find('Figure 8. Confusion')
body0 = find('This study uses the data from the last year')
body1 = find('Table 2 lists the 21')
body2 = find('The SHAP violin plot')
body3 = find('Hyperparameter tuning was performed')
# Table 2: 21 (feature, value) pairs in row-major flattened order
row = s[i_t2row].split()
pairs = [(row[i], row[i + 1]) for i in range(0, len(row), 2)]
assert len(pairs) == 21, len(pairs)
t2 = T(['Feature', 'Average Feature Importance'],
       [[f, v] for f, v in pairs])
# Table 3 rows
t3rows = [
    ['ANN', 'batch_size', '16, 32, 64', '64'],
    ['ANN', 'epochs', '10, 20, 50', '20'],
    ['ANN', 'model_dropout_rate', '0.0, 0.2, 0.3, 0.5', '0.0'],
    ['ANN', 'model_neurons', '32, 64, 128', '128'],
    ['ANN', 'model_optimizer', 'adam, sgd', 'adam'],
    ['ANN', 'validation_split', '0.1, 0.2', '0.1'],
    ['DT', 'ccp_alpha', '0.1, 0.01, .001', '0.001'],
    ['DT', 'criterion', 'gini, entropy', 'gini'],
    ['DT', 'max_depth', 'None, 10, 20, 30', 'None'],
    ['DT', 'min_samples_leaf', '1, 5, 10', '1'],
    ['DT', 'min_samples_split', '2, 10, 20', '2'],
    ['DT', 'splitter', 'best, random', 'random'],
    ['RF', 'criterion', 'gini, entropy', 'entropy'],
    ['RF', 'max_depth', 'None, 10, 20, 30', 'None'],
    ['RF', 'max_features', '10, 20, 30, 40', '10'],
    ['RF', 'min_samples_leaf', '1, 5, 10', '1'],
    ['RF', 'min_samples_split', '2, 10, 20', '2'],
    ['RF', 'n_estimators', '100, 200, 300', '100'],
    ['XGBoost', 'colsample_bytree', '0.6, 0.8, 1.0', '0.6'],
    ['XGBoost', 'learning_rate', '0.01, 0.1, 0.2', '0.1'],
    ['XGBoost', 'max_depth', '3, 6, 9', '3'],
    ['XGBoost', 'n_estimators', '100, 200, 300', '300'],
    ['XGBoost', 'subsample', '0.6, 0.8, 1.0', '0.6'],
    ['GNB', 'var_smoothing', '10\u22129, 10\u22128, ..., 10\u22121, 1.0', '1.0'],
]
# verify against flattened extraction
flat = ' '.join(s[i_t3row + k] for k in range(5))
for m, p, o, v in t3rows:
    assert p in flat and o in flat, (m, p)
t3 = T(['Model', 'Parameter', 'Options', 'Optimal'], t3rows)
# Table 4
vals = s[i_t4row].split()
assert len(vals) == 25, len(vals)
t4 = T(['Model', 'Accuracy', 'Precision', 'Recall', 'F1-Score'],
       [vals[i:i + 5] for i in range(0, 25, 5)])
new53 = [('p', s[body0]), ('p', s[body1]), ('p', s[i_t2]), ('t', t2),
         ('p', s[body2]),
         ('p', s[i_fig6]), ('p', s[body3]), ('p', s[i_t3]), ('t', t3),
         ('p', s[i_lc]), ('p', s[i_fig7]), ('p', s[i_t4txt]),
         ('p', s[i_t4]), ('t', t4), ('p', s[i_fig8])]
ops['5.3. Experimental Setting and Results'] = new53

# ---- Conclusions: split back matter
s = S['7. Conclusions']['paras']
ops['7. Conclusions'] = [('p', x) for x in s[:4]]
ops['+Author Contributions, Funding and Statements'] = [('p', x) for x in s[4:]]

# ---- Abbreviations -> table
abbr = S['Abbreviations']['paras'][1].split()
terms = ['AI', 'ANN', 'CHE', 'DT', 'DL', 'ECTL', 'GNB', 'LR', 'ML', 'PdM',
         'PLC', 'RF', 'RUL', 'SC', 'SHAP', 'SVM', 'XGBoost']
rows, i = [], 0
for t in terms:
    j = abbr.index(t, i)
    k = abbr.index(terms[terms.index(t) + 1], j + 1) if t != terms[-1] else len(abbr)
    rows.append([t, ' '.join(abbr[j + 1:k])])
    i = k
assert len(rows) == 17, len(rows)
ops['Abbreviations'] = [('p', S['Abbreviations']['paras'][0]), ('t', T(['Abbreviation', 'Definition'], rows))]

# ---- assemble
final = []
for sec in d['sections']:
    h = sec['h']
    if h in ops:
        final.append({'h': h if not h.startswith('+') else h[1:], 'blocks': ops[h]})
    elif h == '7. Conclusions':
        final.append({'h': h, 'blocks': ops[h]})
    else:
        final.append({'h': h, 'blocks': [('p', x) for x in sec['paras']]})
# insert back-matter section after Conclusions
for i, sec in enumerate(final):
    if sec['h'] == '7. Conclusions':
        final.insert(i + 1, {'h': 'Author Contributions, Funding and Statements',
                             'blocks': ops['+Author Contributions, Funding and Statements']})
        break
refs = [r.replace('https://gcaptain.com/ global', 'https://gcaptain.com/global')
          .replace('built_ in_methods', 'built_in_methods') for r in d['refs']]
json.dump({'sections': final, 'refs': refs}, open('/tmp/cur-pm.json', 'w'), ensure_ascii=False, indent=1)
np_ = sum(1 for s in final for b in s['blocks'] if b[0] == 'p')
nt = sum(1 for s in final for b in s['blocks'] if b[0] == 't')
print(f'sections={len(final)} paras={np_} tables={nt} refs={len(d["refs"])}')
print('EN words:', sum(len(b[1].split()) for s in final for b in s['blocks'] if b[0] == 'p'))
