from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER


# ── Color palettes ──────────────────────────────────────────────────────────
PALETTES = {
    'modern':  {'accent': colors.HexColor('#2563EB'), 'sidebar': colors.HexColor('#1E3A5F'),
                'light': colors.HexColor('#EFF6FF'), 'text': colors.HexColor('#1F2937'),
                'muted': colors.HexColor('#6B7280')},
    'classic': {'accent': colors.HexColor('#7C3AED'), 'sidebar': colors.HexColor('#4C1D95'),
                'light': colors.HexColor('#F5F3FF'), 'text': colors.HexColor('#111827'),
                'muted': colors.HexColor('#6B7280')},
    'minimal': {'accent': colors.HexColor('#059669'), 'sidebar': colors.HexColor('#064E3B'),
                'light': colors.HexColor('#ECFDF5'), 'text': colors.HexColor('#111827'),
                'muted': colors.HexColor('#6B7280')},
}

W, H = A4   # 595.27 x 841.89 pt


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _p(text, style):
    return Paragraph(text or '', style)

def _skill_bar(name, level, accent):
    levels = {'beginner': 1, 'intermediate': 2, 'advanced': 3, 'expert': 4}
    filled = levels.get(level, 2)
    dots = ''
    for i in range(4):
        color = '#FFFFFF' if i < filled else '#AAAAAA'
        dots += (f'<font color="{color}">●</font> ')
    return f'{name}  {dots}'


# ─────────────────────────────────────────────────────────────────────────────
# TEMPLATE: MODERN  (blue sidebar + main column)
# ─────────────────────────────────────────────────────────────────────────────

