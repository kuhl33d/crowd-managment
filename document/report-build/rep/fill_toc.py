import re, subprocess, sys
from xml.sax.saxutils import escape
R = '/workspaces/crowd-managment/document/report-build/rep'
DOC = R + '/u/word/document.xml'; STY = R + '/u/word/styles.xml'; PDF = sys.argv[1]
x = open(DOC, encoding='utf8').read()
RF = '<w:rFonts w:ascii="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman" w:hAnsi="Times New Roman"/>'

# ---- styles
sty = open(STY, encoding='utf8').read()
if 'w:styleId="TOC1"' not in sty:
    def st(i, ind, before, sz):
        return (f'<w:style w:type="paragraph" w:styleId="TOC{i}"><w:name w:val="toc {i}"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:uiPriority w:val="39"/><w:unhideWhenUsed/>'
                f'<w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="8788"/></w:tabs><w:spacing w:before="{before}" w:after="40" w:line="276" w:lineRule="auto"/><w:ind w:left="{ind}" w:right="567"/><w:jc w:val="left"/></w:pPr>'
                f'<w:rPr>{RF}<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr></w:style>')
    sty = sty.replace('</w:styles>', st(1, 0, 120, 24) + st(2, 360, 0, 24) + st(3, 720, 0, 22) + '</w:styles>')
    open(STY, 'w', encoding='utf8').write(sty)

# ---- entries from the document body (after the front-matter section)
body_from = x.index('>Chapter 1<')
def ptext(p): return ''.join(re.findall(r'<w:t(?: [^>]*)?>([^<]*)</w:t>', p)).replace('&amp;', '&').strip()
heads, figs, tabs = [], [], []
for m in re.finditer(r'<w:p>(?:(?!</w:p>).)*?<w:pStyle w:val="(Heading[123]|FigureCaption|TableCaption)"/>.*?</w:p>', x[body_from:], re.S):
    sty_, t = m.group(1), ptext(m.group(0))
    if not t: continue
    if sty_.startswith('Heading'): heads.append((int(sty_[-1]), t))
    elif sty_ == 'FigureCaption': figs.append((1, t))
    else: tabs.append((1, t))

# ---- page lookup in the rendered PDF
n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', PDF], capture_output=True, text=True).stdout).group(1))
pages = [' '.join(subprocess.run(['pdftotext', '-f', str(i), '-l', str(i), '-layout', PDF, '-'], capture_output=True, text=True).stdout.split()) for i in range(1, n + 1)]
def label(i):
    m = re.search(r'(\d+)\s*$', pages[i]); return m.group(1) if m else '?'
first = next(i for i, p in enumerate(pages) if 'CHAPTER 1' in p)
chap_no = {}
def locate(entries, kind):
    out, cur = [], first
    for lvl, t in entries:
        norm = ' '.join(t.split())
        if kind == 'head' and lvl == 1:
            k = len([1 for o in out if o[0] == 1])
            key = None
        if kind == 'head':
            m = re.match(r'(\d+)\.', norm)
            key = norm if lvl > 1 else None
        else:
            key = norm.split(':')[0] + ':'
        for i in range(cur, n):
            p = pages[i]
            if key is None:  # heading 1: chapter page or section title page
                if re.search(r'\bCHAPTER \d+\b', p) and norm in p and i > cur - 1 and not any(o[3] == i for o in out if o[0] == 1):
                    break
                if norm in p and p.find(norm) < 400 and not re.search(r'\bCHAPTER \d+\b', p) and not any(o[3] == i for o in out if o[0] == 1) and norm in ('Conclusion and Future Work', 'References', 'Appendices'):
                    break
            elif key in p:
                break
        else:
            raise SystemExit(f'not found: {t}')
        cur = i
        out.append((lvl, t, label(i), i))
    return out
H = locate(heads, 'head'); F = locate(figs, 'cap'); T = locate(tabs, 'cap')

def entry(lvl, t, pg):
    return (f'<w:pPr><w:pStyle w:val="TOC{lvl}"/></w:pPr><w:r><w:rPr>{RF}</w:rPr><w:t xml:space="preserve">{escape(t)}</w:t></w:r>'
            f'<w:r><w:rPr>{RF}</w:rPr><w:tab/></w:r><w:r><w:rPr>{RF}</w:rPr><w:t>{pg}</w:t></w:r>')
def fill(s, alias, items):
    a = s.index(f'<w:alias w:val="{alias}"/>'); c0 = s.index('<w:sdtContent>', a) + len('<w:sdtContent>'); c1 = s.index('</w:sdtContent>', a)
    instr = re.search(r'<w:instrText xml:space="preserve">([^<]*)</w:instrText>', s[c0:c1]).group(1)
    paras = []
    for k, (lvl, t, pg, _) in enumerate(items):
        e = entry(lvl, t, pg)
        if k == 0:
            e = e.replace('</w:pPr>', f'</w:pPr><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r><w:r><w:instrText xml:space="preserve">{instr}</w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r>', 1)
        if k == len(items) - 1:
            e += '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
        paras.append('<w:p>' + e + '</w:p>')
    return s[:c0] + ''.join(paras) + s[c1:]
x = fill(x, 'Table of Contents', H); x = fill(x, 'List of Figures', F); x = fill(x, 'List of Tables', T)
open(DOC, 'w', encoding='utf8').write(x)
import json; json.dump({'H': H, 'F': F, 'T': T}, open(R + '/toc.json', 'w'))
print('entries:', len(H), len(F), len(T))
