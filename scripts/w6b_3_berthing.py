#!/usr/bin/env python3
"""FAITHFUL REBUILD wave 6b (3/5): iot-ship-berthing-sensors.

EN = paper's original sentences verbatim (from paper.pdf; page-break splits re-joined).
AR = direct faithful translation of the original (no MT endpoints), loaded from JSON.
Refs = complete original list (56). Body only; header/footer/toggle/DOI preserved.
"""
import sys, re, html, json
sys.path.insert(0, '/root/git-repos-personal/dar/scripts')
from build_viewer import build

SLUG = 'iot-ship-berthing-sensors'
SCR = '/root/.hermes/cache/scratch'

NOTE_EN = "Complete reference list as in the original paper."
NOTE_AR = "قائمة المراجع الكاملة كما في الورقة الأصلية."

meta = dict(
    title_en="An IoT-Based Ship Berthing Method Using a Set of Ultrasonic Sensors",
    title_ar="طريقة رسو سفن قائمة على إنترنت الأشياء باستخدام مجموعة مستشعرات فوق صوتية",
    authors="Ahmadhon Kamolov, Suhyun Park",
    venue="Sensors, 2019",
    doi="10.3390/s19235181",
    license="CC BY 4.0",
    keywords_en="smart ship berthing, smart ships, smart ports, internet of things, marine IT",
    keywords_ar="رسو السفن الذكي، السفن الذكية، الموانئ الذكية، إنترنت الأشياء، تقنية المعلومات البحرية",
)

E = json.load(open(f'{SCR}/{SLUG}.en.json'))
AR = {}
for f in ['berthing.ar1.json', 'berthing.ar2.json', 'berthing.ar2b.json', 'berthing.ar2c.json', 'berthing.ar3.json']:
    AR.update(json.load(open(f'{SCR}/{f}')))
# merge page-break splits verified against the PDF
E['ident'] = [E['ident'][0] + ' ' + E['ident'][1]]
E['s7'] = [E['s7'][0] + ' ' + E['s7'][1]]
E['s53'] = [E['s5'][2] + ' ' + E['s5'][3]]

def P(t):
    return '<p>' + html.escape(t, quote=False) + '</p>'

def A(*ts):
    return ['<p>' + x + '</p>' for x in ts]

def H3(en, ar, side):
    return ('<h3>' + html.escape(en, quote=False) + '</h3>') if side == 'en' else ('<h3>' + ar + '</h3>')

def T(headers, rows):
    h = '<tr>' + ''.join(f'<th>{html.escape(x, quote=False)}</th>' for x in headers) + '</tr>'
    rs = []
    for r in rows:
        rs.append('<tr>' + ''.join(f'<td>{html.escape(c, quote=False)}</td>' for c in r) + '</tr>')
    return '<table>\n' + h + '\n' + '\n'.join(rs) + '\n</table>'

T1_EN = T(["Communication Technology", "WiMAX", "LTE"], [
 ["Channel Rate", "• 3.5 to 10 MHz", "• 1.4 to 20 MHz"],
 ["Mobility", "• Good power efficiency • Telecommunication Network (N/w)", "• Good power efficiency • Telecommunication network (n/w)"],
 ["Transfer Rate", "• 4 Mbps downlink", "• 75 Mbps downlink"],
 ["", "• 46 Mbps uplink", "• 300 Mbps uplink"],
 ["Coverage", "• It supports 60–120 km/h signal speed • 50 km range", "• It supports 350 km/h signal speed • 100 km range"],
 ["", "• Deployment is good", ""],
 ["Deployment and Release", "• Available in 149 countries, WiMAX 592 network • Developed in 2005", "• Not very widespread • Developed in 2009"],
])
T1_AR = T(["تقنية الاتصال", "وايماكس", "LTE"], [
 ["معدل القناة", "• 3.5 إلى 10 MHz", "• 1.4 إلى 20 MHz"],
 ["التنقلية", "• كفاءة طاقة جيدة • شبكة اتصالات (N/w)", "• كفاءة طاقة جيدة • شبكة اتصالات (n/w)"],
 ["معدل النقل", "• 4 Mbps وصلة هابطة", "• 75 Mbps وصلة هابطة"],
 ["", "• 46 Mbps وصلة صاعدة", "• 300 Mbps وصلة صاعدة"],
 ["التغطية", "• يدعم سرعة إشارة 60–120 كم/س • مدى 50 كم", "• يدعم سرعة إشارة 350 كم/س • مدى 100 كم"],
 ["", "• النشر جيد", ""],
 ["النشر والإصدار", "• متوافر في 149 دولة، شبكة وايماكس 592 • طُوّر في 2005", "• غير واسع الانتشار • طُوّر في 2009"],
])
T2_EN = T(["Hardware Req", "Software Req.", "Platform and Lang.", "Others"], [
 ["PC Android Smartphone Raspberry Pi Wi-Fi Router 8 Gb CD-Card",
  "Windows OS Noobs Raspbian (Linux) Android OS & Android Studio Apache",
  "Java & XML Python MySQL",
  "Sensors Jumper wires Resistor LED"],
])
T2_AR = T(["متطلبات العتاد", "متطلبات البرمجيات", "المنصة واللغة", "أخرى"], [
 ["حاسوب PC، هاتف ذكي بنظام Android، Raspberry Pi، موجه Wi-Fi، بطاقة CD بسعة 8 Gb",
  "نظام Windows، Noobs Raspbian (Linux)، نظام Android OS وAndroid Studio، Apache",
  "Java وXML، Python، MySQL",
  "حساسات، أسلاك توصيل، مقاومة، LED"],
])

