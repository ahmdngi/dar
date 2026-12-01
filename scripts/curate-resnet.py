#!/usr/bin/env python3
"""Curate resnet-image-recognition-survey-applsci extraction into final EN blocks.
Blocks: ('p', text) or ('t', html_table_en). Writes /tmp/cur-resnet-image-recognition-survey-applsci.json
Table 1 (literature review) is kept as verbatim flattened paragraphs: the PDF
cell order is scrambled and rebuilding it would risk fabricating structure.
Run with /usr/bin/python3.
"""
import json, html

d = json.load(open('/tmp/fitz-resnet-image-recognition-survey-applsci.json'))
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


# Abstract: drop header splinters (journal name, title, authors)
abs_paras = S['Abstract']['paras']
assert abs_paras[0] == 'applied sciences', abs_paras[0]
assert abs_paras[1].startswith('Review Deep Residual Learning'), abs_paras[1][:40]
assert abs_paras[2].startswith('Muhammad Shafiq'), abs_paras[2][:40]
assert abs_paras[3].startswith('1 Cyberspace Institute'), abs_paras[3][:40]
assert abs_paras[4].startswith('Abstract:'), abs_paras[4][:40]
assert abs_paras[5].startswith('Keywords:'), abs_paras[5][:40]
sec('Abstract', P(abs_paras[4:]))

# 1. Introduction: drop header splinters; repair license-splinter merge
s1 = S['1. Introduction']['paras']
assert s1[0] == 'Recognition: A Survey. Appl. Sci.', s1[0]
assert s1[1] == '2022, 12, 8972. https://doi.org/', s1[1]
assert s1[2] == '10.3390/app12188972', s1[2]
assert s1[3].startswith('Publisher\u2019s Note:'), s1[3][:40]
assert s1[5].endswith('face detection,'), s1[5][-40:]
assert s1[6].startswith('4.0/). segmentation,'), s1[6][:40]
fixed6 = s1[6][len('4.0/). '):]
assert fixed6.startswith('segmentation, and object classification.'), fixed6[:50]
merged = s1[5] + ' ' + fixed6
b1 = P(s1[4:5]) + [('p', merged)] + P(s1[7:])
sec('1. Introduction', b1)

for h in ['2. What Is a Deep Residual Network?', '3. What Is Image Recognition?',
          '4. Deep Residual Learning for Image Recognition',
          '4.1. Deep Residual Learning Image Steganalysis',
          '4.2. Deep Residual Learning Image Compression',
          '4.3. Deep Residual Learning Image Restoration',
          '4.4. Deep Residual Learning Sensing Ct Reconstruction',
          '4.5. Deep Residual Learning Hyperparameter Optimization',
          '4.6. Very Deep Convolutional Network Image Recognition',
          '4.7. Deep Residual Networks Accelerator on FPGA',
          '4.8. Resnet Models Image Recognition',
          '4.9. Shrinkage Network Image Recognition',
          '4.10. Tomography Images Deep Learning and Transfer',
          '4.11. Hybrid Deep Learning',
          '4.12. Deep Learning Architectures',
          '4.13. Deep Learning System',
          '4.14. Deep Residual Learning Persistent Homology Analysis',
          '4.15. Deep Residual Learning Pest Identification',
          '5. Image Recognition',
          '5.1. Image Recognition Technology',
          '5.2. Image Recognition Machine Learning',
          '5.3. Image Recognition Neural Network',
          '5.4. Image Recognition Deep Learning',
          '5.5. Image Recognition System',
          '5.6. Image Recognition Method',
          '5.7. Image Recognition Algorithms',
          '6. Advantages of DRN over Other Models',
          '7. Current Research Trends in Deep Residual Networks',
          '8. Traditional Deep Learning Methods',
          '8.1. Residual Learning Framework and Residual Block Design',
          '8.2. ResNet Architecture',
          '9. Basic Building Blocks of Residual Network',
          '9.1. Bottleneck Residual Unit',
          '9.2. Model Variations of Bottleneck Residuals',
          '10. Reduction in Depth and Width',
          '10.1. Spatial Dimension Reduction',
          '10.2. Depth Reduction',
          '11. Evaluation Metrics for DRN',
          '12. Datasets for Deep Residual Learning',
          '12.1. Datasets for Deep Residual Learning',
          '12.2. ImageNet']:
    sec(h, P(S[h]['paras']))

# 13: fold wrapped heading line into heading; keep Table 1 flattened verbatim
s13 = S['13. Recommendations & Challenges in Deep Residual Learning for']['paras']
assert s13[0] == 'Image Recognitions', s13[0]
assert s13[1].startswith('Below are some open challenges'), s13[1][:40]
assert s13[3].startswith('However, the above are the recommendations'), s13[3][:40]
assert s13[4] == 'Table 1. Table of Literature Review.', s13[4]
sec('13. Recommendations & Challenges in Deep Residual Learning for Image Recognitions',
    P(s13[1:]))

# 14: split Conclusions vs back matter
s14 = S['14. Conclusions']['paras']
assert s14[4].startswith('Author Contributions:'), s14[4][:40]
assert s14[5].startswith('Funding:'), s14[5][:40]
assert s14[9].startswith('Conflicts of Interest:'), s14[9][:40]
sec('14. Conclusions', P(s14[:4]))
sec('Author Contributions, Funding and Statements', P(s14[4:]))

refs = d['refs']
assert len(refs) == 87, len(refs)
json.dump({'sections': final, 'refs': refs},
          open('/tmp/cur-resnet-image-recognition-survey-applsci.json', 'w'), ensure_ascii=False, indent=1)
np_ = sum(1 for s in final for b in s['blocks'] if b[0] == 'p')
nt = sum(1 for s in final for b in s['blocks'] if b[0] == 't')
print(f'sections={len(final)} paras={np_} tables={nt} refs={len(refs)}')
print('EN words:', sum(len(b[1].split()) for s in final for b in s['blocks'] if b[0] == 'p'))
