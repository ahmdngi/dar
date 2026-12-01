#!/usr/bin/env python3
"""Curate maritime-5g-multihop-sensors extraction into final EN blocks.
Blocks: ('p', text) or ('t', html_table_en). Writes /tmp/cur-maritime-5g-multihop-sensors.json
Run with /usr/bin/python3.
"""
import json, html

d = json.load(open('/tmp/fitz-maritime-5g-multihop-sensors.json'))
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


# Abstract: drop front-matter splinters (journal name, title, authors, affiliations, editors)
abs_paras = S['Abstract']['paras']
assert abs_paras[0] == 'sensors', abs_paras[0][:40]
assert abs_paras[4].startswith('Academic Editors:'), abs_paras[4][:40]
assert abs_paras[5] == 'Elena Lopez-Aguilera', abs_paras[5][:40]
assert abs_paras[6].startswith('Abstract:'), abs_paras[6][:40]
assert abs_paras[7].startswith('Keywords:'), abs_paras[7][:40]
sec('Abstract', P(abs_paras[6:]))

# 1. Introduction: repair license-tail splinter glued to the 2nd paragraph
s1 = S['1. Introduction']['paras']
assert s1[0].endswith('are often used for the substantial'), s1[0][-50:]
assert s1[1].startswith('4.0/). modernization of ICT systems.'), s1[1][:50]
s1 = [s1[0] + ' ' + s1[1][len('4.0/). '):]] + s1[2:]
sec('1. Introduction', P(s1))
sec('2. Maritime Scenario and Problem Statement',
    P(S['2. Maritime Scenario and Problem Statement']['paras']))
sec('2.1. Coverage Status in the Baltic Sea',
    P(S['2.1. Coverage Status in the Baltic Sea']['paras']))
sec('2.2. Coverage Status in the 3.5 GHz Band',
    P(S['2.2. Coverage Status in the 3.5 GHz Band']['paras']))
sec('2.3. Status in the 700 MHz Band',
    P(S['2.3. Status in the 700 MHz Band']['paras']))
sec('2.4. Problem Statement and Future Vision',
    P(S['2.4. Problem Statement and Future Vision']['paras']))
sec('3. Maritime Network Architecture and Solutions for Seamless Connectivity',
    P(S['3. Maritime Network Architecture and Solutions for Seamless Connectivity']['paras']))

# 3.1 with Table 1 (vision-verified headers/rows)
s31 = S['3.1. Network Splits for Coast-to-Vessel Communication']['paras']
assert s31[8] == 'Table 1 below summarizes the main differences among the three splits described above.', s31[8][:60]
assert s31[9] == 'Table 1. Summary of the main differences among the three different network splits.', s31[9][:60]
assert s31[10] == 'Split BBU Core (UP) Core (CP) MEC IP Failure Cost', s31[10]
assert s31[11] == ('Wireless backhaul (Figure 7) Onboard Onshore Onshore No Immediate network outage Lowest '
                   'CP onshore (Figure 8) Onboard Onboard Onshore Yes Delayed network outage Medium '
                   'Core aboard (Figure 9) Onboard Onboard Onboard Yes Local services survive Highest'), s31[11][:80]
t1 = T(['Split', 'BBU', 'Core (UP)', 'Core (CP)', 'MEC', 'IP Failure', 'Cost'],
       [['Wireless backhaul (Figure 7)', 'Onboard', 'Onshore', 'Onshore', 'No',
         'Immediate network outage', 'Lowest'],
        ['CP onshore (Figure 8)', 'Onboard', 'Onboard', 'Onshore', 'Yes',
         'Delayed network outage', 'Medium'],
        ['Core aboard (Figure 9)', 'Onboard', 'Onboard', 'Onboard', 'Yes',
         'Local services survive', 'Highest']])
b31 = P(s31[:9]) + [('p', s31[9]), ('t', t1)]
sec('3.1. Network Splits for Coast-to-Vessel Communication', b31)

sec('3.2. Single- and Multi-Hop Ship–Shore Connectivity',
    P(S['3.2. Single- and Multi-Hop Ship–Shore Connectivity']['paras']))
sec('3.3. Cross-Border/-MNO Service Continuity for Ship–Shore Connection',
    P(S['3.3. Cross-Border/-MNO Service Continuity for Ship–Shore Connection']['paras']))
sec('4. Trials in the Baltic Sea Corridor (Tallinn–Helsinki)',
    P(S['4. Trials in the Baltic Sea Corridor (Tallinn–Helsinki)']['paras']))
sec('4.1. Description of 5G-ROUTES Use Cases',
    P(S['4.1. Description of 5G-ROUTES Use Cases']['paras']))