def clean_ref(s):
    s = s.replace('**', '').replace('_', '')
    s = s.replace(' [CrossRef]', '')
    s = re.sub(r'https?:// ', lambda m: m.group(0).replace(' ', ''), s)
    s = re.sub(r' +', ' ', s).strip()
    return s

def load_refs():
    t = open(f'{SCR}/{SLUG}.clean.md').read()
    m = re.search(r'^## \*\*References\*\*', t, re.M)
    raw = t[m.start():]
    parts = re.split(r'\n(?=\d+\.\s)', raw)[1:]
    entries = []
    for p in parts:
        p = p.strip()
        if p == '- Available online:':
            continue  # duplicated URL-line artifact, not a reference
        # split blocks containing two refs (5+6, 44+45)
        subs = re.split(r'(?<=\.) (?=\d+\. )', p)
        entries.extend(subs)
    refs = []
    for e in entries:
        e = e.strip()
        mm = re.match(r'^(\d+)\.\s*(.*)$', e, re.S)
        refs.append((int(mm.group(1)), clean_ref(mm.group(2))))
    return refs

refs = load_refs()
assert [n for n, _ in refs] == list(range(1, 57)), [n for n, _ in refs]

en = []

def sec(h_en, h_ar, en_items, ar_items):
    assert len(en_items) == len(ar_items), f'{h_en}: EN={len(en_items)} AR={len(ar_items)}'
    en.append((h_en, h_ar, en_items, ar_items))

sec('Abstract', 'الملخص',
    [P(E['note']), P(E['abstract'].removeprefix('Abstract:').strip()), P(E['keywords'])],
    A(AR['note'], AR['abstract'], AR['keywords']))

sec('1. Introduction', '1. المقدمة',
    [P(x) for x in E['intro']],
    A(*AR['intro']))

