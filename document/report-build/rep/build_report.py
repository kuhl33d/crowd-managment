import sys, re, os, shutil, zipfile, subprocess
SP = '/workspaces/crowd-managment/document/report-build'
SK = '/home/codespace/.claude/skills/synced/aac56f14-1192-470a-aa6e-fa22e3af6d4d_cc8b9794-aa4f-4332-9416-e11489437b55/docx'
TPL = '/workspaces/crowd-managment/document/Graduation_Project_Template.docx'
U = SP + '/rep/u'
shutil.rmtree(U, ignore_errors=True)
zipfile.ZipFile(TPL).extractall(U)
subprocess.run([sys.executable, SK + '/scripts/merge_runs.py', U + '/'], check=True, capture_output=True)
sys.path.insert(0, SP + '/rep')
import lib; lib.init(U)
from lib import *
import ch1, ch2, ch3, ch4

DOC = U + '/word/document.xml'
x = open(DOC, encoding='utf8').read()

# ------------------------------------------------------------ citations
REF = {**ch1.REFS1, **ch2.REFS2, **ch3.REFS3, **ch4.REFS4}
bodies = [''.join(ch1.C), ''.join(ch2.C), ''.join(ch3.C), ''.join(ch4.C)]
order = []
for b in bodies:
    for k in re.findall(r'\[@([a-z0-9]+)\]', b):
        if k not in order: order.append(k)
missing = [k for k in order if k not in REF]; assert not missing, missing
unused = [k for k in REF if k not in order]; assert not unused, unused
num = {k: i + 1 for i, k in enumerate(order)}
bodies = [re.sub(r'\[@([a-z0-9]+)\]', lambda m: f'[{num[m.group(1)]}]', b) for b in bodies]

# ------------------------------------------------------------ splice chapters
def para_start(s, i):
    return max(s.rfind('<w:p>', 0, i), s.rfind('<w:p ', 0, i))
def splice(s, first_heading, next_label, body):
    h = para_start(s, s.index('>' + first_heading + '<'))
    g = s.rfind('>Guidance: <', 0, h)
    start = para_start(s, g) if g != -1 and h - g < 1500 else h
    end = s.rfind('<w:p><w:pPr><w:sectPr', 0, s.index('>' + next_label + '<'))
    assert start < end
    return s[:start] + body + s[end:]
x = splice(x, '1.1  Overview', 'Chapter 2', bodies[0])
x = splice(x, '2.1  Introduction', 'Chapter 3', bodies[1])
x = splice(x, '3.1  Introduction', 'Chapter 4', bodies[2])
x = splice(x, '4.1  Introduction', 'Chapter 5', bodies[3])

# ------------------------------------------------------------ front matter
def replace_para(s, marker, new):
    i = s.index(marker); a = para_start(s, i); b = s.index('</w:p>', i) + 6
    return s[:a] + new + s[b:]
ACK = [
    'First and foremost, we thank Allah for giving us the strength, patience and knowledge to complete this project.',
    'We are deeply grateful to our supervisor, [Dr. Supervisor Name], for the guidance, encouragement and honest feedback that shaped this work from the first proposal to the final pilot, and for the many hours spent reviewing our designs and reports. We also thank our co-supervisor, [Eng. / Dr. Co-supervisor Name], for the technical advice that helped us solve difficult problems in computer vision, embedded systems and sensor fusion.',
    'We thank the Faculty of Computers and Information at [University Name], and the staff of the Department of [Department Name], for the knowledge and support they gave us throughout our studies and for providing the facilities needed for this project.',
    'We are grateful to the event organizers and security staff who shared their experience with us during the stakeholder interviews; their insight into the daily problems of crowd management defined the requirements of this system. We also thank [Venue / Organization Name] for allowing us to run the pilot test at their venue, and everyone who volunteered to walk through our tests.',
    'Finally, we thank our families for their constant support, encouragement and patience throughout our years of study. This work would not have been possible without them.',
]
x = replace_para(x, '[Thank Allah', ''.join(P(t) for t in ACK))

