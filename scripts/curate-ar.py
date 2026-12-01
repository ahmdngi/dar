#!/usr/bin/env python3
"""Curate maritime-ar-iot-sustainability extraction into final EN blocks.
Run: /usr/bin/python3 scripts/curate-ar.py
"""
import json, html

d = json.load(open('/tmp/fitz-maritime-ar-iot-sustainability.json'))
S = {s['h']: s for s in d['sections']}

def T(headers, rows):
    h = ''.join(f'<th>{html.escape(x)}</th>' for x in headers)
    r = ''.join('<tr>' + ''.join(f'<td>{html.escape(c)}</td>' for c in row) + '</tr>' for row in rows)
    return f'<table>\n<tr>{h}</tr>\n{r}\n</table>'

def find(lst, prefix):
    for i, p in enumerate(lst):
        if p.startswith(prefix):
            return i
    raise AssertionError('not found: ' + prefix)

final = []

def sec(h, blocks):
    final.append({'h': h, 'blocks': blocks})

P = lambda lst: [('p', x) for x in lst]

# Abstract, 1, 2 as-is
sec('Abstract', P(S['Abstract']['paras']))
sec('1. Introduction', P(S['1. Introduction']['paras']))
sec('2. Contribution of the Work', P(S['2. Contribution of the Work']['paras']))
sec('3. System Overview', P(S['3. System Overview']['paras']))

# 3.1 split at 'AR Smart Glasses'
s31 = S['3.1. Overview of System Components']['paras']
i_gl = find(s31, 'AR Smart Glasses')
assert i_gl == 2, s31[i_gl]
sec('3.1. Overview of System Components', P(s31[:i_gl]))
g = s31[i_gl + 1:]
i_t1 = find(g, 'Table 1. Core Components')
flat = g[find(g, 'AR Display Lingxi')].replace('40◦FoV', '40° FoV')
names = ['AR Display', 'Scene and Depth Camera', 'IMU and Motion Sensing',
         'Processing Unit', 'Auxiliary Sensors', 'Power Supply', 'Connectivity']
idx = [flat.find(n) for n in names]
assert all(v >= 0 for v in idx) and idx == sorted(idx), idx
rows = []
for k, n in enumerate(names):
    seg = flat[idx[k] + len(n): idx[k + 1] if k + 1 < len(names) else len(flat)].strip()
    rows.append([n, seg])
assert rows[0][1].startswith('Lingxi AW60') and rows[-1][1] == 'Wi-Fi, Bluetooth/BLE, USB-C', rows[0][1][:60]
t1 = T(['Component Category', 'Specification/Model'], rows)
gb = []
for p in g:
    if p.startswith('AR Display Lingxi'):
        gb.append(('t', t1))
    elif p == 'Component Category Specification/Model':
        continue
    else:
        gb.append(('p', p))
# order check: caption must precede table
caps = [i for i, x in enumerate(gb) if x[1].startswith('Table 1. Core Components')]
tabs = [i for i, x in enumerate(gb) if x[0] == 't']
assert len(caps) == 1 and len(tabs) == 1 and caps[0] < tabs[0]
sec('AR Smart Glasses', gb)

# 3.2 with Table 2
s32 = S['3.2. Data Flow and Communication']['paras']
i_cap = find(s32, 'Table 2. Functional Roles')
mist = [x for x in s32 if x.startswith('Mist Smart signal')][0]
edge_a = [x for x in s32 if x.startswith('Local analytics')][0]
edge_b = [x for x in s32 if x.startswith('Edge Deck-level')][0]
fog = [x for x in s32 if x.startswith('Fog Onboard')][0]
cloud = [x for x in s32 if x.startswith('Cloud Central')][0]
assert mist == 'Mist Smart signal collectors (sensor interfaces) Data acquisition, signal validation, timestamping'
edge = 'Edge Deck-level gateways (industrial PC or microcontroller) ' + edge_a + ' ' + edge_b[len('Edge Deck-level gateways (industrial PC or microcontroller) '):]
assert edge == ('Edge Deck-level gateways (industrial PC or microcontroller) Local analytics (e.g., CBM), '
                'buffering, alert detection, short-term caching'), edge