sec('4.2. Overview of Trial Architecture',
    P(S['4.2. Overview of Trial Architecture']['paras']))
sec('4.3. Description of Planned Satellite Connectivity Trials',
    P(S['4.3. Description of Planned Satellite Connectivity Trials']['paras']))
sec('4.4. Description of Planned Coastal 5G Connectivity Trials',
    P(S['4.4. Description of Planned Coastal 5G Connectivity Trials']['paras']))
sec('4.5. Performance Measurements',
    P(S['4.5. Performance Measurements']['paras']))
sec('4.6. Vision of Multi-Hop and Trial Possibilities',
    P(S['4.6. Vision of Multi-Hop and Trial Possibilities']['paras']))

# 5.x: merge sentence split across page break ("(see" + "Figure 4) are emerging...")
s5 = S['5. Discussion, Conclusions and Future Vision']['paras']
assert s5[1].endswith('Multi-hop mesh architectures (see'), s5[1][-40:]
assert s5[2].startswith('Figure 4) are emerging'), s5[2][:40]
merged = s5[1] + ' ' + s5[2]
assert s5[7].startswith('Author Contributions:'), s5[7][:40]
assert s5[8].startswith('Funding:'), s5[8][:40]
assert s5[9].startswith('Conflicts of Interest:'), s5[9][:40]
sec('5. Discussion, Conclusions and Future Vision',
    [('p', s5[0]), ('p', merged)] + P(s5[3:7]))
sec('Author Contributions, Funding and Statements', P(s5[7:]))


def num_table(data_paras):
    """Parse 'dist value ...' token stream; 'RANGE Outage' pairs kept verbatim."""
    toks = ' '.join(data_paras).split()
    rows = []
    i = 0
    while i < len(toks):
        dist = toks[i]
        assert i + 1 < len(toks), dist
        val = toks[i + 1]
        if val == 'Outage':
            assert '–' in dist, dist
            rows.append([dist, 'Outage'])
        else:
            rows.append([dist, val])
        i += 2
    assert i == len(toks)
    return rows


# Appendix A: Table A1 + Table A2 (merge Cont. parts)
app = S['Appendix A Tables with Measurements Results']['paras']
assert app[0] == 'Table A1. Numerical values of the coverage plot at 3.5 GHz in Figure 2.', app[0]
assert app[4] == 'Table A1. Cont.', app[4]
assert app[8] == 'Coverage outages are considered for received signal power below −110 dBm.', app[8]
assert app[9] == 'Table A2. Numerical values of the coverage plot at 700 MHz in Figure 3.', app[9]
assert app[13] == 'Table A2. Cont.', app[13]
assert app[17] == 'Coverage outages are considered for received signal power below −110 dBm.', app[17]
for i in (1, 5, 10, 14):
    assert app[i] == 'Distance Received Signal Strength', app[i]
for i in (2, 6, 11, 15):
    assert app[i] == '(km) (dBm)', app[i]
a1rows = num_table([app[3], app[7]])
a2rows = num_table([app[12], app[16]])
assert len(a1rows) == 16 + 35, len(a1rows)
assert len(a2rows) == 13 + 48, len(a2rows)
assert a1rows[0] == ['0.0', '−88.36'], a1rows[0]
assert a1rows[-1] == ['17.1', '−109.24'], a1rows[-1]
assert a2rows[0] == ['0.0', '−105.2'], a2rows[0]
assert a2rows[-1] == ['79.2', '−109.51'], a2rows[-1]
assert ['24.4–29.3', 'Outage'] in a2rows
assert ['8.1–8.4', 'Outage'] in a1rows
tA1 = T(['Distance (km)', 'Received Signal Strength (dBm)'], a1rows)
tA2 = T(['Distance (km)', 'Received Signal Strength (dBm)'], a2rows)
sec('Appendix A Tables with Measurements Results',
    [('p', app[0]), ('t', tA1), ('p', app[8]),
     ('p', app[9]), ('t', tA2), ('p', app[17])])

refs = d['refs']
assert len(refs) == 39, len(refs)
json.dump({'sections': final, 'refs': refs},
          open('/tmp/cur-maritime-5g-multihop-sensors.json', 'w'), ensure_ascii=False, indent=1)
np_ = sum(1 for s in final for b in s['blocks'] if b[0] == 'p')
nt = sum(1 for s in final for b in s['blocks'] if b[0] == 't')
print(f'sections={len(final)} paras={np_} tables={nt} refs={len(refs)}')
print('EN words:', sum(len(b[1].split()) for s in final for b in s['blocks'] if b[0] == 'p'))