ABS = ('Large events depend on organizers knowing how many people are in each area and keeping visitors out of restricted zones, yet CCTV coverage is never complete, and existing video analytics treat people as anonymous and lose them between cameras. '
       'This project presents a Crowd-Aware Tracking System that locates every attendee of an indoor venue, both inside and outside camera coverage. '
       'Each attendee is identified by a QR scan in a single-file entrance lane, where a dedicated camera binds the identity and role to the person\'s appearance. '
       'A YOLO detector, the BoT-SORT tracker and OSNet re-identification embeddings follow enrolled people across cameras, and per-camera homographies place them on the floor plan. '
       'In camera blind spots, a Flutter mobile application streams step and heading data from the phone\'s inertial sensors to an extended Kalman filter, whose drift is corrected by every camera sighting and by scans of ESP32 checkpoint stations that display rotating, signed QR codes, while a hidden Markov model over the venue\'s zones keeps the estimate consistent with walls and doors. '
       'A web operations panel shows a live minimap, camera views, zone occupancy, and role-based trespass and capacity alerts. '
       'The detector was fine-tuned on the CrowdHuman dataset and on [n] labelled frames from the venue cameras. '
       'In a pilot at [venue / event] with [n] cameras and [n] participants, the system estimated the correct zone in blind spots [x]% of the time, located people inside camera coverage with a median error of [x] m, bound [x]% of gate scans to the correct person, and raised alerts within [x] s. '
       '[Conclusion / impact].')
i = x.index('150–300 words'); a = para_start(x, x.rfind('Guidance: ', 0, i)); b = x.index('</w:p>', i) + 6
x = x[:a] + x[b:]
x = replace_para(x, '[Context and problem]', P(ABS))
x = x.replace('[keyword 1]; [keyword 2]; [keyword 3]; [keyword 4]; [keyword 5]',
              'Crowd management; Multi-camera tracking; Person re-identification; Pedestrian dead reckoning; Sensor fusion; Kalman filter; Hidden Markov model')
ARABIC = ('تعتمد الفعاليات الكبيرة على معرفة المنظِّمين بعدد الأشخاص في كل منطقة ومنع الزوّار من دخول المناطق المحظورة، إلا أن تغطية كاميرات المراقبة لا تكون كاملة أبدًا، كما أن أنظمة تحليل الفيديو الحالية تتعامل مع الأشخاص بوصفهم مجهولي الهوية وتفقدهم عند انتقالهم من كاميرا إلى أخرى. '
          'يقدّم هذا المشروع نظامًا لتتبّع الأشخاص يراعي الحشود، يحدّد موقع كل زائر داخل مكان مغلق سواء كان داخل نطاق الكاميرات أو خارجه. '
          'يُعرَّف كل زائر عند الدخول بمسح رمز QR في ممرّ فردي تراقبه كاميرا مخصّصة تربط هويته ودوره بمظهره الخارجي. '
          'ويتتبّع النظام الأشخاص المسجَّلين عبر الكاميرات باستخدام نموذج YOLO للكشف، ومتتبّع BoT-SORT، وسمات إعادة التعرّف OSNet، ثم يُسقط مواقعهم على مخطط المكان باستخدام مصفوفات التحويل الإسقاطي (Homography). '
          'وفي المناطق التي لا تغطّيها الكاميرات، يرسل تطبيق هاتف مبني بإطار Flutter بيانات الخطوات والاتجاه من حسّاسات الحركة في الهاتف إلى مرشّح كالمان الممتد (EKF)، الذي يُصحَّح انحرافه عند كل رصد بالكاميرا وعند كل مسح لمحطات ESP32 تعرض رموز QR متغيّرة وموقَّعة رقميًّا، بينما يحافظ نموذج ماركوف المخفي (HMM) المبني على مناطق المكان على اتساق التقدير مع الجدران والأبواب. '
          'وتعرض لوحة تشغيل على الويب خريطة حيّة، ولقطات الكاميرات، ونسب إشغال المناطق، وتنبيهات التعدّي والازدحام حسب دور كل شخص. '
          'وفي تجربة ميدانية في [اسم المكان / الفعالية] باستخدام [عدد] كاميرات و[عدد] مشاركين، قدّر النظام المنطقة الصحيحة في المناطق غير المغطّاة بنسبة [x]%، وحدّد مواقع الأشخاص داخل نطاق الكاميرات بخطأ وسيط قدره [x] متر، وأطلق التنبيهات خلال [x] ثانية. '
          '[الخلاصة والأثر].')