def generate_modern(cv, buffer):
    p = PALETTES['modern']
    SIDEBAR_W = 175
    MAIN_W = W - SIDEBAR_W - 30

    doc = SimpleDocTemplate(buffer, pagesize=A4,
                             leftMargin=0, rightMargin=0,
                             topMargin=30, bottomMargin=30)
    story = []

    def S(name, **kw):
        return ParagraphStyle(name, **kw)

    white = colors.white
    s_name = S('name', fontName='Helvetica-Bold', fontSize=22,
               textColor=white, leading=26)
    s_role = S('role', fontName='Helvetica', fontSize=11,
               textColor=colors.HexColor('#93C5FD'), leading=14)
    s_contact = S('contact', fontName='Helvetica', fontSize=8.5,
                  textColor=white, leading=13)
    s_sh = S('sh', fontName='Helvetica-Bold', fontSize=10,
             textColor=colors.HexColor('#93C5FD'), leading=14, spaceAfter=4)
    s_skill = S('skill', fontName='Helvetica', fontSize=8.5,
                textColor=white, leading=13)
    s_mh = S('mh', fontName='Helvetica-Bold', fontSize=12,
             textColor=p['accent'], leading=16, spaceBefore=10, spaceAfter=2)
    s_job = S('job', fontName='Helvetica-Bold', fontSize=10,
              textColor=p['text'], leading=13)
    s_co = S('co', fontName='Helvetica', fontSize=9,
             textColor=p['muted'], leading=12)
    s_body = S('body', fontName='Helvetica', fontSize=9,
               textColor=p['text'], leading=13)
    s_sum = S('sum', fontName='Helvetica', fontSize=9.5,
              textColor=p['text'], leading=14)

    sidebar = []
    sidebar.append(_p(cv.full_name, s_name))
    if cv.summary:
        first = cv.summary.split('.')[0][:60]
        sidebar.append(Spacer(1, 8))
        sidebar.append(_p(first, s_role))

    sidebar.append(Spacer(1, 12))
    for line in [cv.email, cv.phone, cv.location, cv.linkedin, cv.website]:
        if line:
            sidebar.append(_p(line, s_contact))

    if cv.skills.exists():
        sidebar.append(Spacer(1, 12))
        sidebar.append(_p('SKILLS', s_sh))
        sidebar.append(HRFlowable(width='100%', thickness=0.5,
                                 color=colors.HexColor('#3B5B8C'), spaceAfter=4))
        for sk in cv.skills.all():
            sidebar.append(_p(_skill_bar(sk.name, sk.level, p['accent']), s_skill))

    if cv.educations.exists():
        sidebar.append(Spacer(1, 12))
        sidebar.append(_p('EDUCATION', s_sh))
        sidebar.append(HRFlowable(width='100%', thickness=0.5,
                                 color=colors.HexColor('#3B5B8C'), spaceAfter=4))
        for ed in cv.educations.all():
            sidebar.append(_p(f'<b>{ed.degree}</b>', s_skill))
            sidebar.append(_p(ed.institution, s_contact))
            dates = f'{ed.start_date} – {ed.end_date}' if ed.end_date else ed.start_date
            sidebar.append(_p(dates, s_contact))
            sidebar.append(Spacer(1, 4))

    main = []
    def main_section(title):
        main.append(Spacer(1, 10))
        main.append(_p(title.upper(), s_mh))
        main.append(HRFlowable(width='100%', thickness=0.5,
                               color=p['accent'], spaceAfter=4))

    if cv.summary:
        main_section('Profile')
        main.append(_p(cv.summary, s_sum))

    if cv.experiences.exists():
        main_section('Experience')
        for exp in cv.experiences.all():
            dates = f'{exp.start_date} – {exp.end_date}'
            main.append(_p(f'<b>{exp.job_title}</b>  <font color="#6B7280" size="8">{dates}</font>', s_job))
            main.append(_p(exp.company, s_co))
            if exp.description:
                main.append(_p(exp.description, s_body))
            main.append(Spacer(1, 6))

    story.extend(main)

    def draw_sidebar(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(p['sidebar'])
        canvas.rect(0, 0, SIDEBAR_W, H, fill=1, stroke=0)

        y = H - 30
        for item in sidebar:
            if isinstance(item, Spacer):
                y -= item.height
                continue
            w, h = item.wrap(SIDEBAR_W - 28, H)
            item.drawOn(canvas, 14, y - h)
            y -= h + 2

        canvas.restoreState()

    doc.leftMargin = SIDEBAR_W + 20
    doc.build(story, onFirstPage=draw_sidebar, onLaterPages=draw_sidebar)


# ─────────────────────────────────────────────────────────────────────────────
# TEMPLATE: CLASSIC  (header band + two columns)
# ─────────────────────────────────────────────────────────────────────────────

def generate_classic(cv, buffer):
    p = PALETTES['classic']
    MARGIN = 2*cm

    doc = SimpleDocTemplate(buffer, pagesize=A4,
                             leftMargin=MARGIN, rightMargin=MARGIN,
                             topMargin=MARGIN, bottomMargin=MARGIN)
    story = []

    def S(name, **kw):
        return ParagraphStyle(name, **kw)

    s_name = S('n', fontName='Helvetica-Bold', fontSize=26, textColor=p['sidebar'],
                leading=30, alignment=TA_CENTER)
    s_contact = S('c', fontName='Helvetica', fontSize=9, textColor=p['muted'],
                   leading=13, alignment=TA_CENTER)
    s_sh = S('sh', fontName='Helvetica-Bold', fontSize=11, textColor=p['accent'],
              leading=14, spaceBefore=8, spaceAfter=3)
    s_job = S('job', fontName='Helvetica-Bold', fontSize=10, textColor=p['text'], leading=13)
    s_co  = S('co',  fontName='Helvetica-Oblique', fontSize=9, textColor=p['muted'], leading=12)
    s_body= S('body',fontName='Helvetica', fontSize=9, textColor=p['text'], leading=13)
    s_sum = S('sum', fontName='Helvetica', fontSize=10, textColor=p['text'],
               leading=14, alignment=TA_CENTER)

    # Header
    story.append(_p(cv.full_name, s_name))
    contacts = ' | '.join(filter(None, [cv.email, cv.phone, cv.location, cv.linkedin, cv.website]))
    story.append(_p(contacts, s_contact))
    story.append(HRFlowable(width='100%', thickness=2, color=p['accent'], spaceAfter=8))
    if cv.summary:
        story.append(_p(cv.summary, s_sum))
        story.append(Spacer(1, 6))

    # Two-column: left=Experience, right=Education+Skills
    LEFT_W = (W - 2*MARGIN) * 0.62
    RIGHT_W = (W - 2*MARGIN) * 0.34

    def section_paras(title, items_fn):
        parts = [_p(title.upper(), s_sh),
                 HRFlowable(width='100%', thickness=0.5, color=p['accent'], spaceAfter=4)]
        parts += items_fn()
        return parts

    def exp_items():
        out = []
        for exp in cv.experiences.all():
            dates = f'{exp.start_date} – {exp.end_date}'
            out.append(_p(f'<b>{exp.job_title}</b>', s_job))
            out.append(_p(f'{exp.company}  <font color="#9CA3AF">| {dates}</font>', s_co))
            if exp.description:
                out.append(_p(exp.description, s_body))
            out.append(Spacer(1, 6))
        return out

    def edu_items():
        out = []
        for ed in cv.educations.all():
            out.append(_p(f'<b>{ed.degree}</b>', s_job))
            out.append(_p(ed.institution, s_co))
            if ed.end_date:
                out.append(_p(f'{ed.start_date} – {ed.end_date}', s_body))
            out.append(Spacer(1, 5))
        return out

    def skill_items():
        out = []
        level_map = {'beginner':'25%','intermediate':'50%','advanced':'75%','expert':'100%'}
        for sk in cv.skills.all():
            out.append(_p(f'<b>{sk.name}</b>  <font color="#9CA3AF">({sk.level})</font>', s_body))
        return out

    left_content  = section_paras('Experience', exp_items) if cv.experiences.exists() else []
    right_content = []
    if cv.educations.exists():
        right_content += section_paras('Education', edu_items)
    if cv.skills.exists():
        right_content += section_paras('Skills', skill_items)

    if left_content or right_content:
        tbl = Table([[left_content, right_content]],
                    colWidths=[LEFT_W, RIGHT_W])
        tbl.setStyle(TableStyle([
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('LEFTPADDING', (0,0), (-1,-1), 0),
            ('RIGHTPADDING', (0,0), (-1,-1), 0),
            ('LEFTPADDING', (1,0), (1,-1), 14),
        ]))
        story.append(tbl)

    doc.build(story)


# ─────────────────────────────────────────────────────────────────────────────
# TEMPLATE: MINIMAL  (clean typography, green accents)
# ─────────────────────────────────────────────────────────────────────────────

def generate_minimal(cv, buffer):
    p = PALETTES['minimal']
    MARGIN = 2.5*cm

    doc = SimpleDocTemplate(buffer, pagesize=A4,
                             leftMargin=MARGIN, rightMargin=MARGIN,
                             topMargin=MARGIN, bottomMargin=MARGIN)
    story = []

    def S(name, **kw):
        return ParagraphStyle(name, **kw)

    s_name = S('n', fontName='Helvetica-Bold', fontSize=30, textColor=p['text'],
                leading=36, spaceAfter=2)
    s_contact = S('c', fontName='Helvetica', fontSize=9, textColor=p['muted'],
                   leading=13)
    s_sh  = S('sh', fontName='Helvetica-Bold', fontSize=10, textColor=p['accent'],
               leading=14, spaceBefore=14, spaceAfter=4)
    s_job = S('job', fontName='Helvetica-Bold', fontSize=10, textColor=p['text'], leading=13)
    s_date= S('date',fontName='Helvetica', fontSize=8.5, textColor=p['muted'], leading=12)
    s_body= S('body',fontName='Helvetica', fontSize=9.5, textColor=p['text'], leading=14)
    s_sum = S('sum', fontName='Helvetica', fontSize=10, textColor=p['text'], leading=15, spaceAfter=8)

    story.append(_p(cv.full_name, s_name))
    contacts = '  ·  '.join(filter(None, [cv.email, cv.phone, cv.location]))
    story.append(_p(contacts, s_contact))
    if cv.linkedin or cv.website:
        links = '  ·  '.join(filter(None, [cv.linkedin, cv.website]))
        story.append(_p(links, s_contact))
    story.append(Spacer(1, 6))
    story.append(HRFlowable(width='100%', thickness=1.5, color=p['accent'], spaceAfter=8))

    if cv.summary:
        story.append(_p(cv.summary, s_sum))

    if cv.experiences.exists():
        story.append(_p('EXPERIENCE', s_sh))
        story.append(HRFlowable(width='100%', thickness=0.4, color=colors.HexColor('#D1FAE5'), spaceAfter=6))
        for exp in cv.experiences.all():
            dates = f'{exp.start_date} – {exp.end_date}'
            row = Table([[_p(f'<b>{exp.job_title}</b>, {exp.company}', s_job),
                          _p(dates, s_date)]],
                        colWidths=[(W-2*MARGIN)*0.72, (W-2*MARGIN)*0.28])
            row.setStyle(TableStyle([
                ('VALIGN', (0,0),(-1,-1),'TOP'),
                ('LEFTPADDING',(0,0),(-1,-1),0),
                ('RIGHTPADDING',(0,0),(-1,-1),0),
                ('ALIGN',(1,0),(1,-1),'RIGHT'),
            ]))
            story.append(row)
            if exp.description:
                story.append(_p(exp.description, s_body))
            story.append(Spacer(1, 8))

    if cv.educations.exists():
        story.append(_p('EDUCATION', s_sh))
        story.append(HRFlowable(width='100%', thickness=0.4, color=colors.HexColor('#D1FAE5'), spaceAfter=6))
        for ed in cv.educations.all():
            dates = f'{ed.start_date} – {ed.end_date}' if ed.end_date else ed.start_date
            row = Table([[_p(f'<b>{ed.degree}</b>, {ed.institution}', s_job),
                          _p(dates, s_date)]],
                        colWidths=[(W-2*MARGIN)*0.72, (W-2*MARGIN)*0.28])
            row.setStyle(TableStyle([
                ('VALIGN',(0,0),(-1,-1),'TOP'),
                ('LEFTPADDING',(0,0),(-1,-1),0),
                ('RIGHTPADDING',(0,0),(-1,-1),0),
                ('ALIGN',(1,0),(1,-1),'RIGHT'),
            ]))
            story.append(row)
            story.append(Spacer(1, 6))

    if cv.skills.exists():
        story.append(_p('SKILLS', s_sh))
        story.append(HRFlowable(width='100%', thickness=0.4, color=colors.HexColor('#D1FAE5'), spaceAfter=6))
        skill_names = ', '.join(sk.name for sk in cv.skills.all())
        story.append(_p(skill_names, s_body))

    doc.build(story)


# ─────────────────────────────────────────────────────────────────────────────
# PUBLIC ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

def generate_cv_pdf(cv):
    buffer = BytesIO()
    generators = {
        'modern':  generate_modern,
        'classic': generate_classic,
        'minimal': generate_minimal,
    }
    fn = generators.get(cv.template, generate_modern)
    fn(cv, buffer)
    buffer.seek(0)
    return buffer
