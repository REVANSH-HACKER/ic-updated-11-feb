"""
PDF generation utilities for India Chamber
Generates professional PDF receipts and documents
"""
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from io import BytesIO
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


def generate_membership_receipt_pdf(membership_details):
    """
    Generate a professional PDF receipt for membership applications.
    
    Args:
        membership_details (dict): Dictionary containing membership application details
        
    Returns:
        BytesIO: PDF file content as bytes
    """
    try:
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, 
                              rightMargin=0.75*inch, leftMargin=0.75*inch,
                              topMargin=1*inch, bottomMargin=0.75*inch)
        
        story = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1e40af'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=styles['Normal'],
            fontSize=14,
            textColor=colors.HexColor('#64748b'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#1e293b'),
            spaceAfter=12,
            spaceBefore=20,
            fontName='Helvetica-Bold'
        )
        
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#1e293b'),
            spaceAfter=6,
            fontName='Helvetica'
        )
        
        # Header
        story.append(Paragraph("INDIA CHAMBER", title_style))
        story.append(Paragraph("Membership Application Receipt", subtitle_style))
        
        # Receipt Number and Date
        receipt_date = datetime.now().strftime('%B %d, %Y')
        receipt_info = [
            ['Receipt Date:', receipt_date],
            ['Status:', 'Application Received']
        ]
        
        receipt_table = Table(receipt_info, colWidths=[2*inch, 3.5*inch])
        receipt_table.setStyle(TableStyle([
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#64748b')),
            ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#1e293b')),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(receipt_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Membership Summary Section
        story.append(Paragraph("Membership Summary", heading_style))
        
        membership_data = [
            ['Membership Tier:', membership_details.get('membership_tier_name', 'N/A')],
            ['Category:', membership_details.get('membership_category', 'N/A')],
            ['Membership Fee:', membership_details.get('membership_price', 'N/A')],
        ]
        
        membership_table = Table(membership_data, colWidths=[2*inch, 4*inch])
        membership_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8fafc')),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#475569')),
            ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#1e293b')),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, 1), 'Helvetica'),
            ('FONTNAME', (1, 2), (1, 2), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('FONTSIZE', (1, 2), (1, 2), 14),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e2e8f0')),
        ]))
        story.append(membership_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Applicant Information
        story.append(Paragraph("Applicant Information", heading_style))
        
        applicant_data = [
            ['Full Name:', membership_details.get('contact_name', 'N/A')],
            ['Designation:', membership_details.get('contact_title', 'N/A')],
            ['Email:', membership_details.get('contact_email', 'N/A')],
            ['Phone:', membership_details.get('contact_phone', 'N/A')],
        ]
        
        if membership_details.get('contact_linkedin'):
            applicant_data.append(['LinkedIn:', membership_details.get('contact_linkedin', '')])
        
        applicant_table = Table(applicant_data, colWidths=[2*inch, 4*inch])
        applicant_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8fafc')),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#475569')),
            ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#1e293b')),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e2e8f0')),
        ]))
        story.append(applicant_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Organization Information
        story.append(Paragraph("Organization Information", heading_style))
        
        org_data = [
            ['Organization:', membership_details.get('org_name', 'N/A')],
            ['Industry:', membership_details.get('org_industry', 'N/A')],
            ['Size:', membership_details.get('org_size', 'N/A')],
        ]
        
        if membership_details.get('org_turnover'):
            org_data.append(['Annual Turnover:', membership_details.get('org_turnover', '')])
        
        if membership_details.get('org_website'):
            org_data.append(['Website:', membership_details.get('org_website', '')])
        
        org_table = Table(org_data, colWidths=[2*inch, 4*inch])
        org_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8fafc')),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#475569')),
            ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#1e293b')),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e2e8f0')),
        ]))
        story.append(org_table)
        
        # Organization Description
        if membership_details.get('org_description'):
            story.append(Spacer(1, 0.15*inch))
            desc_para = Paragraph(
                f"<b>Description:</b> {membership_details.get('org_description', '')}",
                normal_style
            )
            story.append(desc_para)
        
        story.append(Spacer(1, 0.3*inch))
        
        # Application Preferences & Additional Information
        story.append(Paragraph("Application Details and Preferences", heading_style))
        
        additional_info = []
        
        # Areas of Interest
        if membership_details.get('membership_interests'):
            additional_info.append(
                Paragraph(f"<b>Areas of Interest:</b><br/>{membership_details.get('membership_interests', 'N/A')}", normal_style)
            )
            additional_info.append(Spacer(1, 0.15*inch))
        
        # Motivation
        if membership_details.get('membership_motivation'):
            additional_info.append(
                Paragraph(f"<b>Motivation for Joining:</b><br/>{membership_details.get('membership_motivation', 'N/A')}", normal_style)
            )
            additional_info.append(Spacer(1, 0.15*inch))
        
        # Planned Contribution
        if membership_details.get('membership_contribution'):
            additional_info.append(
                Paragraph(f"<b>Planned Contribution:</b><br/>{membership_details.get('membership_contribution', 'N/A')}", normal_style)
            )
            additional_info.append(Spacer(1, 0.15*inch))
        
        # Additional preferences
        pref_data = []
        if membership_details.get('preferred_start_date'):
            pref_data.append(['Preferred Start Date:', membership_details.get('preferred_start_date', 'N/A')])
        
        if membership_details.get('referral_source'):
            pref_data.append(['Referral Source:', membership_details.get('referral_source', 'N/A')])
        
        if membership_details.get('created_at'):
            pref_data.append(['Application Submitted:', membership_details.get('created_at', 'N/A')])
        
        if pref_data:
            pref_table = Table(pref_data, colWidths=[2*inch, 4*inch])
            pref_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8fafc')),
                ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#475569')),
                ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#1e293b')),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e2e8f0')),
            ]))
            additional_info.append(pref_table)
        
        # Add all additional info to story
        for item in additional_info:
            story.append(item)
        
        story.append(Spacer(1, 0.3*inch))
        
        # Membership Benefits
        if membership_details.get('benefits_list'):
            story.append(Paragraph("Membership Benefits", heading_style))
            
            benefits_text = "<br/>".join([
                f"• {benefit}" for benefit in membership_details.get('benefits_list', [])
            ])
            
            benefits_para = Paragraph(benefits_text, normal_style)
            story.append(benefits_para)
            story.append(Spacer(1, 0.3*inch))
        
        # Important Note
        note_style = ParagraphStyle(
            'Note',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#475569'),
            spaceAfter=6,
            fontName='Helvetica-Oblique',
            leftIndent=20,
            rightIndent=20
        )
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph(
            "<b>Important:</b> This is a receipt for your membership application submission. "
            "Payment instructions will be sent separately after your application is reviewed and approved.",
            note_style
        ))
        
        # Footer
        story.append(Spacer(1, 0.4*inch))
        footer_style = ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#94a3b8'),
            alignment=TA_CENTER,
            fontName='Helvetica'
        )
        
        story.append(Paragraph(
            "India Chamber of Business and Commerce<br/>"
            f"© {datetime.now().year} India Chamber. All rights reserved.<br/>"
            f"Generated on {receipt_date}",
            footer_style
        ))
        
        # Build PDF
        doc.build(story)
        
        # Get PDF content
        pdf_content = buffer.getvalue()
        buffer.close()
        
        logger.info(f"Successfully generated membership receipt PDF for {membership_details.get('contact_name', 'Unknown')}")
        return pdf_content
        
    except Exception as e:
        logger.error(f"Error generating membership receipt PDF: {str(e)}", exc_info=True)
        raise
