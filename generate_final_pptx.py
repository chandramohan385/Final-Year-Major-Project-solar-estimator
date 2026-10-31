import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

import optimized_slides_data as opt

slides_data = opt.optimized_slides

logo_path = os.path.abspath(r'c:\Users\A chandra mohan\OneDrive\Desktop\Final Year Major Project\solar-estimator\vjit_logo.png')

FONT_NAME = "Times New Roman"

NAVY = RGBColor(22, 46, 107)           # #162E6B (VJIT Official Navy)
ORANGE = RGBColor(230, 126, 34)        # #E67E22 (Accent Orange)
DARK_TEXT = RGBColor(31, 41, 55)       # #1F2937 (Deep Slate Body)
BORDER_GRAY = RGBColor(203, 213, 225)  # #CBD5E1 (Subtle Outer Border)
AMBER_DEPT = RGBColor(180, 83, 9)      # #B45309 (Department Footer)
SLATE_MUTED = RGBColor(100, 116, 139)  # #64748B (Slide Number)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

for idx, s in enumerate(slides_data):
    slide = prs.slides.add_slide(blank_layout)
    page_num = idx + 1
    
    # 1. Outer Border Frame (checks borders and keeps all content within bounds)
    border_rect = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.35), Inches(0.25), Inches(12.633), Inches(7.0)
    )
    border_rect.fill.background()
    border_rect.line.color.rgb = BORDER_GRAY
    border_rect.line.width = Pt(1.0)
    
    # 2. VJIT Flame Logo
    if os.path.exists(logo_path):
        slide.shapes.add_picture(logo_path, Inches(0.65), Inches(0.35), Inches(0.85), Inches(0.85))
    
    # 3. Top Header: VIDYA JYOTHI INSTITUTE OF TECHNOLOGY (Autonomous)
    header_box = slide.shapes.add_textbox(Inches(1.6), Inches(0.32), Inches(10.133), Inches(0.85))
    tf = header_box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0)
    tf.margin_right = Inches(0)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    
    p1 = tf.paragraphs[0]
    p1.text = "VIDYA JYOTHI INSTITUTE OF TECHNOLOGY"
    p1.font.name = FONT_NAME
    p1.font.size = Pt(22)
    p1.font.bold = True
    p1.font.color.rgb = NAVY
    p1.alignment = PP_ALIGN.CENTER
    
    p2 = tf.add_paragraph()
    p2.text = "(Autonomous)"
    p2.font.name = FONT_NAME
    p2.font.size = Pt(17)
    p2.font.bold = True
    p2.font.color.rgb = NAVY
    p2.alignment = PP_ALIGN.CENTER
    
    # 4. Orange Horizontal Divider Line
    orange_line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(1.22), Inches(12.033), Inches(0.04)
    )
    orange_line.fill.solid()
    orange_line.fill.fore_color.rgb = ORANGE
    orange_line.line.color.rgb = ORANGE
    
    # 5. Bottom Footer: Department of Artificial Intelligence
    dept_box = slide.shapes.add_textbox(Inches(4.666), Inches(6.82), Inches(4.0), Inches(0.35))
    dtf = dept_box.text_frame
    dtf.margin_top = Inches(0)
    dtf.margin_bottom = Inches(0)
    dp = dtf.paragraphs[0]
    dp.text = "Department of Artificial Intelligence"
    dp.font.name = FONT_NAME
    dp.font.size = Pt(13)
    dp.font.bold = True
    dp.font.color.rgb = AMBER_DEPT
    dp.alignment = PP_ALIGN.CENTER
    
    # 6. Bottom Page Number (except Slide 1)
    if page_num > 1:
        num_box = slide.shapes.add_textbox(Inches(11.3), Inches(6.82), Inches(1.3), Inches(0.35))
        ntf = num_box.text_frame
        ntf.margin_top = Inches(0)
        ntf.margin_bottom = Inches(0)
        np = ntf.paragraphs[0]
        np.text = str(page_num)
        np.font.name = FONT_NAME
        np.font.size = Pt(13)
        np.font.bold = True
        np.font.color.rgb = SLATE_MUTED
        np.alignment = PP_ALIGN.RIGHT
    
    # =========================================================
    # Content by Slide Type
    # =========================================================
    if s["type"] == "title":
        # Project Title
        tbox = slide.shapes.add_textbox(Inches(1.0), Inches(1.85), Inches(11.333), Inches(1.8))
        ttf = tbox.text_frame
        ttf.word_wrap = True
        tp = ttf.paragraphs[0]
        tp.text = s["title"]
        tp.font.name = FONT_NAME
        tp.font.size = Pt(28)
        tp.font.bold = True
        tp.font.color.rgb = NAVY
        tp.alignment = PP_ALIGN.CENTER
        
        # Guide Details (Left) - Exactly 20pt Times New Roman
        lbox = slide.shapes.add_textbox(Inches(1.2), Inches(4.2), Inches(5.2), Inches(2.2))
        ltf = lbox.text_frame
        ltf.word_wrap = True
        
        lp1 = ltf.paragraphs[0]
        lp1.text = "Under the guidance of:"
        lp1.font.name = FONT_NAME
        lp1.font.bold = True
        lp1.font.size = Pt(20)
        lp1.font.color.rgb = NAVY
        lp1.space_after = Pt(8)
        
        lp2 = ltf.add_paragraph()
        lp2.text = f"Guide Name : {s['guide']}"
        lp2.font.name = FONT_NAME
        lp2.font.size = Pt(20)
        lp2.font.color.rgb = DARK_TEXT
        lp2.space_after = Pt(6)
        
        lp3 = ltf.add_paragraph()
        lp3.text = f"Designation : {s['designation']}"
        lp3.font.name = FONT_NAME
        lp3.font.size = Pt(20)
        lp3.font.color.rgb = DARK_TEXT
        
        # Student Team Details (Right) - Exactly 20pt Times New Roman
        rbox = slide.shapes.add_textbox(Inches(6.8), Inches(4.2), Inches(5.7), Inches(2.2))
        rtf = rbox.text_frame
        rtf.word_wrap = True
        
        rp1 = rtf.paragraphs[0]
        rp1.text = "By :"
        rp1.font.name = FONT_NAME
        rp1.font.bold = True
        rp1.font.size = Pt(20)
        rp1.font.color.rgb = NAVY
        rp1.space_after = Pt(8)
        
        rp2 = rtf.add_paragraph()
        rp2.text = f"Team No : {s['team_no']}"
        rp2.font.name = FONT_NAME
        rp2.font.size = Pt(20)
        rp2.font.color.rgb = DARK_TEXT
        rp2.space_after = Pt(6)
        
        rp3 = rtf.add_paragraph()
        rp3.text = f"Name : {s['members'][0]}"
        rp3.font.name = FONT_NAME
        rp3.font.size = Pt(20)
        rp3.font.color.rgb = DARK_TEXT
        rp3.space_after = Pt(6)
        
        rp4 = rtf.add_paragraph()
        rp4.text = f"Name : {s['members'][1]}"
        rp4.font.name = FONT_NAME
        rp4.font.size = Pt(20)
        rp4.font.color.rgb = DARK_TEXT
        
    elif s["type"] == "bullets":
        # Slide Title
        tbox = slide.shapes.add_textbox(Inches(0.8), Inches(1.32), Inches(11.733), Inches(0.55))
        ttf = tbox.text_frame
        ttf.margin_top = Inches(0)
        ttf.margin_bottom = Inches(0)
        tp = ttf.paragraphs[0]
        tp.text = s["title"]
        tp.font.name = FONT_NAME
        tp.font.size = Pt(25)
        tp.font.bold = True
        tp.font.color.rgb = NAVY
        tp.alignment = PP_ALIGN.CENTER
        
        # Bullets Container
        bullets = s.get("bullets", [])
        num_bullets = len(bullets)
        
        cbox = slide.shapes.add_textbox(Inches(0.8), Inches(1.92), Inches(11.733), Inches(4.75))
        ctf = cbox.text_frame
        ctf.word_wrap = True
        ctf.margin_left = Inches(0.05)
        ctf.margin_right = Inches(0.05)
        ctf.margin_top = Inches(0)
        ctf.margin_bottom = Inches(0)
        
        spacing = Pt(2) if num_bullets >= 6 else Pt(5)
        
        for b_idx, (btitle, bdesc) in enumerate(bullets):
            p = ctf.paragraphs[0] if b_idx == 0 else ctf.add_paragraph()
            p.space_after = spacing
            p.line_spacing = 1.02
            
            run1 = p.add_run()
            run1.text = f"●  {btitle} "
            run1.font.name = FONT_NAME
            run1.font.bold = True
            run1.font.size = Pt(20)
            run1.font.color.rgb = DARK_TEXT
            
            run2 = p.add_run()
            run2.text = bdesc
            run2.font.name = FONT_NAME
            run2.font.bold = False
            run2.font.size = Pt(20)
            run2.font.color.rgb = DARK_TEXT
            
    elif s["type"] == "abstract":
        # Slide Title
        tbox = slide.shapes.add_textbox(Inches(0.8), Inches(1.32), Inches(11.733), Inches(0.55))
        ttf = tbox.text_frame
        ttf.margin_top = Inches(0)
        ttf.margin_bottom = Inches(0)
        tp = ttf.paragraphs[0]
        tp.text = s["title"]
        tp.font.name = FONT_NAME
        tp.font.size = Pt(25)
        tp.font.bold = True
        tp.font.color.rgb = NAVY
        tp.alignment = PP_ALIGN.CENTER
        
        abox = slide.shapes.add_textbox(Inches(0.8), Inches(2.05), Inches(11.733), Inches(4.65))
        atf = abox.text_frame
        atf.word_wrap = True
        atf.margin_left = Inches(0.05)
        atf.margin_right = Inches(0.05)
        atf.margin_top = Inches(0)
        atf.margin_bottom = Inches(0)
        
        ap1 = atf.paragraphs[0]
        ap1.text = s["text1"]
        ap1.font.name = FONT_NAME
        ap1.font.size = Pt(20)
        ap1.font.color.rgb = DARK_TEXT
        ap1.space_after = Pt(12)
        ap1.line_spacing = 1.08
        
        ap2 = atf.add_paragraph()
        ap2.text = s["text2"]
        ap2.font.name = FONT_NAME
        ap2.font.size = Pt(20)
        ap2.font.color.rgb = DARK_TEXT
        ap2.line_spacing = 1.08
        
    elif s["type"] == "base_paper":
        # Slide Title
        tbox = slide.shapes.add_textbox(Inches(0.8), Inches(1.32), Inches(11.733), Inches(0.55))
        ttf = tbox.text_frame
        ttf.margin_top = Inches(0)
        ttf.margin_bottom = Inches(0)
        tp = ttf.paragraphs[0]
        tp.text = s["title"]
        tp.font.name = FONT_NAME
        tp.font.size = Pt(25)
        tp.font.bold = True
        tp.font.color.rgb = NAVY
        tp.alignment = PP_ALIGN.CENTER
        
        bbox = slide.shapes.add_textbox(Inches(0.8), Inches(1.95), Inches(11.733), Inches(4.75))
        btf = bbox.text_frame
        btf.word_wrap = True
        btf.margin_left = Inches(0.05)
        btf.margin_right = Inches(0.05)
        btf.margin_top = Inches(0)
        btf.margin_bottom = Inches(0)
        
        bp1 = btf.paragraphs[0]
        bp1.text = f"❑  Paper {s['paper_num']}: {s['paper_title']}"
        bp1.font.name = FONT_NAME
        bp1.font.bold = True
        bp1.font.size = Pt(20)
        bp1.font.color.rgb = NAVY
        bp1.space_after = Pt(6)
        
        bp2 = btf.add_paragraph()
        bp2.text = f"❑  Authors: {s['authors']}"
        bp2.font.name = FONT_NAME
        bp2.font.bold = True
        bp2.font.size = Pt(20)
        bp2.font.color.rgb = DARK_TEXT
        bp2.space_after = Pt(6)
        
        bp3 = btf.add_paragraph()
        bp3.text = f"❑  Published by & Year: {s['published']}"
        bp3.font.name = FONT_NAME
        bp3.font.bold = True
        bp3.font.size = Pt(20)
        bp3.font.color.rgb = DARK_TEXT
        bp3.space_after = Pt(8)
        
        bp4 = btf.add_paragraph()
        bp4.text = f"❑  {s['desc']}"
        bp4.font.name = FONT_NAME
        bp4.font.size = Pt(20)
        bp4.font.color.rgb = DARK_TEXT
        bp4.line_spacing = 1.05
        
    elif s["type"] == "table":
        # Slide Title
        tbox = slide.shapes.add_textbox(Inches(0.8), Inches(1.32), Inches(11.733), Inches(0.55))
        ttf = tbox.text_frame
        ttf.margin_top = Inches(0)
        ttf.margin_bottom = Inches(0)
        tp = ttf.paragraphs[0]
        tp.text = s["title"]
        tp.font.name = FONT_NAME
        tp.font.size = Pt(24)
        tp.font.bold = True
        tp.font.color.rgb = NAVY
        tp.alignment = PP_ALIGN.CENTER
        
        rows_cnt = len(s["rows"]) + 1
        cols_cnt = 9
        table_shape = slide.shapes.add_table(rows_cnt, cols_cnt, Inches(0.5), Inches(1.95), Inches(12.333), Inches(4.7))
        tbl = table_shape.table
        
        col_widths = [Inches(0.6), Inches(2.4), Inches(1.3), Inches(2.0), Inches(1.7), Inches(1.7), Inches(1.3), Inches(0.6), Inches(0.733)]
        for c_i, w in enumerate(col_widths):
            tbl.columns[c_i].width = w
            
        headers = ["S. no", "Title, Authors", "Dataset", "Methodology", "Strengths", "Weakness", "Evaluation Metrics", "Year", "Link"]
        for c_i, h in enumerate(headers):
            cell = tbl.cell(0, c_i)
            cell.text = h
            p = cell.text_frame.paragraphs[0]
            p.font.name = FONT_NAME
            p.font.bold = True
            p.font.size = Pt(11)
            p.font.color.rgb = NAVY
            p.alignment = PP_ALIGN.CENTER
            
        for r_i, rdata in enumerate(s["rows"]):
            row_idx = r_i + 1
            tbl.cell(row_idx, 0).text = rdata["sno"]
            tbl.cell(row_idx, 1).text = rdata["title"]
            tbl.cell(row_idx, 2).text = rdata["dataset"]
            tbl.cell(row_idx, 3).text = rdata["method"]
            tbl.cell(row_idx, 4).text = rdata["strength"]
            tbl.cell(row_idx, 5).text = rdata["weakness"]
            tbl.cell(row_idx, 6).text = rdata["metrics"]
            tbl.cell(row_idx, 7).text = rdata["year"]
            tbl.cell(row_idx, 8).text = rdata["link"]
            
            for c_i in range(cols_cnt):
                cell = tbl.cell(row_idx, c_i)
                for p in cell.text_frame.paragraphs:
                    p.font.name = FONT_NAME
                    p.font.size = Pt(10)
                    p.font.color.rgb = DARK_TEXT
                    
    elif s["type"] == "thank_you":
        ty_box = slide.shapes.add_textbox(Inches(2.0), Inches(3.0), Inches(9.333), Inches(1.8))
        ty_tf = ty_box.text_frame
        typ = ty_tf.paragraphs[0]
        typ.text = "THANK YOU"
        typ.font.name = FONT_NAME
        typ.font.size = Pt(56)
        typ.font.bold = True
        typ.font.color.rgb = NAVY
        typ.alignment = PP_ALIGN.CENTER

