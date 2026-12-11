"""Build the TEL1482 exam supplement as an offline page and native-math DOCX.

Run with the workspace bundled Python, from any working directory.
The source PDF is copied separately and is never modified by this builder.
"""
from pathlib import Path
import copy
import html
import json
import math
import re
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / 'on-thi'
ASSETS = OUT / 'assets'
DOCS = ROOT / 'tai-lieu'
for path in (OUT, ASSETS, DOCS):
    path.mkdir(parents=True, exist_ok=True)
data = json.loads((HERE / 'questions.json').read_text(encoding='utf-8'))
questions = data['questions'] + json.loads((HERE / 'advanced.json').read_text(encoding='utf-8'))
sources = json.loads((HERE / 'sources.json').read_text(encoding='utf-8'))
groups = {'A':'So sánh các giao thức vô tuyến IoT', 'B':'Khái niệm nền tảng về kênh truyền',
          'C':'Kỹ thuật lớp vật lý', 'D':'Ứng dụng vô tuyến trong IoT'}
points = {'A':2, 'B':2, 'C':3, 'D':3}
expected = [f'{g}{i}' for g in groups for i in range(1,5)]
assert [q['id'] for q in questions] == expected
assert all(q.get('prompt') and q.get('blocks') and q.get('recall') for q in questions)
assert all(1 <= i <= len(sources) for q in questions for i in q['sources'])

# Each math expression has parallel native Word OMML and browser MathML trees.
def r(text):
    node = OxmlElement('m:r')
    pr = OxmlElement('m:rPr')
    normal = OxmlElement('m:nor')
    pr.append(normal)
    node.append(pr)
    t = OxmlElement('m:t'); t.text = text; t.set(qn('xml:space'), 'preserve'); node.append(t)
    return node, '<mtext>' + html.escape(text) + '</mtext>'

def row(*items):
    node = OxmlElement('m:e')
    parts = []
    for item in items:
        if isinstance(item, str): item = r(item)
        if item[0].tag == qn('m:e'):
            for child in item[0]: node.append(copy.deepcopy(child))
        else:
            node.append(copy.deepcopy(item[0]))
        parts.append(item[1])
    return node, '<mrow>' + ''.join(parts) + '</mrow>'

def wrap(tag, child):
    el = OxmlElement(tag)
    if child[0].tag == qn('m:e'):
        for part in child[0]: el.append(copy.deepcopy(part))
    else:
        el.append(copy.deepcopy(child[0]))
    return el

def frac(a,b):
    if isinstance(a,str): a=r(a)
    if isinstance(b,str): b=r(b)
    el=OxmlElement('m:f'); el.append(wrap('m:num',a)); el.append(wrap('m:den',b))
    return el, '<mfrac>'+a[1]+b[1]+'</mfrac>'

def sub(a,b):
    if isinstance(a,str): a=r(a)
    if isinstance(b,str): b=r(b)
    el=OxmlElement('m:sSub'); el.append(wrap('m:e',a)); el.append(wrap('m:sub',b))
    return el, '<msub>'+a[1]+b[1]+'</msub>'

def sup(a,b):
    if isinstance(a,str): a=r(a)
    if isinstance(b,str): b=r(b)
    el=OxmlElement('m:sSup'); el.append(wrap('m:e',a)); el.append(wrap('m:sup',b))
    return el, '<msup>'+a[1]+b[1]+'</msup>'

def root(a):
    if isinstance(a,str): a=r(a)
    el=OxmlElement('m:rad'); pr=OxmlElement('m:radPr'); hide=OxmlElement('m:degHide'); hide.set(qn('m:val'),'1'); pr.append(hide); el.append(pr); el.append(OxmlElement('m:deg')); el.append(wrap('m:e',a))
    return el, '<msqrt>'+a[1]+'</msqrt>'

