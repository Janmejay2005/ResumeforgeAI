import io
from typing import Dict, Any
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, ListFlowable, ListItem
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY

class PDFService:
    def generate_resume_pdf(self, resume_data: Dict[str, Any], cover_letter_data: Dict[str, Any] = None) -> bytes:
        """Generates a professional ATS-compliant single-page PDF containing the resume and optional cover letter."""
        buffer = io.BytesIO()
        
        # 0.5 inch margins (36pt) for maximum single-page space utilization
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36
        )

        styles = getSampleStyleSheet()

        # Custom ATS Styles
        primary_color = colors.HexColor('#1E293B') # Slate 800
        accent_color = colors.HexColor('#2563EB')  # Royal Blue
        dark_text = colors.HexColor('#0F172A')     # Slate 900
        muted_text = colors.HexColor('#475569')    # Slate 600

        name_style = ParagraphStyle(
            'ATS_Name',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=20,
            leading=24,
            textColor=primary_color,
            alignment=TA_CENTER
        )

        contact_style = ParagraphStyle(
            'ATS_Contact',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=9,
            leading=12,
            textColor=muted_text,
            alignment=TA_CENTER
        )

        section_heading_style = ParagraphStyle(
            'ATS_Heading',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=11,
            leading=14,
            textColor=accent_color,
            textTransform='uppercase',
            spaceAfter=3
        )

        body_style = ParagraphStyle(
            'ATS_Body',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=9.5,
            leading=13,
            textColor=dark_text,
            alignment=TA_LEFT
        )

        bullet_style = ParagraphStyle(
            'ATS_Bullet',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=9,
            leading=12.5,
            textColor=dark_text,
            leftIndent=12,
            firstLineIndent=-8,
            spaceAfter=2
        )

        subheading_style = ParagraphStyle(
            'ATS_Subheading',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=10,
            leading=13,
            textColor=primary_color
        )

        meta_right_style = ParagraphStyle(
            'ATS_MetaRight',
            parent=styles['Normal'],
            fontName='Helvetica-Oblique',
            fontSize=9,
            leading=12,
            textColor=muted_text,
            alignment=TA_RIGHT
        )

        story = []

        # 1. Candidate Header
        name = resume_data.get('name', 'Candidate Name')
        story.append(Paragraph(name, name_style))
        story.append(Spacer(1, 4))

        contact_info = resume_data.get('contact_info', {})
        contact_bits = []
        if isinstance(contact_info, dict):
            for k in ['email', 'phone', 'location', 'linkedin', 'github']:
                if contact_info.get(k):
                    contact_bits.append(str(contact_info[k]))
        elif isinstance(contact_info, str):
            contact_bits.append(contact_info)

        contact_line = "  |  ".join(contact_bits) if contact_bits else "email@example.com  |  +91 98765 43210  |  Bhopal, India"
        story.append(Paragraph(contact_line, contact_style))
        story.append(Spacer(1, 6))

        # Divider line
        story.append(HRFlowable(width="100%", thickness=1.5, color=accent_color, spaceBefore=2, spaceAfter=8))

        # 2. Professional Summary
        summary = resume_data.get('summary')
        if summary:
            story.append(Paragraph("PROFESSIONAL SUMMARY", section_heading_style))
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#CBD5E1'), spaceBefore=1, spaceAfter=4))
            story.append(Paragraph(summary, body_style))
            story.append(Spacer(1, 8))

        # 3. Education
        education = resume_data.get('education', [])
        if education:
            story.append(Paragraph("EDUCATION", section_heading_style))
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#CBD5E1'), spaceBefore=1, spaceAfter=4))
            for edu in education:
                degree = edu.get('degree', '')
                institution = edu.get('institution', '')
                yr = edu.get('year', '')
                cgpa = edu.get('cgpa', '')

                col1 = Paragraph(f"<b>{degree}</b> — {institution}", subheading_style)
                col2_text = f"{yr} {f'| CGPA: {cgpa}' if cgpa else ''}"
                col2 = Paragraph(col2_text, meta_right_style)

                t = Table([[col1, col2]], colWidths=[380, 160])
                t.setStyle(TableStyle([
                    ('VALIGN', (0,0), (-1,-1), 'TOP'),
                    ('LEFTPADDING', (0,0), (-1,-1), 0),
                    ('RIGHTPADDING', (0,0), (-1,-1), 0),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 2),
                    ('TOPPADDING', (0,0), (-1,-1), 0),
                ]))
                story.append(t)
            story.append(Spacer(1, 8))

        # 4. Skills
        skills = resume_data.get('skills', {})
        if skills:
            story.append(Paragraph("SKILLS & COMPETENCIES", section_heading_style))
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#CBD5E1'), spaceBefore=1, spaceAfter=4))
            
            if isinstance(skills, dict):
                if skills.get('technical'):
                    tech_str = ", ".join(skills['technical']) if isinstance(skills['technical'], list) else str(skills['technical'])
                    story.append(Paragraph(f"<b>Technical Skills:</b> {tech_str}", body_style))
                if skills.get('tools'):
                    tools_str = ", ".join(skills['tools']) if isinstance(skills['tools'], list) else str(skills['tools'])
                    story.append(Paragraph(f"<b>Tools & Frameworks:</b> {tools_str}", body_style))
                if skills.get('soft_skills'):
                    soft_str = ", ".join(skills['soft_skills']) if isinstance(skills['soft_skills'], list) else str(skills['soft_skills'])
                    story.append(Paragraph(f"<b>Soft Skills:</b> {soft_str}", body_style))
            elif isinstance(skills, list):
                story.append(Paragraph(f"<b>Key Skills:</b> {', '.join(skills)}", body_style))
            story.append(Spacer(1, 8))

        # 5. Projects
        projects = resume_data.get('projects', [])
        if projects:
            story.append(Paragraph("KEY PROJECTS", section_heading_style))
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#CBD5E1'), spaceBefore=1, spaceAfter=4))
            for proj in projects:
                title = proj.get('title', 'Project')
                tech = proj.get('tech_stack', '')
                bullets = proj.get('bullets', [])

                proj_head = f"<b>{title}</b>"
                if tech:
                    proj_head += f" | <i>Tech Stack: {tech}</i>"

                story.append(Paragraph(proj_head, subheading_style))
                story.append(Spacer(1, 2))

                for bullet in bullets:
                    story.append(Paragraph(f"• {bullet}", bullet_style))
                story.append(Spacer(1, 4))
            story.append(Spacer(1, 4))

        # 6. Experience / Internships
        experience = resume_data.get('experience', [])
        if experience:
            story.append(Paragraph("EXPERIENCE & INTERNSHIPS", section_heading_style))
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#CBD5E1'), spaceBefore=1, spaceAfter=4))
            for exp in experience:
                role = exp.get('role', '')
                org = exp.get('organization', '')
                dur = exp.get('duration', '')
                bullets = exp.get('bullets', [])

                c1 = Paragraph(f"<b>{role}</b> — {org}", subheading_style)
                c2 = Paragraph(dur, meta_right_style)
                t = Table([[c1, c2]], colWidths=[380, 160])
                t.setStyle(TableStyle([
                    ('VALIGN', (0,0), (-1,-1), 'TOP'),
                    ('LEFTPADDING', (0,0), (-1,-1), 0),
                    ('RIGHTPADDING', (0,0), (-1,-1), 0),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 2),
                    ('TOPPADDING', (0,0), (-1,-1), 0),
                ]))
                story.append(t)
                for b in bullets:
                    story.append(Paragraph(f"• {b}", bullet_style))
                story.append(Spacer(1, 4))
            story.append(Spacer(1, 4))

        # 7. Achievements & Certifications
        achievements = resume_data.get('achievements', [])
        if achievements:
            story.append(Paragraph("ACHIEVEMENTS & CERTIFICATIONS", section_heading_style))
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#CBD5E1'), spaceBefore=1, spaceAfter=4))
            for ach in achievements:
                story.append(Paragraph(f"• {ach}", bullet_style))
            story.append(Spacer(1, 6))

        # 8. Append Cover Letter Page if provided
        if cover_letter_data:
            from reportlab.platypus import PageBreak
            story.append(PageBreak())

            story.append(Paragraph(name, name_style))
            story.append(Spacer(1, 4))
            story.append(Paragraph(contact_line, contact_style))
            story.append(HRFlowable(width="100%", thickness=1.5, color=accent_color, spaceBefore=4, spaceAfter=14))

            story.append(Paragraph("COVER LETTER", section_heading_style))
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#CBD5E1'), spaceBefore=1, spaceAfter=10))

            salutation = cover_letter_data.get('salutation', 'Dear Hiring Manager,')
            story.append(Paragraph(salutation, body_style))
            story.append(Spacer(1, 10))

            p1 = cover_letter_data.get('body_p1') or cover_letter_data.get('cover_letter_text', '')
            if p1:
                story.append(Paragraph(p1, body_style))
                story.append(Spacer(1, 10))

            p2 = cover_letter_data.get('body_p2')
            if p2:
                story.append(Paragraph(p2, body_style))
                story.append(Spacer(1, 10))

            p3 = cover_letter_data.get('body_p3')
            if p3:
                story.append(Paragraph(p3, body_style))
                story.append(Spacer(1, 14))

            sign_off = cover_letter_data.get('sign_off', f"Sincerely,\n{name}")
            story.append(Paragraph(sign_off.replace('\n', '<br/>'), body_style))

        # Build PDF
        doc.build(story)
        pdf_bytes = buffer.getvalue()
        buffer.close()
        return pdf_bytes

pdf_service = PDFService()