sec('2. Related Works', '2. الأعمال ذات الصلة',
    [H3('2.1. Internet of Things—IoT', '', 'en'), P(E['s21'][0]),
     H3('2.1.1. Main Architectures of the IoT', '', 'en'), P(E['s211'][0]),
     P(E['s211'][1]), P(E['s211'][2]), P(E['s211'][3]),
     H3('Application Layer', '', 'en'), P(E['app_layer'][0]),
     H3('Transmission Layer', '', 'en'), P(E['trans_layer'][0]),
     H3('Sensor Layer', '', 'en'), P(E['sens_layer'][0]), P(E['sens_layer'][1]),
     H3('2.1.2. IoT Elements and Technologies', '', 'en'), P(E['s212'][0]),
     H3('• Identification', '', 'en'), P(E['ident'][0]),
     H3('• Feeling Things', '', 'en'), P(E['feel'][0]),
     H3('Communication Technologies', '', 'en'), P(E['commtech'][1]),
     H3('Computation and Management', '', 'en'), P(E['compmgmt'][1]),
     H3('• IoT Services', '', 'en'), P(E['iotserv'][0]),
     H3('Semantics', '', 'en'), P(E['semant'][1]),
     H3('2.2. IoT, Cloud, BigData in the Marine', '', 'en'), P(E['s22'][0]),
     H3('2.2.1. Smart Ships', '', 'en'), P(E['s221'][0]),
     H3('(A) Various sensors and smart devices needed', '', 'en'), P(E['sA'][0]),
     H3('(B) Software needed', '', 'en'), P(E['sB'][0]),
     H3('(C) Various communication technologies needed', '', 'en'), P(E['sC'][0]),
     H3('2.2.2. Smart Ports', '', 'en'), P(E['s222'][0]), P(E['s222'][1]),
     H3('2.2.3. Big Data and Cloud in Shipping', '', 'en'), P(E['s223'][0]),
     H3('2.3. Related Works', '', 'en'),
     P(E['s23'][0]), P(E['s23'][1]), P(E['s23'][2]), P(E['s23'][3]),
     P(E['s23'][4]), P(E['s23'][5]), P(E['s23'][6]), P(E['s23'][7])],
    [H3('', '2.1. إنترنت الأشياء', 'ar'), A(AR['s21'])[0],
     H3('', '2.1.1. البنى الرئيسة لإنترنت الأشياء', 'ar'), A(AR['s211'][0])[0],
     A(AR['s211'][1])[0], A(AR['s211'][2])[0], A(AR['s211'][3])[0],
     H3('', 'طبقة التطبيق', 'ar'), A(AR['app_layer'])[0],
     H3('', 'طبقة الإرسال', 'ar'), A(AR['trans_layer'])[0],
     H3('', 'طبقة الحساسات', 'ar'), A(AR['sens_layer'][0])[0], A(AR['sens_layer'][1])[0],
     H3('', '2.1.2. عناصر إنترنت الأشياء وتقنياتها', 'ar'), A(AR['s212'])[0],
     H3('', '• التعريف', 'ar'), A(AR['ident'])[0],
     H3('', '• استشعار الأشياء', 'ar'), A(AR['feel'])[0],
     H3('', AR['commtech_head'], 'ar'), A(AR['commtech'])[0],
     H3('', AR['compmgmt_head'], 'ar'), A(AR['compmgmt'])[0],
     H3('', '• خدمات إنترنت الأشياء', 'ar'), A(AR['iotserv'])[0],
     H3('', AR['semant_head'], 'ar'), A(AR['semant'])[0],
     H3('', '2.2. إنترنت الأشياء والسحابة والبيانات الضخمة في المجال البحري', 'ar'), A(AR['s22'])[0],
     H3('', '2.2.1. السفن الذكية', 'ar'), A(AR['s221'])[0],
     H3('', '(أ) حساسات وأجهزة ذكية متنوعة لازمة', 'ar'), A(AR['sA'])[0],
     H3('', '(ب) برمجيات لازمة', 'ar'), A(AR['sB'])[0],
     H3('', '(ج) تقنيات اتصال متنوعة لازمة', 'ar'), A(AR['sC'])[0],
     H3('', '2.2.2. الموانئ الذكية', 'ar'), A(AR['s222'][0])[0], A(AR['s222'][1])[0],
     H3('', '2.2.3. البيانات الضخمة والسحابة في الشحن', 'ar'), A(AR['s223'])[0],
     H3('', '2.3. الأعمال ذات الصلة', 'ar'),
     A(AR['s23'][0])[0], A(AR['s23'][1])[0], A(AR['s23'][2])[0], A(AR['s23'][3])[0],
     A(AR['s23'][4])[0], A(AR['s23'][5])[0], A(AR['s23'][6])[0], A(AR['s23'][7])[0]])

sec('3. Problem Analysis in Ship Berthing', '3. تحليل مشكلة رسو السفن',
    [P(x) for x in E['s3']],
    A(*AR['s3']))

sec('4. Proposed System', '4. النظام المقترح',
    [H3('4.1. Architecture', '', 'en'), P(E['s41'][0]), P(E['s41'][1]),
     H3('4.1.1. Smart Berthing System for Ships (Application Layer)', '', 'en'), P(E['s411'][0]),
     H3('4.1.2. Smart Berthing System for Ships (Network Layer)', '', 'en'), P(E['s412'][0]),
     H3('4.1.3. Sensor Layer of the Smart Berthing System for Ships', '', 'en'), P(E['s413'][0]),
     H3('4.2. High-Level Design', '', 'en'), P(E['s42'][0]), P(E['s42'][1]),
     H3('4.3. Working Scenario', '', 'en'), P(E['s43'][0]),
     P(E['s43'][1]), P(E['s43'][2]), P(E['s43'][3]), P(E['s43'][4]),
     P(E['s43'][5]), P(E['s43'][6]), P(E['s43'][7]),
     P(E['s43'][8]), P(E['s43'][9]), P(E['s43'][10]),
     H3('4.3.1. Proposed System in the Ship', '', 'en'),
     P(E['s431'][0]), P(E['s431'][1]), P(E['s431'][2]), P(E['s431'][3]),
     H3('4.3.2. Proposed System at the Port', '', 'en'),
     P(E['s432'][0]), P(E['s432'][1]), P(E['s432'][2]), P(E['s432'][3]), P(E['s432'][4]),
     H3('4.3.3. Communication Technologies', '', 'en'),
     P(E['s433'][0]), P(E['s433'][1]), T1_EN, P(E['s433'][2]), P(E['s433'][3]), P(E['s433'][4])],
    [H3('', '4.1. البنية', 'ar'), A(AR['s41'][0])[0], A(AR['s41'][1])[0],
     H3('', '4.1.1. نظام الرسو الذكي للسفن (طبقة التطبيق)', 'ar'), A(AR['s411'])[0],
     H3('', '4.1.2. نظام الرسو الذكي للسفن (طبقة الشبكة)', 'ar'), A(AR['s412'])[0],
     H3('', '4.1.3. طبقة الحساسات في نظام الرسو الذكي للسفن', 'ar'), A(AR['s413'])[0],
     H3('', '4.2. التصميم عالي المستوى', 'ar'), A(AR['s42'][0])[0], A(AR['s42'][1])[0],
     H3('', '4.3. سيناريو العمل', 'ar'), A(AR['s43'][0])[0],
     A(AR['s43'][1])[0], A(AR['s43'][2])[0], A(AR['s43'][3])[0], A(AR['s43'][4])[0],
     A(AR['s43'][5])[0], A(AR['s43'][6])[0], A(AR['s43'][7])[0],
     A(AR['s43'][8])[0], A(AR['s43'][9])[0], A(AR['s43'][10])[0],
     H3('', '4.3.1. النظام المقترح في السفينة', 'ar'),
     A(AR['s431'][0])[0], A(AR['s431'][1])[0], A(AR['s431'][2])[0], A(AR['s431'][3])[0],
     H3('', '4.3.2. النظام المقترح في الميناء', 'ar'),
     A(AR['s432'][0])[0], A(AR['s432'][1])[0], A(AR['s432'][2])[0], A(AR['s432'][3])[0], A(AR['s432'][4])[0],
     H3('', '4.3.3. تقنيات الاتصال', 'ar'),
     A(AR['s433'][0])[0], A(AR['s433'][1])[0], T1_AR, A(AR['s433'][2])[0], A(AR['s433'][3])[0], A(AR['s433'][4])[0]])