def par(a): return row('(',a,')')
def log(base): return sub('log',base)
gamma = sub('γ','b')
maths = {
 'B1': [row('C = B ',log('2'),'(1 + γ),    γ = ',frac('S','N')),
        row('C(t) = B ',log('2'),'(1 + γ(t))'),
        row(sub('P','out'),'(R) = Pr{B ',log('2'),'(1 + γ) < R}')],
 'B2': [row(sub('P','r'),' = ',sub('P','t'),' + ',sub('G','t'),' + ',sub('G','r'),' − ',sub('L','path'),' − ',sub('L','tx'),' − ',sub('L','rx'),' − ',sub('L','other')),
        row('M = ',sub('P','r'),' − ',sub('P','sens'),',    ',sub('P','r'),' ≥ ',sub('P','sens'),' + ',sub('M','req'))],
 'B3': [row('m = ',frac(sup('E[X]','2'),'Var(X)'),',    X = ',sup('r','2'),',    m ≥ ',frac('1','2'))],
 'B4': [row(sub('G','dB'),' = 10 ',log('10'),frac(sub('P','2'),sub('P','1')),',    ',sub('P','dBm'),' = 10 ',log('10'),frac('P','1 mW'))],
 'C1': [row(sub('γ','SC'),' = ',sub('max','i'),sub('γ','i'),',    ',sub('γ','MRC'),' = ',sub('∑','i'),sub('γ','i'))],
 'C2': [row('P(g) = ',sup(par(row('μ − ',frac('N','g'))),'+'),',    g = ',sup('|h|','2'),',    ',sup('(x)','+'),' = max(x, 0)'),
        row('P(g) = ',frac(row(sub('γ','0'),'N'),'g'),',    E[P] = ',sub('γ','0'),'N E',par(frac('1','g')))],
 'C4': [row(sup(sub('P','b'),'AWGN'),' = Q',par(root(row('2',gamma))),',    ',gamma,' = ',frac(sub('E','b'),sub('N','0'))),
        row(sub('P̄','b'),' (Rayleigh) = ',frac('1','2'),par(row('1 − ',root(frac(sub('γ̄','b'),row('1 + ',sub('γ̄','b'))))))),
        row(sub('P̄','b'),' (Rayleigh) ≈ ',frac('1',row('4',sub('γ̄','b'))),'    khi ',sub('γ̄','b'),' ≫ 1')],
 'D3': [row(sub('E','cycle'),' = ',sub('∑','i'),sub('P','i'),sub('t','i'),' + ',sub('E','transition'),',    Ī = ',frac(row(sub('∑','i'),sub('I','i'),sub('t','i')),'T'))],
 'D4': [row(sub('T','s'),' = ',frac(sup('2','SF'),'BW'),',    ',sub('R','b'),' ≈ SF ',frac('BW',sup('2','SF')),frac('4','4 + CR'))]
}
for q in questions:
    assert len(maths.get(q['id'],[])) == sum('eq' in b for b in q['blocks']), q['id']

