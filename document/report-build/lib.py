import re, os, shutil, struct
from xml.sax.saxutils import escape
RF = '<w:rFonts w:ascii="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman" w:hAnsi="Times New Roman"/>'

def runs(text, extra=''):
    """**bold** and *italic* inline markup -> runs"""
    out = []
    for part in re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*)', text):
        if not part: continue
        rp = RF + extra
        if part.startswith('**'): part = part[2:-2]; rp += '<w:b/><w:bCs/>'
        elif part.startswith('*'): part = part[1:-1]; rp += '<w:i/><w:iCs/>'
        out.append(f'<w:r><w:rPr>{rp}</w:rPr><w:t xml:space="preserve">{escape(part)}</w:t></w:r>')
    return ''.join(out)

def P(text): return f'<w:p>{runs(text)}</w:p>'
def H(level, text): return f'<w:p><w:pPr><w:pStyle w:val="Heading{level}"/></w:pPr>{runs(text)}</w:p>'
def LI(text, num=2): return f'<w:p><w:pPr><w:pStyle w:val="ListParagraph"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="{num}"/></w:numPr></w:pPr>{runs(text)}</w:p>'
def CAP(kind, label, text):
    st = 'TableCaption' if kind == 'T' else 'FigureCaption'
    return (f'<w:p><w:pPr><w:pStyle w:val="{st}"/></w:pPr><w:r><w:rPr>{RF}<w:b/><w:bCs/></w:rPr><w:t xml:space="preserve">{label}: </w:t></w:r>'
            f'<w:r><w:rPr>{RF}</w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>')
SPACER = f'<w:p><w:pPr><w:spacing w:after="120"/></w:pPr><w:r><w:rPr>{RF}</w:rPr><w:t xml:space="preserve"></w:t></w:r></w:p>'

BRD = '<w:tcBorders><w:top w:val="single" w:color="7F7F7F" w:sz="4"/><w:left w:val="single" w:color="7F7F7F" w:sz="4"/><w:bottom w:val="single" w:color="7F7F7F" w:sz="4"/><w:right w:val="single" w:color="7F7F7F" w:sz="4"/></w:tcBorders>'
def cell(w, text, head=False, jc='left', shade=None):
    fill = '1F3864' if head else (shade or 'FFFFFF')
    m = 60 if head else 50
    rp = RF + ('<w:b/><w:bCs/><w:color w:val="FFFFFF"/>' if head else '<w:b w:val="false"/><w:bCs w:val="false"/>') + '<w:sz w:val="20"/><w:szCs w:val="20"/>'
    paras = ''.join(
        f'<w:p><w:pPr><w:spacing w:after="40" w:before="40" w:line="260"/><w:jc w:val="{"center" if head else jc}"/></w:pPr>'
        + ''.join(f'<w:r><w:rPr>{rp}{"<w:b/><w:bCs/>" if b else ""}</w:rPr><w:t xml:space="preserve">{escape(s)}</w:t></w:r>'
                  for s, b in [(s[2:-2], True) if s.startswith('**') else (s, False) for s in re.split(r'(\*\*[^*]+\*\*)', line) if s])
        + '</w:p>' for line in text.split('\n'))
    return (f'<w:tc><w:tcPr><w:tcW w:type="dxa" w:w="{w}"/>{BRD}<w:shd w:fill="{fill}" w:color="auto" w:val="clear"/>'
            f'<w:tcMar><w:top w:type="dxa" w:w="{m}"/><w:left w:type="dxa" w:w="100"/><w:bottom w:type="dxa" w:w="{m}"/><w:right w:type="dxa" w:w="100"/></w:tcMar>'
            f'<w:vAlign w:val="center"/></w:tcPr>{paras}</w:tc>')
def TABLE(widths, header, rows, jcs=None, keep=False):
    jcs = jcs or ['left'] * len(widths)
    tb = ('<w:tbl><w:tblPr><w:tblW w:type="dxa" w:w="%d"/><w:tblBorders><w:top w:val="single" w:color="auto" w:sz="4"/><w:left w:val="single" w:color="auto" w:sz="4"/><w:bottom w:val="single" w:color="auto" w:sz="4"/><w:right w:val="single" w:color="auto" w:sz="4"/><w:insideH w:val="single" w:color="auto" w:sz="4"/><w:insideV w:val="single" w:color="auto" w:sz="4"/></w:tblBorders></w:tblPr>' % sum(widths)
          + '<w:tblGrid>' + ''.join(f'<w:gridCol w:w="{w}"/>' for w in widths) + '</w:tblGrid>')
    tb += '<w:tr><w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>' + ''.join(cell(w, h, True) for w, h in zip(widths, header)) + '</w:tr>'
    for r in rows:
        tb += '<w:tr><w:trPr><w:cantSplit/></w:trPr>' + ''.join(cell(w, c, jc=j) for w, c, j in zip(widths, r, jcs)) + '</w:tr>'
    if keep:  # keep every row with the next one so the table does not split
        trs = re.findall(r'<w:tr>.*?</w:tr>', tb, re.S)
        for tr in trs[:-1]:
            tb = tb.replace(tr, tr.replace('<w:pPr><w:spacing', '<w:pPr><w:keepNext/><w:spacing'), 1)
    return tb + '</w:tbl>'

# ---- images ----
U = None; rels_p = None; rels = None; rid_n = None
def init(u):
    global U, rels_p, rels, rid_n
    U = u; rels_p = U + '/word/_rels/document.xml.rels'
    rels = open(rels_p, encoding='utf8').read()
    rid_n = max(int(n) for n in re.findall(r'Id="rId(\d+)"', rels)) + 1
    os.makedirs(U + '/word/media', exist_ok=True)
def save_rels():
    open(rels_p, 'w', encoding='utf8').write(rels)
pic_id = [100]
def IMG(png, name, width_dxa=8788):
    global rels, rid_n
    shutil.copy(png, U + '/word/media/' + name)
    rid = f'rId{rid_n}'; rid_n += 1
    rels = rels.replace('</Relationships>', f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{name}"/></Relationships>')
    with open(png, 'rb') as f:
        f.read(16); w, h = struct.unpack('>II', f.read(8))
    cx = width_dxa * 635; cy = int(cx * h / w)
    pic_id[0] += 1; i = pic_id[0]
    return (f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="60" w:line="240" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr><w:r><w:rPr>{RF}</w:rPr><w:drawing>'
            f'<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{i}" name="{name}"/>'
            '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="{i}" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
            '</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')