x = x.replace('[اكتب هنا ملخص المشروع باللغة العربية: المشكلة، الحل المقترح، النتائج الرئيسية، والخلاصة.]', escape(ARABIC))
x = x.replace('[كلمة 1]؛ [كلمة 2]؛ [كلمة 3]', 'إدارة الحشود؛ التتبّع متعدّد الكاميرات؛ إعادة التعرّف على الأشخاص؛ الملاحة بالقصور الذاتي للمشاة؛ دمج المستشعرات')

# ------------------------------------------------------------ references
rs = para_start(x, x.index('[1]  A. Author')); re_ = x.index('</w:p>', x.index('29148:2018', rs)) + 6
def REFP(i, t):
    return ('<w:p><w:pPr><w:spacing w:after="120" w:line="276"/><w:ind w:left="567" w:hanging="567"/><w:jc w:val="left"/></w:pPr>'
            + runs(f'[{i}]  ' + t) + '</w:p>')
x = x[:rs] + ''.join(REFP(num[k], REF[k]) for k in order) + x[re_:]

# ------------------------------------------------------------ abbreviations
ai = x.index('>Abbreviation<'); ts = x.rfind('<w:tbl>', 0, ai); te = x.index('</w:tbl>', ai) + 8
tbl = x[ts:te]; rows = re.findall(r'<w:tr>.*?</w:tr>', tbl, re.S); data_row = rows[1]
keep = {}
for r in rows[1:]:
    cs = [''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', c)) for c in re.findall(r'<w:tc>.*?</w:tc>', r, re.S)]
    if cs[0] not in ('[ABC]', 'AUC', 'CE', 'ROC'): keep[cs[0]] = cs[1].replace('&amp;', '&')
keep.update({'BLE': 'Bluetooth Low Energy', 'CCTV': 'Closed-Circuit Television', 'CNN': 'Convolutional Neural Network',
    'EKF': 'Extended Kalman Filter', 'FPS': 'Frames Per Second', 'GPU': 'Graphics Processing Unit', 'HMAC': 'Hash-based Message Authentication Code',
    'HMM': 'Hidden Markov Model', 'HOTA': 'Higher Order Tracking Accuracy', 'IDF1': 'Identity F1 Score', 'IMU': 'Inertial Measurement Unit',
    'LCD': 'Liquid Crystal Display', 'MAE': 'Mean Absolute Error', 'mAP': 'mean Average Precision', 'MOT': 'Multi-Object Tracking',
    'MOTA': 'Multiple Object Tracking Accuracy', 'MQTT': 'Message Queuing Telemetry Transport', 'MTMCT': 'Multi-Target Multi-Camera Tracking',
    'NTP': 'Network Time Protocol', 'PDR': 'Pedestrian Dead Reckoning', 'QR': 'Quick Response (code)', 'Re-ID': 'Person Re-Identification',
    'RFID': 'Radio-Frequency Identification', 'RTSP': 'Real-Time Streaming Protocol', 'TLS': 'Transport Layer Security',
    'TOTP': 'Time-based One-Time Password', 'DFD': 'Data Flow Diagram', 'FP16': '16-bit Floating Point', 'JWT': 'JSON Web Token', 'ONNX': 'Open Neural Network Exchange', 'PoE': 'Power over Ethernet', 'RBAC': 'Role-Based Access Control', 'REST': 'Representational State Transfer', 'VLAN': 'Virtual Local Area Network', 'VRAM': 'Video Random-Access Memory', 'UQ': 'Unique (constraint)', 'PK / FK': 'Primary Key / Foreign Key', 'UWB': 'Ultra-Wideband', 'YOLO': 'You Only Look Once (object detector)'})
def fill(row, a, b):
    out = row
    for c, v in zip(re.findall(r'<w:tc>.*?</w:tc>', row, re.S), [a, b]):
        out = out.replace(c, re.sub(r'(<w:t[^>]*>)[^<]*(</w:t>)', lambda m: m.group(1) + escape(v) + m.group(2), c, count=1), 1)
    return out
newrows = ''.join(fill(data_row, k, keep[k]) for k in sorted(keep, key=str.upper))
x = x[:ts] + tbl[:tbl.index(rows[1])] + newrows + tbl[tbl.index(rows[-1]) + len(rows[-1]):] + x[te:]

assert '[@' not in x
open(DOC, 'w', encoding='utf8').write(x)
lib.save_rels()
print('refs:', len(order), '| words ch1/ch2/ch3:', [len(re.sub(r'<[^>]+>', ' ', b).split()) for b in bodies])