def font(size=32,bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf' if bold else 'C:/Windows/Fonts/arial.ttf',size)

def make_figures():
    im=Image.new('RGB',(1800,1060),'white'); d=ImageDraw.Draw(im)
    left,right,top,bottom=180,1710,100,895
    def xy(db,ber): return (left+(right-left)*db/30, top+(bottom-top)*(-math.log10(max(ber,1e-6)))/6)
    for k in range(7):
        y=xy(0,10**(-k))[1]; d.line((left,y,right,y),fill='#d9e0da',width=2)
        d.text((55,y-17),'1' if k==0 else '1e-'+str(k),font=font(30),fill='#273a30')
    for db in range(0,31,5):
        x=xy(db,1)[0]; d.line((x,top,x,bottom),fill='#e4e8e3',width=2)
        d.text((x-14,bottom+18),str(db),font=font(30),fill='#273a30')
    d.line((left,top,left,bottom,right,bottom),fill='#263e30',width=3)
    for mode,color in [('awgn','#245e43'),('rayleigh','#bc5c2e')]:
        pts=[]
        for step in range(601):
            db=step/20; g=10**(db/10)
            ber=0.5*math.erfc(math.sqrt(g)) if mode=='awgn' else 0.5*(1-math.sqrt(g/(1+g)))
            if ber>=1e-6: pts.append(xy(db,ber))
        d.line(pts,fill=color,width=6)
    d.text((45,35),'BER',font=font(32,True),fill='#263e30')
    d.text((675,985),'Eb/N0 trung bình (dB)',font=font(34),fill='#263e30')
    d.line((1040,145,1130,145),fill='#245e43',width=6); d.text((1150,125),'AWGN',font=font(31),fill='#263e30')
    d.line((1040,205,1130,205),fill='#bc5c2e',width=6); d.text((1150,185),'Rayleigh một nhánh',font=font(31),fill='#263e30')
    im.save(ASSETS/'ber.png')
    im=Image.new('RGB',(1800,790),'white'); d=ImageDraw.Draw(im)
    def box(x,y,w,h,lines):
        d.rounded_rectangle((x,y,x+w,y+h),radius=8,outline='#31533e',width=3)
        for i,line in enumerate(lines): d.text((x+w/2,y+32+i*43),line,font=font(30,i==0),fill='#213d2c',anchor='mt')
    def arrow(x1,y1,x2,y2):
        d.line((x1,y1,x2,y2),fill='#3d604b',width=4)
        ang=math.atan2(y2-y1,x2-x1)
        a=(x2-20*math.cos(ang-0.4),y2-20*math.sin(ang-0.4)); b=(x2-20*math.cos(ang+0.4),y2-20*math.sin(ang+0.4))
        d.polygon([(x2,y2),a,b],fill='#3d604b')
    box(20,100,350,155,['Cảm biến','Nhiệt độ • dòng/áp'])
    box(460,100,350,155,['Bộ điều khiển','Xử lý tại chỗ'])
    box(900,100,350,155,['Access point','Wi-Fi infrastructure'])
    box(1340,100,440,155,['Giám sát LAN/cloud','Lưu dữ liệu • cảnh báo'])
    arrow(370,178,450,178); arrow(810,178,890,178); arrow(1250,178,1330,178)
    box(460,460,530,155,['Bảo vệ tại chỗ','Giám sát • liên động độc lập'])
    box(1190,460,590,155,['Cơ cấu cắt phù hợp','Đưa về trạng thái an toàn'])
    arrow(635,255,635,450); arrow(990,538,1180,538)
    d.text((900,705),'Nhánh bảo vệ không phụ thuộc Wi-Fi, Internet hoặc cloud',font=font(33,True),fill='#864320',anchor='mt')
    im.save(ASSETS/'ev.png')

make_figures()
doc=Document()
section=doc.sections[0]
section.page_width=Inches(8.5); section.page_height=Inches(11)
section.top_margin=Inches(.75); section.bottom_margin=Inches(.7)
section.left_margin=section.right_margin=Inches(.8)
normal=doc.styles['Normal']; normal.font.name='Arial'; normal.font.size=Pt(11)
normal.paragraph_format.line_spacing=1.14; normal.paragraph_format.space_after=Pt(7)
for name,size in [('Title',25),('Subtitle',13),('Heading 1',19),('Heading 2',12.5),('Heading 3',11.5)]:
    style=doc.styles[name]; style.font.name='Arial'; style.font.size=Pt(size)
    style.font.color.rgb=RGBColor(0,0,0)
    style.paragraph_format.space_before=Pt(12 if name.startswith('Heading') else 0)
    style.paragraph_format.space_after=Pt(7)
    if name.startswith('Heading'): style.paragraph_format.keep_with_next=True
normal.paragraph_format.widow_control=True
# Built-in Title can carry a blue paragraph border in the default template.
for owner in (doc.element,doc.styles.element):
    for border in owner.xpath('//w:pBdr'):
        border.getparent().remove(border)

def link(paragraph,label,url):
    el=OxmlElement('w:hyperlink')
    if url.startswith('#'): el.set(qn('w:anchor'),url[1:])
    else: el.set(qn('r:id'),paragraph.part.relate_to(url,RT.HYPERLINK,is_external=True))
    run=OxmlElement('w:r'); pr=OxmlElement('w:rPr')
    color=OxmlElement('w:color'); color.set(qn('w:val'),'245E43'); pr.append(color)
    run.append(pr); t=OxmlElement('w:t'); t.text=label; run.append(t); el.append(run); paragraph._p.append(el)

def bookmark(p,name,idx):
    a=OxmlElement('w:bookmarkStart'); a.set(qn('w:id'),str(idx)); a.set(qn('w:name'),name)
    b=OxmlElement('w:bookmarkEnd'); b.set(qn('w:id'),str(idx))
    p._p.insert(0,a); p._p.append(b)

def table(rows):
    t=doc.add_table(rows=0,cols=len(rows[0])); t.alignment=WD_TABLE_ALIGNMENT.CENTER
    t.autofit=False
    ratios={2:[.28,.72],3:[.19,.405,.405],4:[.16,.28,.28,.28]}[len(rows[0])]
    for col,ratio in zip(t.columns,ratios): col.width=Inches(6.9*ratio)
    for i,rowtext in enumerate(rows):
        cells=t.add_row().cells
        for j,(cell,text) in enumerate(zip(cells,rowtext)):
            cell.width=Inches(6.9*ratios[j]); p=cell.paragraphs[0]
            p.paragraph_format.space_after=Pt(5); p.paragraph_format.space_before=Pt(5); p.paragraph_format.line_spacing=1.08
            run=p.add_run(text); run.font.size=Pt(10.3); run.bold=i==0
            if i==0: p.paragraph_format.keep_with_next=True
            props=cell._tc.get_or_add_tcPr()
            margins=OxmlElement('w:tcMar')
            for side in ('top','left','bottom','right'):
                el=OxmlElement('w:'+side); el.set(qn('w:w'),'90'); el.set(qn('w:type'),'dxa'); margins.append(el)
            props.append(margins)
            borders=OxmlElement('w:tcBorders')
            for edge in ('top','left','bottom','right'):
                el=OxmlElement('w:'+edge); el.set(qn('w:val'),'single'); el.set(qn('w:sz'),'4'); el.set(qn('w:color'),'D3DBD1'); borders.append(el)
            props.append(borders)
            if i==0:
                shade=OxmlElement('w:shd'); shade.set(qn('w:fill'),'E8EEE5'); props.append(shade)
        if i==0:
            prop=t.rows[-1]._tr.get_or_add_trPr(); prop.append(OxmlElement('w:tblHeader'))
        # A logical row remains on one page; all rows here fit individually.
        t.rows[-1]._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
    doc.add_paragraph().paragraph_format.space_after=Pt(1)

doc.add_paragraph(data['title'],style='Title')
doc.add_paragraph(data['subtitle'],style='Subtitle')
doc.add_paragraph('Kỹ thuật thông tin vô tuyến trong IoT')
doc.add_paragraph(data['exam'])
doc.add_paragraph('Ôn lần lượt theo mã A1–D4 để khớp bộ câu hỏi cuối kỳ. Mỗi lời giải triển khai đủ các ý đề hỏi; đoạn Nhớ để tự trả lời ở cuối dùng để kiểm tra sau khi đã hiểu cơ chế. Bộ 31 câu trong lớp học tiếp tục dùng để đọc sâu và luyện vận dụng.')
doc.add_paragraph('Lời giải biên soạn để tự học, không phải đáp án hoặc thang chấm chính thức của giảng viên. Các thông số tầm phủ và tốc độ ghi kèm điều kiện vì chúng thay đổi theo chuẩn, vùng và thiết bị.')
doc.add_paragraph('Cấu trúc và thời gian làm bài',style='Heading 2')
table([['Nhóm','Nội dung','Điểm và thời gian'],['A','So sánh giao thức','2 điểm • khoảng 15 phút'],['B','Nền tảng kênh truyền','2 điểm • khoảng 15 phút'],['C','Kỹ thuật lớp vật lý','3 điểm • khoảng 20 phút'],['D','Ứng dụng vô tuyến IoT','3 điểm • khoảng 20 phút']])
doc.add_paragraph('Dành 5 phút cuối đọc lại. Nhóm A phải kẻ bảng đủ 4 tiêu chí, ghi đơn vị. Nhóm B/C cần định nghĩa, cơ chế và công thức kèm điều kiện áp dụng. Nhóm D cần ví dụ và giải thích vì sao; vẽ sơ đồ ở câu kiến trúc trạm sạc. Đề không đòi hỏi tính toán phức tạp.')
toc=doc.add_paragraph('Mục lục 16 câu',style='Heading 1')
toc.paragraph_format.page_break_before=True
doc.add_paragraph('Đọc câu hỏi, che phần lời giải rồi tự trả lời từng ý. Sau đó đối chiếu bảng, công thức và phần Nhớ để tự trả lời. Các liên kết dưới đây dùng được trong Word.')
for q in questions:
    if q['id'].endswith('1'):
        doc.add_paragraph('Nhóm '+q['group']+' '+groups[q['group']],style='Heading 2')
    p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(3)
    link(p,q['id']+'  '+q['title'],'#'+q['id'])

web=[]
previous_group=None
for n,q in enumerate(questions,1):
    banner=doc.add_paragraph(f"Nhóm {q['group']}    {points[q['group']]} điểm    {groups[q['group']]}",style='Subtitle')
    banner.paragraph_format.keep_with_next=True
    banner.paragraph_format.space_before=Pt(22)
    if n==1: banner.paragraph_format.page_break_before=True
    previous_group=q['group']
    title=doc.add_paragraph(q['id']+' '+q['title'],style='Heading 1'); bookmark(title,q['id'],n)
    p=doc.add_paragraph(); p.add_run('Đề hỏi  ').bold=True; p.add_run(q['prompt'])
    web.append('<article id="'+q['id']+'"><p class="meta">Nhóm '+q['group']+' · '+str(points[q['group']])+' điểm</p><h2>'+html.escape(q['id']+' '+q['title'])+'</h2><p class="prompt"><strong>Đề hỏi</strong> '+html.escape(q['prompt'])+'</p>')
    eqindex=0
    for block in q['blocks']:
        if 'h' in block:
            doc.add_paragraph(block['h'],style='Heading 2'); web.append('<h3>'+html.escape(block['h'])+'</h3>')
        elif 'p' in block:
            doc.add_paragraph(block['p']); web.append('<p>'+html.escape(block['p'])+'</p>')
        elif 'table' in block:
            table(block['table']); web.append('<div class="table-wrap"><table>')
            for i,cells in enumerate(block['table']):
                tag='th' if i==0 else 'td'
                web.append('<tr>'+''.join('<'+tag+(' scope="col"' if i==0 else '')+'>'+html.escape(c)+'</'+tag+'>' for c in cells)+'</tr>')
            web.append('</table></div>')
        elif 'eq' in block:
            expr=maths[q['id']][eqindex]; eqindex+=1
            p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_together=True
            mathp=OxmlElement('m:oMathPara'); mathe=OxmlElement('m:oMath')
            for child in expr[0]: mathe.append(copy.deepcopy(child))
            mathp.append(mathe); p._p.append(mathp)
            # Equations remain editable in Word; browser supports the same structure through MathML.
            web.append('<div class="equation"><math xmlns="http://www.w3.org/1998/Math/MathML" display="block" aria-label="'+html.escape(block['alt'],quote=True)+'">'+expr[1]+'</math></div>')
        elif 'figure' in block:
            imagepath=ASSETS/(block['figure']+'.png')
            p=doc.add_paragraph(); p.paragraph_format.keep_with_next=True
            pic=p.add_run().add_picture(str(imagepath),width=Inches(6.65))
            pic._inline.docPr.set('descr',block['caption'])
            cap=doc.add_paragraph(block['caption']); cap.runs[0].italic=True; cap.runs[0].font.size=Pt(10)
            web.append('<figure><img src="assets/'+block['figure']+'.png" alt="'+html.escape(block['caption'],quote=True)+'"><figcaption>'+html.escape(block['caption'])+'</figcaption></figure>')
    doc.add_paragraph('Nhớ để tự trả lời',style='Heading 2'); doc.add_paragraph(q['recall'])
    web.append('<h3>Nhớ để tự trả lời</h3><p>'+html.escape(q['recall'])+'</p>')
    p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(4)
    p.add_run('Nguồn đối chiếu  ').bold=True
    web.append('<p class="refs">Nguồn đối chiếu ')
    for i in q['sources']:
        link(p,'['+str(i)+'] ','#src'+str(i)); web.append('<a href="#src'+str(i)+'">['+str(i)+']</a> ')
    web.append('</p>')
    if q['old']:
        doc.add_paragraph('Đọc sâu trong bộ 31 câu  '+', '.join('câu '+str(i) for i in q['old']))
        web.append('<p class="refs">Đọc sâu trong lớp học '+', '.join('<a href="../index.html#bai-'+str(i).zfill(2)+'">câu '+str(i)+'</a>' for i in q['old'])+'</p>')
    web.append('<p><a href="#muc-luc">↑ Mục lục</a></p></article>')

bib=doc.add_paragraph('Tài liệu đối chiếu',style='Heading 1')
bib.paragraph_format.page_break_before=True
doc.add_paragraph('Bộ câu hỏi nguồn quyết định phạm vi 16 câu và hình thức bài thi. Các tài liệu kỹ thuật bên dưới dùng để đối chiếu kiến thức, không thay thế cách ký hiệu hoặc quy ước riêng đã được giảng viên nêu trong lớp.')
for i,(label,url) in enumerate(sources,1):
    p=doc.add_paragraph(); bookmark(p,'src'+str(i),100+i)
    if i==1: p.add_run('[1] '+label+' • Cau hoi on tap cuoi ky TEL1482.pdf')
    else: link(p,'['+str(i)+'] '+label,url)
    if i!=1:
        p=doc.add_paragraph(url); p.runs[0].font.size=Pt(8.5); p.paragraph_format.space_after=Pt(6)

footer=section.footer.paragraphs[0]; footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
run=footer.add_run('TEL1482  •  '); run.font.size=Pt(9)
fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); footer._p.append(fld)
doc.core_properties.title=data['title']+' '+data['subtitle']
doc.core_properties.subject='Bộ 16 câu cuối kỳ theo bốn nhóm A B C D'
doc.core_properties.author=''
docpath=DOCS/'De_cuong_on_thi_TEL1482_16_cau_loi_giai_chi_tiet.docx'
doc.save(docpath)