# Universal enforcement of Times New Roman and explicit font size inheritance across every paragraph and run
for slide in prs.slides:
    for shape in slide.shapes:
        if shape.has_text_frame:
            for p in shape.text_frame.paragraphs:
                p.font.name = FONT_NAME
                for r in p.runs:
                    r.font.name = FONT_NAME
                    if r.font.size is None and p.font.size is not None:
                        r.font.size = p.font.size
        elif shape.has_table:
            for row in shape.table.rows:
                for cell in row.cells:
                    for p in cell.text_frame.paragraphs:
                        p.font.name = FONT_NAME
                        for r in p.runs:
                            r.font.name = FONT_NAME
                            if r.font.size is None and p.font.size is not None:
                                r.font.size = p.font.size

# 1. Save locally in solar-estimator folder
out_local = os.path.abspath(r'c:\Users\A chandra mohan\OneDrive\Desktop\Final Year Major Project\solar-estimator\Literature_Survey_Solar_Rooftop_TimesNewRoman.pptx')
prs.save(out_local)
print(f"Saved local: {out_local}")

# 2. Save also as the primary pptx file in solar-estimator and frontend/public
frontend_public = os.path.abspath(r'c:\Users\A chandra mohan\OneDrive\Desktop\Final Year Major Project\solar-estimator\frontend\public\Literature_Survey_Solar_Rooftop_TimesNewRoman.pptx')
prs.save(frontend_public)

# 3. Save directly to Downloads folder
out_downloads = r'C:\Users\A chandra mohan\Downloads\Literature_Survey_Solar_Rooftop_TimesNewRoman.pptx'
prs.save(out_downloads)
print(f"Saved downloads: {out_downloads}")