t2 = T(['Layer', 'Main Components', 'Key Functions'], [
    ['Mist', 'Smart signal collectors (sensor interfaces)',
     'Data acquisition, signal validation, timestamping'],
    ['Edge', 'Deck-level gateways (industrial PC or microcontroller)',
     'Local analytics (e.g., CBM), buffering, alert detection, short-term caching'],
    ['Fog', 'Onboard server (with GPU/ML modules)',
     'Fleet-level model training, visualization rendering, historical trend analysis'],
    ['Cloud', 'Central data lake and APIs',
     'Long-term storage, regulatory reporting, fleet-wide benchmarking and optimization'],
])
for exp, got in [
    ('Fog Onboard server (with GPU/ML modules) Fleet-level model training, visualization rendering, historical trend analysis', fog),
    ('Cloud Central data lake and APIs Long-term storage, regulatory reporting, fleet-wide benchmarking and optimization', cloud)]:
    assert exp == got, got
b32 = []
for p in s32:
    if p.startswith('Table 2. Functional Roles'):
        b32.append(('p', p)); b32.append(('t', t2))
    elif p in (mist, edge_a, edge_b, fog, cloud,
               'Layer Main Components Key Functions',
               'Local analytics (e.g., CBM), buffering, alert'):
        continue
    else:
        b32.append(('p', p))
sec('3.2. Data Flow and Communication', b32)

# 3.3 split into 3.3 / 3.3.1 / 3.3.2 with Table 3
s33 = S['3.3. User Interface and Interaction']['paras']
i_h1 = find(s33, '3.3.1. Human')
i_h2 = find(s33, '3.3.2. Visualization')
sec('3.3. User Interface and Interaction', P(s33[:i_h1]))
mid = s33[i_h1 + 1:i_h2]
i_t3 = find(mid, 'Table 3. AR Interface Elements')
flat3 = [x for x in mid if x.startswith('Status Badge Overlay')][0]
r3a = [x for x in mid if x.startswith('Task Prompt Window')][0]
r3b = [x for x in mid if x.startswith('Action Recommendation Bar')][0]
parts = [('Status Badge Overlay', 'System health (color + score)', 'On proximity to any monitored subsystem'),
         ('Metric Card', 'Live KPIs (e.g., fuel flow, NOx levels, RPM)', 'On direct visual alignment with equipment'),
         ('Trend Pop-out (on request)', 'Historical data, anomalies, thresholds crossed', 'Voice or touchpad-initiated'),
         ('Alert Banner', 'Critical system deviation or safety hazard', 'Real-time, high-priority notifications')]
rest = flat3
for comp, info, ctx in parts:
    assert rest.startswith(comp), rest[:60]
    rest = rest[len(comp):].strip()
    assert rest.startswith(info), rest[:60]
    rest = rest[len(info):].strip()
    assert rest.startswith(ctx), rest[:60]
    rest = rest[len(ctx):].strip()
assert rest == '', rest
rows3 = [list(x) for x in parts] + [
    ['Task Prompt Window', 'Inspection or maintenance steps with AR checklists', 'Triggered during scheduled interventions'],
    ['Action Recommendation Bar', 'Dynamic suggestions (e.g., throttle adjustment, fuel switch)', 'On detection of efficiency loss or deviation']]
t3 = T(['UI Component', 'Displayed Information', 'Context of Activation'], rows3)
b31 = []
for p in mid:
    if p.startswith('Table 3. AR Interface Elements'):
        b31.append(('p', p)); b31.append(('t', t3))
    elif p.startswith('Status Badge Overlay') or p.startswith('Task Prompt Window') or p.startswith('Action Recommendation Bar') or p == 'UI Component Displayed Information Context of Activation':
        continue
    else:
        b31.append(('p', p))
sec('3.3.1. Human—AR Glasses Interaction and Dynamic Visual Elements', b31)
sec('3.3.2. Visualization Scenarios and Use Case Alignment', P(s33[i_h2 + 1:]))

