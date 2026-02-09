from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.colors import HexColor
from io import BytesIO
from datetime import datetime
import re


def generate_pdf_report(text, ml_analysis, ai_report, metadata):
    """Generate a professional PDF report"""
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
    story = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=HexColor('#2c3e50'),
        spaceAfter=20,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontSize=12,
        textColor=HexColor('#7f8c8d'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Oblique'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=HexColor('#2980b9'),
        spaceAfter=10,
        spaceBefore=15,
        fontName='Helvetica-Bold'
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['BodyText'],
        fontSize=11,
        leading=16,
        spaceAfter=8,
        fontName='Helvetica'
    )
    
    classification_style = ParagraphStyle(
        'Classification',
        parent=styles['Normal'],
        fontSize=16,
        leading=20,
        spaceAfter=10,
        fontName='Helvetica-Bold'
    )
    
    # Header/Title
    story.append(Paragraph("🔍 TruthLens Analysis Report", title_style))
    
    # Timestamp
    timestamp = datetime.now().strftime("%B %d, %Y at %I:%M %p")
    story.append(Paragraph(f"Generated on {timestamp}", subtitle_style))
    
    story.append(Spacer(1, 0.3*inch))
    
    # Divider line
    story.append(Paragraph("_" * 80, body_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Original Content Section
    story.append(Paragraph("📝 Analyzed Content", heading_style))
    
    # Escape HTML characters and preserve the text
    safe_text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    story.append(Paragraph(f'<i>"{safe_text}"</i>', body_style))
    story.append(Spacer(1, 0.3*inch))
    
    # ML Classification Section
    result = ml_analysis.get('result', 'unknown').upper()
    confidence = ml_analysis.get('confidence', 0) * 100
    
    # Color code based on result
    if result == 'FAKE':
        result_color = HexColor('#e74c3c')  # Red
        risk_level = "⚠️ HIGH RISK"
    else:
        result_color = HexColor('#27ae60')  # Green
        risk_level = "✅ LOW RISK"
    
    story.append(Paragraph("🤖 Machine Learning Classification", heading_style))
    
    classification_text = f'<font color="{result_color.hexval()}"><b>{result}</b></font> (Confidence: {confidence:.1f}%)'
    story.append(Paragraph(classification_text, classification_style))
    story.append(Paragraph(f"<b>Risk Level:</b> {risk_level}", body_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Key Findings
    explanation = ml_analysis.get('explanation', [])
    if explanation:
        story.append(Paragraph("🔍 Key Findings", heading_style))
        for finding in explanation:
            clean_finding = str(finding).replace('**', '').replace('•', '-')
            if clean_finding.strip():
                story.append(Paragraph(f"• {clean_finding}", body_style))
        story.append(Spacer(1, 0.2*inch))
    
    # AI Report Section
    if ai_report.get('success'):
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("🧠 AI-Generated Detailed Analysis", heading_style))
        story.append(Spacer(1, 0.1*inch))
        
        report_text = ai_report.get('report', '')
        
        # Parse the AI report and format it nicely
        lines = report_text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                story.append(Spacer(1, 0.05*inch))
                continue
            
            # Check if it's a heading (starts with **)
            if line.startswith('**') and line.endswith('**'):
                clean_line = line.replace('**', '')
                story.append(Paragraph(f"<b>{clean_line}</b>", heading_style))
            # Check if it's a numbered section header (e.g., "1. EXECUTIVE SUMMARY")
            elif re.match(r'^\d+\.\s+[A-Z\s]+', line):
                story.append(Spacer(1, 0.1*inch))
                story.append(Paragraph(f"<b>{line}</b>", heading_style))
            # Regular content
            else:
                # Replace markdown bold with HTML bold
                formatted_line = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', line)
                story.append(Paragraph(formatted_line, body_style))
        
        story.append(Spacer(1, 0.2*inch))
        
        # Model info
        model_info = f"<i>Analysis powered by {ai_report.get('model', 'AI Model')} - {ai_report.get('cost', 'FREE')}</i>"
        story.append(Paragraph(model_info, body_style))
    
    # Metadata Section
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph("_" * 80, body_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("📊 Analysis Metadata", heading_style))
    story.append(Paragraph(f"<b>Text Length:</b> {metadata.get('text_length', 0)} characters", body_style))
    story.append(Paragraph(f"<b>Word Count:</b> {metadata.get('word_count', 0)} words", body_style))
    story.append(Paragraph(f"<b>AI Analysis:</b> {'Enabled ✅' if metadata.get('ai_enabled') else 'Disabled ❌'}", body_style))
    
    # Footer
    story.append(Spacer(1, 0.4*inch))
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=9,
        textColor=HexColor('#95a5a6'),
        alignment=TA_CENTER,
        fontName='Helvetica-Oblique'
    )
    story.append(Paragraph("TruthLens - AI-Powered Fake News Detection System", footer_style))
    story.append(Paragraph("⚠️ Always verify important information from multiple trusted sources", footer_style))
    
    # Build the PDF
    doc.build(story)
    buffer.seek(0)
    
    return buffer