navigation=[]
for group,title in groups.items():
    navigation.append('<h2>Nhóm '+group+' · '+html.escape(title)+'</h2><ul>')
    navigation.extend('<li><a href="#'+q['id']+'">'+html.escape(q['id']+' '+q['title'])+'</a></li>' for q in questions if q['group']==group)
    navigation.append('</ul>')
bibliography='<section class="sources"><h2>Tài liệu đối chiếu</h2><ol>'+''.join('<li id="src'+str(i)+'"><a href="'+html.escape(url,quote=True)+'">'+html.escape(label)+'</a></li>' for i,(label,url) in enumerate(sources,1))+'</ol></section>'
page='''<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#245e43"><title>16 câu ôn thi cuối kỳ TEL1482 · Sóng</title><link rel="stylesheet" href="exam.css"></head><body>
<a class="skip" href="#main">Đến nội dung đề cương</a><header><a href="../index.html">← Lớp học 31 câu</a><span>TEL1482 · Ôn thi cuối kỳ</span><button type="button" id="print">In đề cương</button></header>
<main id="main"><section class="intro"><p class="meta">Bộ câu hỏi cuối kỳ</p><h1>16 câu trọng tâm<br>và lời giải chi tiết</h1><p>'''+html.escape(data['exam'])+'''</p><p>Ôn theo bốn nhóm A–D bên dưới. Mỗi câu có đề hỏi, lời giải từng ý và đoạn nhớ để tự trả lời. Bộ 31 câu cũ tiếp tục dùng để đọc sâu và luyện vận dụng.</p><p class="downloads"><a href="../tai-lieu/De_cuong_on_thi_TEL1482_16_cau_loi_giai_chi_tiet.docx" download>Tải đề cương Word</a><a href="../tai-lieu/Cau_hoi_on_tap_cuoi_ky_TEL1482.pdf">Mở PDF đề gốc</a></p><p class="note">Lời giải biên soạn để tự học, không phải đáp án hay thang chấm chính thức. Tầm phủ và tốc độ là thông số tham khảo có điều kiện, cần phân biệt chuẩn, vùng và cấu hình.</p></section>
<nav id="muc-luc" aria-label="Mục lục 16 câu">'''+''.join(navigation)+'''</nav><section class="exam-guide"><h2>Cách trình bày trong 75 phút</h2><p>Nhóm A và B: khoảng 15 phút/câu. Nhóm C và D: khoảng 20 phút/câu. Dành 5 phút cuối đọc lại. So sánh bằng bảng đủ 4 tiêu chí và đơn vị; lý thuyết phải trả lời từng ý, ghi công thức kèm điều kiện; ứng dụng cần ví dụ và giải thích vì sao. Đề không đòi hỏi tính toán phức tạp.</p></section>'''+''.join(web)+bibliography+'''</main><footer>Học liệu chạy ngoại tuyến · Công thức Word là phương trình có thể chỉnh sửa</footer><script>document.getElementById('print').addEventListener('click',()=>window.print());</script></body></html>'''
(OUT/'index.html').write_text(page,encoding='utf-8')
print(json.dumps({'docx':str(docpath),'html':str(OUT/'index.html'),'questions':len(questions),'equations':sum(map(len,maths.values()))},ensure_ascii=False))