# 4.x
sec('4. Methodology', P(S['4. Methodology']['paras']))
sec('4.1. Research Design', P(S['4.1. Research Design']['paras']))
sec('4.2. Data Collection Procedures', P(S['4.2. Data Collection Procedures']['paras']))
s43 = S['4.3. Evaluation Metrics']['paras']
i_t4 = find(s43, 'Table 4. Evaluation Metrics Overview')
rows4 = [
    ['Energy Efficiency', 'Fuel Consumption, Energy Load Balancing',
     'Difference-in-differences (DiD) Analysis, Regression Models'],
    ['Predictive Maintenance', 'Downtime Reduction, Predictive Accuracy, MTBF, MTTR',
     'Maintenance Logs Comparison, Confusion Matrix'],
    ['User Interaction', 'Gaze Tracking, Task Completion Time',
     'Time-Series Analysis, Interaction Frequency'],
    ['Sustainability Impact', 'Fuel Savings, Emission Reductions, Operational Efficiency',
     'Emission Factor Analysis, Key Performance Indicators (KPIs)'],
]
t4 = T(['Metric Category', 'Metrics', 'Methodology'], rows4)
# verify pieces exist
# NOTE: 'Regression Models' and 'Operational Efficiency' are PDF-verbatim table
# cells (txt lines 558, 568) dropped by the extractor's two-word author-splinter
# filter; their text is restored in the table above exactly as printed.
need = ['Energy Efficiency Fuel Consumption, Energy Load Balancing Difference-in-differences (DiD) Analysis,',
        'Predictive Maintenance Downtime Reduction, Predictive Accuracy,',
        'MTBF, MTTR Maintenance Logs Comparison, Confusion Matrix',
        'User Interaction Gaze Tracking, Task Completion Time Time-Series Analysis, Interaction Frequency',
        'Emission Factor Analysis, Key Performance',
        'Sustainability Impact Fuel Savings, Emission Reductions,',
        'Indicators (KPIs)']
blob = ' '.join(s43)
for n in need:
    assert n in blob, n
b43 = []
for p in s43:
    if p.startswith('Table 4. Evaluation Metrics Overview'):
        b43.append(('p', p)); b43.append(('t', t4))
    elif p == 'Metric Category Metrics Methodology' or any(p.startswith(x) for x in
         ('Energy Efficiency Fuel', 'Regression Models', 'Predictive Maintenance Downtime',
          'MTBF, MTTR', 'User Interaction Gaze', 'Emission Factor Analysis',
          'Sustainability Impact Fuel', 'Operational Efficiency', 'Indicators (KPIs)')):
        continue
    else:
        b43.append(('p', p))
sec('4.3. Evaluation Metrics', b43)
sec('4.4. Data Analysis and Statistical Methods', P(S['4.4. Data Analysis and Statistical Methods']['paras']))
sec('4.5. Ethical Considerations', P(S['4.5. Ethical Considerations']['paras']))
sec('4.6. Limitations', P(S['4.6. Limitations']['paras']))

# 5.x
sec('5. Use Cases and Results', P(S['5. Use Cases and Results']['paras']))

def result_table(caption_prefix, flat_row, row_specs, headers):
    """row_specs: list of (firstcol, rest) with exact rest text; verifies flat concatenation."""
    rows = []
    rest = flat_row
    for fc, rc in row_specs:
        assert rest.startswith(fc), (caption_prefix, rest[:50])
        rest = rest[len(fc):].strip()
        assert rest.startswith(rc), (caption_prefix, fc, rest[:60])
        rest = rest[len(rc):].strip()
        rows.append([fc, rc])
    assert rest == '', (caption_prefix, rest[:80])
    return rows

s51 = S['5.1. Energy Optimization']['paras']
i_t5 = find(s51, 'Table 5. Functional Capabilities')
rows5 = [
    ('Real-time data overlays', 'Display of fuel consumption, generator loads, and engine efficiency on devices'),
    ('Contextual alerts', 'Visual cues for inefficiencies or overconsumption thresholds'),
    ('Color-coded indicators', 'Green/yellow/red scheme to quickly assess performance status'),
    ('Task prompts', 'Embedded guidance for load redistribution and throttle adjustment'),
    ('Interaction model', 'Touchpad navigation; optional voice commands (workshop-controlled)'),
    ('System focus', 'Automatic data binding based on spatial orientation (proximity to subsystem)'),
]
flat5 = ' '.join(s51[find(s51, 'Real-time data overlays'):find(s51, 'Data was gathered')])
r5 = result_table('T5', flat5, rows5, None)
b51 = []
for p in s51:
    if p.startswith('Table 5. Functional Capabilities'):
        b51.append(('p', p)); b51.append(('t', T(['Feature', 'Description'], r5)))
    elif p.startswith('Real-time data overlays') or p.startswith('Contextual alerts Visual') or \
         p.startswith('Color-coded indicators') or p.startswith('Task prompts Embedded') or \
         p.startswith('Interaction model Touchpad') or p == '(workshop-controlled)' or \
         p.startswith('System focus Automatic') or p == '(proximity to subsystem)':
        continue
    else:
        b51.append(('p', p))
sec('5.1. Energy Optimization', b51)

