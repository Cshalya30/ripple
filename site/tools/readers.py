"""Every Kannada and Hindi line on the site, in one Word file for native readers. Args: say.json (from ca_check.mjs) out.docx"""
import json, sys
from docx import Document; from docx.shared import Pt, Cm, RGBColor; from docx.enum.section import WD_ORIENT; from docx.oxml.ns import qn; from docx.oxml import OxmlElement
say = json.load(open(sys.argv[1], encoding='utf-8')); clean = lambda t: t.replace('\u2060', '')
B = [(s['n'], s['kn'], s['hi']) for s in json.load(open(__file__.replace('tools\\readers.py', 'web/src/i18n/strings.json').replace('tools/readers.py', 'web/src/i18n/strings.json'), encoding='utf-8'))['signs']]
en_sign = {'1': 'Payment late', '2': 'Steel due (money is needed for the steel)', '3': 'If you wait: the order is late', '4': 'If you buy: the bank limit is crossed'}
rows = {'kn': [], 'hi': []}
for n, kn, hi, *_ in B:
    for l, t in (('kn', kn), ('hi', hi)): rows[l].append((f'Sign {n}', en_sign[n], t))
for l in rows:
    e, m = say['en'], say[l]; rows[l].append(('Message, first line', clean(e['lead']), clean(m['lead'])))
    for k in ('cash', 'chase', 'hold'): rows[l] += [(f'{e[k]['name']}, heading', e[k]['name'], clean(m[k]['name'])), (f'{e[k]['name']}, message', clean(e[k]['text']), clean(m[k]['text']))]
    rows[l].append(('Message, last line', e['end'], clean(m['end'])))
d = Document(); s = d.sections[0]; s.orientation = WD_ORIENT.LANDSCAPE; s.page_width, s.page_height = Cm(29.7), Cm(21); s.left_margin = s.right_margin = Cm(1.6); s.top_margin = s.bottom_margin = Cm(1.4)
def font(r, size, bold=False, color=None):
    r.font.size = Pt(size); r.bold = bold; r.font.name = 'Nirmala UI'; f = r._element.get_or_add_rPr().get_or_add_rFonts(); [f.set(qn('w:' + a), 'Nirmala UI') for a in ('ascii', 'hAnsi', 'cs', 'eastAsia')]
    z = OxmlElement('w:szCs'); z.set(qn('w:val'), str(int(size * 2))); r._element.rPr.append(z)
    if color: r.font.color.rgb = RGBColor.from_string(color)
def para(t, size, bold=False, after=4): p = d.add_paragraph(); font(p.add_run(t), size, bold, '0B2E22'); p.paragraph_format.space_after = Pt(after); return p
def shade(c, h): x = OxmlElement('w:shd'); x.set(qn('w:val'), 'clear'); x.set(qn('w:fill'), h); c._element.get_or_add_tcPr().append(x)
for i, (l, name) in enumerate((('kn', 'Kannada'), ('hi', 'Hindi'))):
    if i: d.add_page_break()
    para(f'Please check the {name}', 20, True, 2)
    para(f'These lines are for factory owners. They should sound like one owner talking to another, not like a textbook. If a line is fine, write OK. If not, write how you would say it. Signs must stay short: two to four words. Keep all figures as they are.', 11, after=8)
    t = d.add_table(rows=1, cols=4); t.style = 'Table Grid'; t.autofit = False; W = (Cm(4.2), Cm(7.6), Cm(8.0), Cm(6.7))
    for c, h in zip(t.rows[0].cells, ('Where', 'English meaning', name, 'OK, or your version')): c.text = ''; font(c.paragraphs[0].add_run(h), 10.5, True, 'F6EFDF'); shade(c, '14503B')
    tr = t.rows[0]._tr.get_or_add_trPr(); hd = OxmlElement('w:tblHeader'); hd.set(qn('w:val'), 'true'); tr.append(hd)
    for where, en, tx in rows[l]:
        r = t.add_row(); cs = OxmlElement('w:cantSplit'); r._tr.get_or_add_trPr().append(cs)
        for c, v, z in zip(r.cells, (where, en, tx, ''), (10, 10.5, 12, 12)): c.text = ''; font(c.paragraphs[0].add_run(v), z); c.paragraphs[0].paragraph_format.space_after = Pt(3); c.paragraphs[0].paragraph_format.space_before = Pt(3)
    for r in t.rows:
        for c, w in zip(r.cells, W): c.width = w
d.save(sys.argv[2]); print({k: len(v) for k, v in rows.items()})
