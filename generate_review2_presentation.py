import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

import review2_slides_data as r2_data

slides_data = r2_data.review2_slides

logo_path = os.path.abspath(r'c:\Users\A chandra mohan\OneDrive\Desktop\Final Year Major Project\solar-estimator\vjit_logo.png')

FONT_NAME = "Times New Roman"

# Colors strictly adhering to user instructions:
# Titles & text: SOLID BLACK (not blue)
BLACK = RGBColor(0, 0, 0)
DARK_TEXT = RGBColor(0, 0, 0)
ORANGE = RGBColor(230, 126, 34)        # #E67E22 (Accent Orange Bar)
BORDER_GRAY = RGBColor(203, 213, 225)  # #CBD5E1 (Subtle Outer Border)
BOX_CYAN = RGBColor(2, 132, 199)       # #0284C7 (Footer Box Border Outline)
AMBER_DEPT = RGBColor(180, 83, 9)      # #B45309 (Department Text in Footer Box)
SLATE_MUTED = RGBColor(100, 116, 139)  # #64748B (Slide Number)
LIGHT_BG = RGBColor(248, 250, 252)     # #F8FAFC (Card Background for Diagrams)
BORDER_NAVY = RGBColor(15, 23, 42)     # #0F172A (Diagram borders)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

for idx, s in enumerate(slides_data):
    slide = prs.slides.add_slide(blank_layout)
    page_num = idx + 1
    
    # 1. Outer Border Frame (strict boundary containment)
    border_rect = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.35), Inches(0.25), Inches(12.633), Inches(7.0)
    )
    border_rect.fill.background()
    border_rect.line.color.rgb = BORDER_GRAY
    border_rect.line.width = Pt(1.0)
    
    # 2. VJIT Flame Logo on Top-Left
    if os.path.exists(logo_path):
        slide.shapes.add_picture(logo_path, Inches(0.65), Inches(0.32), Inches(0.85), Inches(0.85))
    
    # 3. Orange Horizontal Divider Line
    orange_line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(1.22), Inches(12.033), Inches(0.04)
    )
    orange_line.fill.solid()
    orange_line.fill.fore_color.rgb = ORANGE
    orange_line.line.color.rgb = ORANGE
    
    # 4. Top Header Area (Above Orange Bar)
    # Slide 1 and Last Slide (28): Institutional VJIT Heading in BLACK
    # Slides 2 to 27: Page Title in the header space in BLACK bold Times New Roman
    if page_num == 1 or page_num == 28:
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
        p1.font.color.rgb = BLACK
        p1.alignment = PP_ALIGN.CENTER
        
        p2 = tf.add_paragraph()
        p2.text = "(Autonomous)"
        p2.font.name = FONT_NAME
        p2.font.size = Pt(17)
        p2.font.bold = True
        p2.font.color.rgb = BLACK
        p2.alignment = PP_ALIGN.CENTER
    else:
        # Content Slides (2 to 27): Slide Page Title in header place
        header_box = slide.shapes.add_textbox(Inches(1.6), Inches(0.38), Inches(10.133), Inches(0.76))
        tf = header_box.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0)
        tf.margin_right = Inches(0)
        tf.margin_top = Inches(0)
        tf.margin_bottom = Inches(0)
        
        tp = tf.paragraphs[0]
        tp.text = s["title"]
        tp.font.name = FONT_NAME
        # Use 23-24pt for longer titles to ensure clean single line, 26pt for standard titles
        title_size = Pt(23) if len(s["title"]) > 42 else Pt(26)
        tp.font.size = title_size
        tp.font.bold = True
        tp.font.color.rgb = BLACK
        tp.alignment = PP_ALIGN.CENTER

    # 5. Bottom Footer Box: Styled outlined rectangular box matching demo format
    footer_box = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(4.3), Inches(6.75), Inches(4.733), Inches(0.40)
    )
    footer_box.fill.background()
    footer_box.line.color.rgb = BOX_CYAN
    footer_box.line.width = Pt(1.2)
    
    ftf = footer_box.text_frame
    ftf.word_wrap = False
    ftf.margin_left = Inches(0.1)
    ftf.margin_right = Inches(0.1)
    ftf.margin_top = Inches(0.04)
    ftf.margin_bottom = Inches(0.04)
    
    fp = ftf.paragraphs[0]
    fp.text = "Department of Artificial Intelligence"
    fp.font.name = FONT_NAME
    fp.font.size = Pt(14)
    fp.font.bold = True
    fp.font.color.rgb = AMBER_DEPT
    fp.alignment = PP_ALIGN.CENTER
    
    # 6. Bottom Page Number (except Slide 1)
    if page_num > 1:
        num_box = slide.shapes.add_textbox(Inches(11.3), Inches(6.78), Inches(1.3), Inches(0.35))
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
    # Slide Content Rendering by Type
    # =========================================================
    if s["type"] == "title":
        # Project Title & Subtitle (Centered)
        tbox = slide.shapes.add_textbox(Inches(1.0), Inches(1.75), Inches(11.333), Inches(2.1))
        ttf = tbox.text_frame
        ttf.word_wrap = True
        
        tp = ttf.paragraphs[0]
        tp.text = s["title"]
        tp.font.name = FONT_NAME
        tp.font.size = Pt(28)
        tp.font.bold = True
        tp.font.color.rgb = BLACK
        tp.alignment = PP_ALIGN.CENTER
        tp.space_after = Pt(8)
        
        sp = ttf.add_paragraph()
        sp.text = s.get("subtitle", "Major Project – Review 2 (Stage 2)")
        sp.font.name = FONT_NAME
        sp.font.size = Pt(22)
        sp.font.bold = True
        sp.font.color.rgb = ORANGE
        sp.alignment = PP_ALIGN.CENTER
        
        # Guide Details (Left) - Exactly 20pt Times New Roman, BLACK
        lbox = slide.shapes.add_textbox(Inches(1.0), Inches(4.2), Inches(5.4), Inches(2.2))
        ltf = lbox.text_frame
        ltf.word_wrap = True
        
        lp1 = ltf.paragraphs[0]
        lp1.text = "Under the guidance of:"
        lp1.font.name = FONT_NAME
        lp1.font.bold = True
        lp1.font.size = Pt(20)
        lp1.font.color.rgb = BLACK
        lp1.space_after = Pt(8)
        
        lp2 = ltf.add_paragraph()
        lp2.text = f"Guide Name : {s['guide']}"
        lp2.font.name = FONT_NAME
        lp2.font.size = Pt(20)
        lp2.font.color.rgb = BLACK
        lp2.space_after = Pt(6)
        
        lp3 = ltf.add_paragraph()
        lp3.text = f"Designation : {s['designation']}"
        lp3.font.name = FONT_NAME
        lp3.font.size = Pt(20)
        lp3.font.color.rgb = BLACK
        
        # Student Team Details (Right) - Exactly 20pt Times New Roman, BLACK
        rbox = slide.shapes.add_textbox(Inches(6.6), Inches(4.2), Inches(6.1), Inches(2.2))
        rtf = rbox.text_frame
        rtf.word_wrap = True
        
        rp1 = rtf.paragraphs[0]
        rp1.text = "By :"
        rp1.font.name = FONT_NAME
        rp1.font.bold = True
        rp1.font.size = Pt(20)
        rp1.font.color.rgb = BLACK
        rp1.space_after = Pt(8)
        
        rp2 = rtf.add_paragraph()
        rp2.text = f"Team No : {s['team_no']}"
        rp2.font.name = FONT_NAME
        rp2.font.size = Pt(20)
        rp2.font.color.rgb = BLACK
        rp2.space_after = Pt(6)
        
        rp3 = rtf.add_paragraph()
        rp3.text = f"Name : {s['members'][0]}"
        rp3.font.name = FONT_NAME
        rp3.font.size = Pt(20)
        rp3.font.color.rgb = BLACK
        rp3.space_after = Pt(6)
        
        rp4 = rtf.add_paragraph()
        rp4.text = f"Name : {s['members'][1]}"
        rp4.font.name = FONT_NAME
        rp4.font.size = Pt(20)
        rp4.font.color.rgb = BLACK
        
    elif s["type"] == "bullets":
        # Bullets Container starting right below orange line at Y=1.50
        bullets = s.get("bullets", [])
        num_bullets = len(bullets)
        
        cbox = slide.shapes.add_textbox(Inches(0.8), Inches(1.50), Inches(11.733), Inches(5.10))
        ctf = cbox.text_frame
        ctf.word_wrap = True
        ctf.margin_left = Inches(0.05)
        ctf.margin_right = Inches(0.05)
        ctf.margin_top = Inches(0)
        ctf.margin_bottom = Inches(0)
        
        spacing = Pt(3) if num_bullets >= 6 else Pt(5)
        
        for b_idx, (btitle, bdesc) in enumerate(bullets):
            p = ctf.paragraphs[0] if b_idx == 0 else ctf.add_paragraph()
            p.space_after = spacing
            p.line_spacing = 1.05
            
            run1 = p.add_run()
            run1.text = f"●  {btitle} "
            run1.font.name = FONT_NAME
            run1.font.bold = True
            run1.font.size = Pt(20)
            run1.font.color.rgb = BLACK
            
            run2 = p.add_run()
            run2.text = bdesc
            run2.font.name = FONT_NAME
            run2.font.bold = False
            run2.font.size = Pt(20)
            run2.font.color.rgb = BLACK
            
    elif s["type"] == "table":
        # Table starts at Y=1.48
        rows = s.get("rows", [])
        rows_cnt = len(rows) + 1
        cols_cnt = 4
        table_shape = slide.shapes.add_table(rows_cnt, cols_cnt, Inches(0.6), Inches(1.48), Inches(12.133), Inches(5.05))
        tbl = table_shape.table
        
        col_widths = [Inches(2.5), Inches(3.3), Inches(3.3), Inches(3.033)]
        for c_i, w in enumerate(col_widths):
            tbl.columns[c_i].width = w
            
        headers = ["Algorithm Name", "What It Does (Function)", "Why Selected (Advantage)", "How It Fits in System"]
        for c_i, h in enumerate(headers):
            cell = tbl.cell(0, c_i)
            cell.text = h
            p = cell.text_frame.paragraphs[0]
            p.font.name = FONT_NAME
            p.font.bold = True
            p.font.size = Pt(11)
            p.font.color.rgb = BLACK
            p.alignment = PP_ALIGN.CENTER
            
        for r_i, rdata in enumerate(rows):
            row_idx = r_i + 1
            tbl.cell(row_idx, 0).text = rdata["algo"]
            tbl.cell(row_idx, 1).text = rdata["function"]
            tbl.cell(row_idx, 2).text = rdata["why"]
            tbl.cell(row_idx, 3).text = rdata["fit"]
            
            for c_i in range(cols_cnt):
                cell = tbl.cell(row_idx, c_i)
                for p in cell.text_frame.paragraphs:
                    p.font.name = FONT_NAME
                    p.font.size = Pt(10)
                    p.font.color.rgb = BLACK
                    
    elif s["type"] == "diagram_block":
        # Block Diagram: Major Functional Modules (Section 4)
        # 5 modules arranged in two clear rows with input/output flow arrows
        modules = s.get("modules", [])
        
        # Row 1: Module 1, 2, 3
        card_w = Inches(3.6)
        card_h = Inches(2.2)
        top_r1 = Inches(1.55)
        top_r2 = Inches(4.15)
        
        # Positions:
        # Col 0: 0.8", Col 1: 4.86", Col 2: 8.93"
        coords = [
            (Inches(0.8), top_r1),
            (Inches(4.86), top_r1),
            (Inches(8.93), top_r1),
            (Inches(2.83), top_r2),
            (Inches(6.90), top_r2)
        ]
        
        for m_idx, (m_title, m_desc) in enumerate(modules):
            mx, my = coords[m_idx]
            box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, mx, my, card_w, card_h)
            box.fill.solid()
            box.fill.fore_color.rgb = LIGHT_BG
            box.line.color.rgb = BOX_CYAN
            box.line.width = Pt(1.5)
            
            btf = box.text_frame
            btf.word_wrap = True
            btf.margin_left = Inches(0.15)
            btf.margin_right = Inches(0.15)
            btf.margin_top = Inches(0.12)
            btf.margin_bottom = Inches(0.12)
            
            p_title = btf.paragraphs[0]
            p_title.text = m_title
            p_title.font.name = FONT_NAME
            p_title.font.size = Pt(14)
            p_title.font.bold = True
            p_title.font.color.rgb = BLACK
            p_title.alignment = PP_ALIGN.CENTER
            p_title.space_after = Pt(6)
            
            for line in m_desc.split("\n"):
                pl = btf.add_paragraph()
                pl.text = line
                pl.font.name = FONT_NAME
                pl.font.size = Pt(12)
                pl.font.bold = False
                pl.font.color.rgb = BLACK
                pl.space_after = Pt(2)
                
    elif s["type"] == "diagram_arch":
        # System Architecture: Layered Stack (Section 4)
        layers = s.get("layers", [])
        layer_h = Inches(1.15)
        layer_w = Inches(11.733)
        start_y = Inches(1.55)
        gap = Inches(0.12)
        
        for l_idx, (l_name, l_details) in enumerate(layers):
            ly = start_y + (l_idx * (layer_h + gap))
            
            # Layer Box
            l_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), ly, layer_w, layer_h)
            l_box.fill.solid()
            l_box.fill.fore_color.rgb = LIGHT_BG
            l_box.line.color.rgb = BOX_CYAN if l_idx % 2 == 0 else ORANGE
            l_box.line.width = Pt(1.5)
            
            ltf = l_box.text_frame
            ltf.word_wrap = True
            ltf.margin_left = Inches(0.2)
            ltf.margin_right = Inches(0.2)
            ltf.margin_top = Inches(0.1)
            ltf.margin_bottom = Inches(0.1)
            
            lp1 = ltf.paragraphs[0]
            lp1.text = f"Layer {l_idx + 1}: {l_name}"
            lp1.font.name = FONT_NAME
            lp1.font.size = Pt(16)
            lp1.font.bold = True
            lp1.font.color.rgb = BLACK
            lp1.space_after = Pt(4)
            
            lp2 = ltf.add_paragraph()
            lp2.text = l_details
            lp2.font.name = FONT_NAME
            lp2.font.size = Pt(13)
            lp2.font.bold = False
            lp2.font.color.rgb = BLACK
            
    elif s["type"] == "diagram_flow":
        # Flow Chart: Step-by-Step Flow with Input -> Processing -> Output (Section 4)
        steps = s.get("steps", [])
        # 6 steps arranged in a clean 3-col x 2-row pipeline
        step_w = Inches(3.6)
        step_h = Inches(2.25)
        top_r1 = Inches(1.55)
        top_r2 = Inches(4.15)
        
        coords = [
            (Inches(0.8), top_r1, "INPUT"),
            (Inches(4.86), top_r1, "PROCESSING"),
            (Inches(8.93), top_r1, "PROCESSING"),
            (Inches(0.8), top_r2, "PROCESSING / INTERACTIVE"),
            (Inches(4.86), top_r2, "PHYSICAL MODELING"),
            (Inches(8.93), top_r2, "OUTPUT AUDIT")
        ]
        
        for st_idx, (s_title, s_desc) in enumerate(steps):
            sx, sy, phase = coords[st_idx]
            
            box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, sx, sy, step_w, step_h)
            box.fill.solid()
            box.fill.fore_color.rgb = LIGHT_BG
            box.line.color.rgb = ORANGE if "OUTPUT" in phase else (BOX_CYAN if "INPUT" in phase else BORDER_NAVY)
            box.line.width = Pt(1.5)
            
            btf = box.text_frame
            btf.word_wrap = True
            btf.margin_left = Inches(0.15)
            btf.margin_right = Inches(0.15)
            btf.margin_top = Inches(0.10)
            btf.margin_bottom = Inches(0.10)
            
            p_badge = btf.paragraphs[0]
            p_badge.text = f"[{phase}] Step {st_idx + 1}: {s_title}"
            p_badge.font.name = FONT_NAME
            p_badge.font.size = Pt(13)
            p_badge.font.bold = True
            p_badge.font.color.rgb = ORANGE if "OUTPUT" in phase else BOX_CYAN
            p_badge.alignment = PP_ALIGN.CENTER
            p_badge.space_after = Pt(4)
            
            p_text = btf.add_paragraph()
            p_text.text = s_desc
            p_text.font.name = FONT_NAME
            p_text.font.size = Pt(12)
            p_text.font.bold = False
            p_text.font.color.rgb = BLACK
            p_text.line_spacing = 1.05
            
    elif s["type"] == "thank_you":
        ty_box = slide.shapes.add_textbox(Inches(1.0), Inches(2.4), Inches(11.333), Inches(2.6))
        ty_tf = ty_box.text_frame
        ty_tf.word_wrap = True
        
        typ = ty_tf.paragraphs[0]
        typ.text = "THANK YOU"
        typ.font.name = FONT_NAME
        typ.font.size = Pt(56)
        typ.font.bold = True
        typ.font.color.rgb = BLACK
        typ.alignment = PP_ALIGN.CENTER
        typ.space_after = Pt(12)
        
        tys = ty_tf.add_paragraph()
        tys.text = "High-Resolution Solar Rooftop Energy Potential Estimator"
        tys.font.name = FONT_NAME
        tys.font.size = Pt(22)
        tys.font.bold = True
        tys.font.color.rgb = ORANGE
        tys.alignment = PP_ALIGN.CENTER
        tys.space_after = Pt(6)
        
        tyq = ty_tf.add_paragraph()
        tyq.text = "Questions & Feedback"
        tyq.font.name = FONT_NAME
        tyq.font.size = Pt(18)
        tyq.font.bold = False
        tyq.font.color.rgb = BLACK
        tyq.alignment = PP_ALIGN.CENTER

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

# Output paths
out_downloads = r'C:\Users\A chandra mohan\Downloads\Major_Project_Review_2_Stage_2_Solar_Rooftop.pptx'
prs.save(out_downloads)
print(f"Saved downloads: {out_downloads}")

out_local = os.path.abspath(r'c:\Users\A chandra mohan\OneDrive\Desktop\Final Year Major Project\solar-estimator\Major_Project_Review_2_Stage_2_Solar_Rooftop.pptx')
prs.save(out_local)
print(f"Saved local: {out_local}")

frontend_public = os.path.abspath(r'c:\Users\A chandra mohan\OneDrive\Desktop\Final Year Major Project\solar-estimator\frontend\public\Major_Project_Review_2_Stage_2_Solar_Rooftop.pptx')
prs.save(frontend_public)
print(f"Saved public: {frontend_public}")