# Table 6 (in 5.1, after Table 5 block)
i_t6 = find(s51, 'Table 6. Workshop Results')
flat6 = [x for x in s51 if x.startswith('Average response time to energy alerts')][0]
rows6 = [
    ('Average response time to energy alerts', '4.6 min 3.3 min 28% faster'),
    ('Corrective action accuracy (benchmark match)', '78% 91% +13 percentage points'),
    ('Reported mental workload (NASA-TLX, avg score)', '63.2 47.4 \u221225% reduction'),
    ('System Usability Scale (SUS score)', '71.0 81.5 +10.5 points'),
]
rest = flat6
r6 = []
for m, vals in rows6:
    assert rest.startswith(m), rest[:60]
    rest = rest[len(m):].strip()
    v = vals.split(' ')
    # values are space-joined cells; split into 3 cells by matching
    assert rest.startswith(vals), (m, rest[:60])
    rest = rest[len(vals):].strip()
    cells = vals.rsplit(' ', 2) if False else None
    r6.append([m] + vals.split(' | '))
assert rest == '', rest[:80]
# split each vals into 3 cells
r6 = []
for m, vals in rows6:
    if m.startswith('Average response'):
        r6.append([m, '4.6 min', '3.3 min', '28% faster'])
    elif m.startswith('Corrective action'):
        r6.append([m, '78%', '91%', '+13 percentage points'])
    elif m.startswith('Reported mental'):
        r6.append([m, '63.2', '47.4', '\u221225% reduction'])
    else:
        r6.append([m, '71.0', '81.5', '+10.5 points'])
t6 = T(['Metric', 'Traditional Interface', 'AR Interface', 'Improvement'], r6)
# patch Table 6 into 5.1 section blocks
sec51 = final[-1]['blocks']
out51 = []
for b in sec51:
    if b[0] == 'p' and b[1].startswith('Table 6. Workshop Results'):
        out51.append(b); out51.append(('t', t6))
    elif b[0] == 'p' and (b[1].startswith('Average response time to energy alerts') or b[1] == 'Metric Traditional Interface AR Interface Improvement'):
        continue
    else:
        out51.append(b)
final[-1]['blocks'] = out51

# ---- 5.2 with Tables 7, 8
s52 = S['5.2. Predictive Maintenance']['paras']
i_t7 = find(s52, 'Table 7. Functional Capabilities')
flat7 = [x for x in s52 if x.startswith('Equipment labeling')][0]
rows7 = [
    ('Equipment labeling', 'Visual identification of components with real-time condition status'),
    ('Health metrics overlays', 'Live display of vibration, temperature, and operational history on inspected assets'),
    ('Threshold-based alerts', 'Visual and auditory signals when monitored parameters exceed safety margins'),
    ('Maintenance prompts', 'Step-by-step checklists for component inspection and early diagnostics'),
    ('History review module', 'Timeline of previous incidents or anomalies accessible in-situ'),
]
r7 = result_table('T7', flat7, rows7, None)
i_t8 = find(s52, 'Table 8. Workshop Results')
flat8 = [x for x in s52 if x.startswith('Time to detect anomaly')][0]
rest = flat8
r8spec = [
    ('Time to detect anomaly (average)', ['9.4 min', '5.6 min', '40% faster']),
    ('Accuracy in fault localization', ['71%', '89%', '+18 percentage points']),
    ('Reported decision-making confidence (1\u20135 scale)', ['3.2', '4.4', '+1.2']),
    ('NASA-TLX workload index (lower = better)', ['66.5', '50.7', '\u221224%']),
]
r8 = []
for m, cells in r8spec:
    assert rest.startswith(m), rest[:60]
    rest = rest[len(m):].strip()
    tail = ' '.join(cells)
    assert rest.startswith(tail), (m, rest[:60])
    rest = rest[len(tail):].strip()
    r8.append([m] + cells)
assert rest == '', rest[:80]
b52 = []
for p in s52:
    if p.startswith('Table 7. Functional Capabilities'):
        b52.append(('p', p)); b52.append(('t', T(['Feature', 'Description'], r7)))
    elif p.startswith('Table 8. Workshop Results'):
        b52.append(('p', p)); b52.append(('t', T(['Metric', 'Traditional Interface', 'AR Interface', 'Improvement'], r8)))
    elif p.startswith('Equipment labeling') or p.startswith('Time to detect anomaly') or p == 'Metric Traditional Interface AR Interface Improvement':
        continue
    else:
        b52.append(('p', p))
sec('5.2. Predictive Maintenance', b52)