sec('5. Implementation and Experiment', '5. التنفيذ والتجربة',
    [P(E['s5'][0]), P(E['s5'][1]), T2_EN, P(E['s53'][0]), P('Figure 10. Hardware implementation of the proposed port system [37,55].')],
    [A(AR['s5pre'][0])[0], A(AR['s5pre'][1])[0], T2_AR, A(AR['s53m'])[0], A(AR['fig10'])[0]])

sec('6. Results', '6. النتائج',
    [P(E['s6'][0]), P(E['s6'][1]), P(E['s6'][2]), P(E['s6'][3])],
    A(AR['s6'][0], AR['s6'][1], AR['s6'][2], AR['s6'][3]))

sec('7. Discussion', '7. المناقشة',
    [P(E['s7'][0])],
    A(AR['s7']))

sec('8. Conclusions', '8. الاستنتاجات',
    [P(E['s8'][0])],
    A(AR['s8']))

sec('Author Contributions, Funding and Conflicts of Interest', 'مساهمات المؤلفين والتمويل وتضارب المصالح',
    [P(x) for x in E['back']],
    A(*AR['back']))

sec('Appendix A. An Example of a Current Ship and Port Reporting Conversation', 'الملحق أ. مثال على محادثة إبلاغ حالية بين سفينة وميناء',
    [H3('Opening:', '', 'en'),
     P(E['app'][1]), P(E['app'][2]), P(E['app'][3]), P(E['app'][4]),
     H3('Message(s):', '', 'en'),
     P(E['app'][6]), P(E['app'][7]), P(E['app'][8]), P(E['app'][9]),
     P(E['app'][10]), P(E['app'][11]), P(E['app'][12]), P(E['app'][13]),
     H3('Closing:', '', 'en'),
     P(E['app'][15]),
     H3('Taking a Pilot Aboard:', '', 'en'),
     P(E['app'][17]), P(E['app'][18]), P(E['app'][19]), P(E['app'][20]),
     P(E['app'][21]), P(E['app'][22]), P(E['app'][23]), P(E['app'][24]), P(E['app'][25])],
    [H3('', 'الافتتاحية:', 'ar'),
     A(AR['app'][0])[0], A(AR['app'][1])[0], A(AR['app'][2])[0], A(AR['app'][3])[0],
     H3('', 'الرسائل:', 'ar'),
     A(AR['app'][4])[0], A(AR['app'][5])[0], A(AR['app'][6])[0], A(AR['app'][7])[0],
     A(AR['app'][8])[0], A(AR['app'][9])[0], A(AR['app'][10])[0], A(AR['app'][11])[0],
     H3('', 'الختام:', 'ar'),
     A(AR['app'][12])[0],
     H3('', 'استقبال مرشد:', 'ar'),
     A(AR['app'][13])[0], A(AR['app'][14])[0], A(AR['app'][15])[0], A(AR['app'][16])[0],
     A(AR['app'][17])[0], A(AR['app'][18])[0], A(AR['app'][19])[0], A(AR['app'][20])[0], A(AR['app'][21])[0]])

build(SLUG, meta, en, refs, NOTE_EN, NOTE_AR)
print('SECTIONS:', len(en), 'REFS:', len(refs))