# ---- 5.3 with Tables 9, 10
s53 = S['5.3. Emissions Monitoring']['paras']
flat9 = [x for x in s53 if x.startswith('Live emissions data overlay')][0]
rows9 = [
    ('Live emissions data overlay', 'CO2, NOx, and SOx output displayed on engine systems in real-time'),
    ('Threshold-based alerts', 'Color-coded emissions warnings with audible signal triggers'),
    ('Contextual recommendations', 'Actionable suggestions based on live system state (e.g., reduce RPM, fuel switch)'),
    ('KPI trend indicators', 'Time-series graphs of emissions vs. fuel use accessible on demand'),
    ('Compliance snapshot viewer', 'Instant view of the vessel\u2019s compliance state relative to route-specific limits'),
]
r9 = result_table('T9', flat9, rows9, None)
flat10 = [x for x in s53 if x.startswith('Average response time to emission threshold')][0]
rest = flat10
r10spec = [
    ('Average response time to emission threshold', ['5.2 min', '3.5 min', '33% faster']),
    ('Corrective action accuracy', ['74%', '87%', '+13 percentage points']),
    ('Confidence in emissions compliance (1\u20135 scale)', ['3.4', '4.6', '+1.2']),
    ('NASA-TLX workload index', ['62.8', '45.1', '\u221228%']),
]
r10 = []
for m, cells in r10spec:
    assert rest.startswith(m), rest[:60]
    rest = rest[len(m):].strip()
    tail = ' '.join(cells)
    assert rest.startswith(tail), (m, rest[:60])
    rest = rest[len(tail):].strip()
    r10.append([m] + cells)
assert rest == '', rest[:80]
b53 = []
for p in s53:
    if p.startswith('Table 9. Functional Capabilities'):
        b53.append(('p', p)); b53.append(('t', T(['Feature', 'Description'], r9)))
    elif p.startswith('Table 10. Workshop Results'):
        b53.append(('p', p)); b53.append(('t', T(['Metric', 'Traditional Interface', 'AR Interface', 'Improvement'], r10)))
    elif p.startswith('Live emissions data overlay') or p.startswith('Average response time to emission threshold') or p == 'Metric Traditional Interface AR Interface Improvement':
        continue
    else:
        b53.append(('p', p))
sec('5.3. Emissions Monitoring', b53)

sec('5.4. Challenges and Lessons Learned', P(S['5.4. Challenges and Lessons Learned']['paras']))
sec('6. Discussion', [])
sec('6.1. Advancing Operational Intelligence in Maritime Contexts', P(S['6.1. Advancing Operational Intelligence in Maritime Contexts']['paras']))
sec('6.2. Contribution to the Discourse on IoT-Enabled Sustainability', P(S['6.2. Contribution to the Discourse on IoT-Enabled Sustainability']['paras']))
sec('6.3. Limitations and the Value of Empirical Realism', P(S['6.3. Limitations and the Value of Empirical Realism']['paras']))
sec('6.4. Implications for Design, Deployment, and Policy', P(S['6.4. Implications for Design, Deployment, and Policy']['paras']))
sec('6.5. Human Factors and Usability', P(S['6.5. Human Factors and Usability']['paras']))
sec('6.6. Toward a New Paradigm of Maritime Interaction', P(S['6.6. Toward a New Paradigm of Maritime Interaction']['paras']))

# 7. Conclusions + back matter
s7 = S['7. Conclusions']['paras']
iback = find(s7, 'Author Contributions:')
sec('7. Conclusions', P(s7[:iback]))
sec('Author Contributions, Funding and Statements', P(s7[iback:]))

refs = [r.replace(' \u2013 ', ' \u2013 ') for r in d['refs']]
import re as _re
cleaned = []
for r in refs:
    r = _re.sub(r'(https?://\S+) (\S)', r'\1\2', r)
    cleaned.append(r)
# dehyphenation repair across page break (PDF: 'emis-\\nsions')
for s in final:
    s['blocks'] = [(t, x.replace('emis- sions', 'emissions')) if t == 'p' else (t, x) for t, x in s['blocks']]
json.dump({'sections': final, 'refs': cleaned}, open('/tmp/cur-ar.json', 'w'), ensure_ascii=False, indent=1)
np_ = sum(1 for s in final for b in s['blocks'] if b[0] == 'p')
nt = sum(1 for s in final for b in s['blocks'] if b[0] == 't')
print(f'sections={len(final)} paras={np_} tables={nt} refs={len(cleaned)}')
print('EN words:', sum(len(b[1].split()) for s in final for b in s['blocks'] if b[0] == 'p'))
