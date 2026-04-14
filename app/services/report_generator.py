import os
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak
)
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.piecharts import Pie
from reportlab.lib.enums import TA_CENTER, TA_LEFT


class ReportGenerator:
    """Generates forensic analysis PDF reports using ReportLab with advanced styling."""

    DARK_BG = colors.HexColor('#0A0A0A')      # Deep Black
    ACCENT = colors.HexColor('#FFFFFF')       # White
    HIGH_COLOR = colors.HexColor('#FFFFFF')   # Critical (White)
    MEDIUM_COLOR = colors.HexColor('#A1A1A1') # Elevated (Grey)
    LOW_COLOR = colors.HexColor('#444444')    # Standard (Dark Grey)
    TEXT_COLOR = colors.HexColor('#E5E5E5')   # Soft White
    LIGHT_BG = colors.HexColor('#111111')     # Surface Black
    BORDER_COLOR = colors.HexColor('#2A2A2A') # Border Grey

    def __init__(self, reports_folder: str):
        self.reports_folder = reports_folder

    def generate(self, case, messages) -> str:
        """
        Generate PDF for a case. Returns the filename.
        """
        filename = f'forensic_report_case_{case.id}_{datetime.utcnow().strftime("%Y%m%d_%H%M%S")}.pdf'
        filepath = os.path.join(self.reports_folder, filename)

        doc = SimpleDocTemplate(
            filepath,
            pagesize=A4,
            topMargin=1.5 * cm,
            bottomMargin=1.5 * cm,
            leftMargin=2 * cm,
            rightMargin=2 * cm,
        )

        styles = getSampleStyleSheet()
        story = []

        # ─── Styles ──────────────────────────────────────────────────────
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Title'],
            fontName='Helvetica-Bold',
            fontSize=24,
            textColor=self.DARK_BG,
            spaceAfter=10,
            alignment=TA_LEFT,
        )
        subtitle_style = ParagraphStyle(
            'SubTitle',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=11,
            textColor=self.ACCENT,
            spaceAfter=15,
            alignment=TA_LEFT,
        )
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=14,
            textColor=self.DARK_BG,
            spaceBefore=18,
            spaceAfter=8,
            borderPadding=4,
        )
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=9.5,
            textColor=self.TEXT_COLOR,
            spaceAfter=4,
            leading=13, # Line height
        )
        cell_style = ParagraphStyle(
            'CellText',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=8.5,
            textColor=self.TEXT_COLOR,
            leading=11,
            spaceBefore=2,
            spaceAfter=2,
        )
        small_style = ParagraphStyle(
            'Small',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.grey,
        )

        # ─── Header ──────────────────────────────────────────────────────
        header_data = [
            [Paragraph('<b>ChatLens AI</b> | Intelligence Hub', 
                       ParagraphStyle('header_logo', fontSize=18, textColor=self.ACCENT)), 
             Paragraph('FORENSIC INTELLIGENCE REPORT', 
                       ParagraphStyle('header_right', fontSize=12, textColor=self.DARK_BG, alignment=2))]
        ]
        header_table = Table(header_data, colWidths=[9*cm, 8*cm])
        header_table.setStyle(TableStyle([
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 10),
            ('LINEBELOW', (0,0), (-1,-1), 2, self.BORDER_COLOR),
        ]))
        story.append(header_table)
        story.append(Spacer(1, 0.5 * cm))

        story.append(Paragraph('CHAT MESSAGE SECURITY ASSESSMENT', title_style))
        story.append(Paragraph('CONFIDENTIAL & PROPRIETARY ANALYSIS', subtitle_style))
        
        # ─── Risk Banner (Hero style for PDF) ───────────────────────────────────
        story.append(Spacer(1, 0.4 * cm))
        risk_color = self.HIGH_COLOR if case.risk_level == 'high' else \
                     self.MEDIUM_COLOR if case.risk_level == 'medium' else self.LOW_COLOR

        banner_data = [
            ['SECURITY RISK RATING:', case.risk_level.upper()]
        ]
        risk_banner = Table(banner_data, colWidths=[9*cm, 8*cm])
        risk_banner.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), self.DARK_BG),
            ('TEXTCOLOR', (0, 0), (0, 0), self.LIGHT_BG),
            ('FONTNAME', (0, 0), (0, 0), 'Helvetica'),
            ('ALIGN', (0, 0), (0, 0), 'RIGHT'),
            ('BACKGROUND', (1, 0), (1, 0), risk_color),
            ('TEXTCOLOR', (1, 0), (1, 0), colors.white),
            ('FONTNAME', (1, 0), (1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 14),
            ('PADDING', (0, 0), (-1, -1), 12),
        ]))
        story.append(risk_banner)
        story.append(Spacer(1, 0.5 * cm))

        # ─── Case Info ───────────────────────────────────────────────────
        story.append(Paragraph('CASE METADATA', heading_style))

        case_data = [
            ['Reference ID', f'CASE-{case.id:05d}', 'Generated On', datetime.utcnow().strftime('%b %d, %Y - %H:%M UTC')],
            ['Origin File', (case.original_filename or 'Unknown')[:30], 'Uploaded', case.upload_time.strftime('%b %d, %Y - %H:%M UTC') if case.upload_time else 'N/A'],
            ['Platform', case.platform.upper(), 'Volume', f"{case.message_count} total nodes"],
            ['Risk Score', f'{case.risk_score:.1f}/100', 'Anomalies', f"{case.flagged_count} flagged vectors"],
        ]

        case_table = Table(case_data, colWidths=[3.5 * cm, 5 * cm, 3.5 * cm, 5 * cm])
        case_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), self.LIGHT_BG),
            ('BACKGROUND', (2, 0), (2, -1), self.LIGHT_BG),
            ('TEXTCOLOR', (0, 0), (-1, -1), self.TEXT_COLOR),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, self.BORDER_COLOR),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        story.append(case_table)

        # ─── Threats Detected ────────────────────────────────────────────
        story.append(Spacer(1, 0.4 * cm))
        story.append(Paragraph('THREATS DETECTED', heading_style))

        flagged_messages = [m for m in messages if m.flagged]
        threat_counts = {}
        for m in flagged_messages:
            for tt in m.threat_types:
                threat_counts[tt] = threat_counts.get(tt, 0) + 1

        if threat_counts:
            # We construct a table containing both the metrics table AND a pie chart side-by-side
            threat_data = [['Threat Category', 'Count', 'Severity']]
            severity_map = {
                'otp_fishing': 'HIGH',
                'financial_scam': 'HIGH',
                'identity_theft': 'HIGH',
                'explicit_threats': 'HIGH',
                'impersonation': 'HIGH',
                'phishing_url': 'HIGH',
                'coercive': 'MEDIUM',
                'urgency_pressure': 'MEDIUM',
                'hinglish_tanglish': 'LOW',
            }
            
            pie_data = []
            pie_labels = []

            for threat, count in sorted(threat_counts.items(), key=lambda x: -x[1]):
                sev = severity_map.get(threat, 'MEDIUM')
                display_name = threat.replace('_', ' ').title()
                threat_data.append([display_name, str(count), sev])
                pie_data.append(count)
                pie_labels.append(display_name)

            t = Table(threat_data, colWidths=[5 * cm, 2 * cm, 2.5 * cm])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), self.DARK_BG),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 0.5, self.BORDER_COLOR),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, self.LIGHT_BG]),
                ('PADDING', (0, 0), (-1, -1), 6),
            ]))

            # Chart
            d = Drawing(width=200, height=140)
            pc = Pie()
            pc.x = 20
            pc.y = 10
            pc.width = 120
            pc.height = 120
            pc.data = pie_data
            pc.labels = pie_labels
            pc.simpleLabels = 0 
            pc.sideLabels = 1
            pc.slices.strokeWidth = 0.5
            d.add(pc)

            # Wrapper table to put table and chart side by side
            layout_table = Table([[t, d]], colWidths=[10 * cm, 7 * cm])
            layout_table.setStyle(TableStyle([
                ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ('PADDING', (0,0), (-1,-1), 0),
            ]))
            story.append(layout_table)
        else:
            story.append(Paragraph('No significant threats detected.', body_style))

        story.append(Spacer(1, 0.4 * cm))

        # ─── Evidence ────────────────────────────────────────────────────
        story.append(Paragraph('FLAGGED EVIDENCE LOG', heading_style))

        if flagged_messages:
            ev_data = [['#', 'Sender', 'Extracted Content', 'Risk']]
            for idx, m in enumerate(flagged_messages[:30], 1):  # cap at 30 evidence
                ts = m.timestamp.strftime('%m/%d %H:%M') if m.timestamp else 'N/A'
                
                # Use Paragraph to natively word-wrap the entire message content
                wrapped_content = Paragraph(
                    f"<b>[{ts}]</b>: {m.content}", 
                    cell_style
                )
                
                ev_data.append([
                    str(idx),
                    (m.sender or 'Unknown')[:20],
                    wrapped_content,
                    m.risk_level.upper()
                ])

            ev_table = Table(ev_data, colWidths=[1*cm, 3*cm, 10.5*cm, 2.5*cm])
            ev_style = TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), self.DARK_BG),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 8.5),
                ('GRID', (0, 0), (-1, -1), 0.5, self.BORDER_COLOR),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, self.LIGHT_BG]),
                ('PADDING', (0, 0), (-1, -1), 5),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ])
            # Color risk cells
            for i, m in enumerate(flagged_messages[:30], 1):
                if m.risk_level == 'high':
                    ev_style.add('TEXTCOLOR', (3, i), (3, i), self.HIGH_COLOR)
                    ev_style.add('FONTNAME', (3, i), (3, i), 'Helvetica-Bold')
                elif m.risk_level == 'medium':
                    ev_style.add('TEXTCOLOR', (3, i), (3, i), self.MEDIUM_COLOR)
            ev_table.setStyle(ev_style)
            story.append(ev_table)
            
            if len(flagged_messages) > 30:
                story.append(Spacer(1, 0.2*cm))
                story.append(Paragraph(f'<i>* Output truncated. {len(flagged_messages) - 30} additional flagged messages hidden.</i>', small_style))
        else:
            story.append(Paragraph('No flagged messages found.', body_style))

        story.append(PageBreak())

        # ─── Executive Summary ──────────────────────────────────────────
        story.append(Paragraph('EXECUTIVE INTELLIGENCE SUMMARY', heading_style))

        if case.risk_level == 'high':
            conclusion = (
                f'The ChatLens AI Forensic Engine has classified this data extract with a <b>HIGH RISK</b> rating. '
                f'Our AI confidence metrics calculated an aggregate threat score of <b>{case.risk_score:.1f}/100</b>.<br/><br/>'
                f'The communication trace exhibits overt indications of hostile engineering, predominantly categorized under '
                f'<b>{", ".join(list(threat_counts.keys())[:3])}</b> vectors. Based on behavioral tracking, the intent appears inherently malicious.'
            )
        elif case.risk_level == 'medium':
            conclusion = (
                f'The ChatLens AI Forensic Engine has classified this data extract with a <b>MEDIUM RISK</b> rating. '
                f'Our AI confidence metrics calculated an aggregate threat score of <b>{case.risk_score:.1f}/100</b>.<br/><br/>'
                f'Elements of coercion or unverified identity claims were surfaced in the trace. Caution is firmly advised as these profiles often escalate into financial or identity exploitation.'
            )
        else:
            conclusion = (
                f'The ChatLens AI Forensic Engine has classified this data extract with a <b>LOW RISK</b> rating. '
                f'Our algorithms mapped a score of <b>{case.risk_score:.1f}/100</b>, remaining below systemic threshold limits. Unambiguous vectors associated with social engineering were not broadly detected.'
            )

        story.append(Paragraph(conclusion, body_style))
        story.append(Spacer(1, 0.4 * cm))

        # Actionable Mitigations Table
        story.append(Paragraph('<b>Actionable Mitigations</b>', body_style))
        recs = [
            ['1', 'Halt communication immediately and invoke a Zero-Trust stance relating to internal credentials.'],
            ['2', 'Refrain from traversing any hyperlinks. Submit raw URLs to SOC infrastructure for detonation analysis.'],
            ['3', 'If financial parameters were breached, invoke emergency stop protocols with localized banking platforms.'],
            ['4', 'Preserve original export data cryptographically. Do not delete source application records prior to law enforcement filing.']
        ]

        rec_table = Table(recs, colWidths=[1*cm, 16*cm])
        rec_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), self.DARK_BG),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.white),
            ('ALIGN', (0, 0), (0, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('LINEBELOW', (0, 0), (-1, -2), 0.5, self.BORDER_COLOR),
        ]))
        story.append(Spacer(1, 0.2*cm))
        story.append(rec_table)

        story.append(Spacer(1, 1 * cm))
        story.append(HRFlowable(color=self.BORDER_COLOR, thickness=1, width='100%'))
        story.append(Spacer(1, 0.3 * cm))
        
        footer_style = ParagraphStyle('Footer', parent=styles['Normal'], fontSize=7.5, textColor=colors.grey, alignment=1)
        story.append(Paragraph(
            'Report generated dynamically by <b>ChatLens AI</b> intelligence pipelines.<br/>'
            'For official law enforcement investigations, mandate preservation of original encrypted artifacts.',
            footer_style
        ))

        doc.build(story)
        return filename, os.path.getsize(filepath)

    def generate_image_report(self, case, metadata, tampering, reverse_search) -> str:
        """
        Generate PDF for an image forensic case. Returns the filename.
        """
        import json
        filename = f'image_forensic_report_{case.id}_{datetime.utcnow().strftime("%Y%m%d_%H%M%S")}.pdf'
        filepath = os.path.join(self.reports_folder, filename)

        doc = SimpleDocTemplate(
            filepath, pagesize=A4, topMargin=1.5*cm, bottomMargin=1.5*cm, leftMargin=2*cm, rightMargin=2*cm
        )
        styles = getSampleStyleSheet()
        story = []

        title_style = ParagraphStyle('CustomTitle', parent=styles['Title'], fontName='Helvetica-Bold', fontSize=20, textColor=self.DARK_BG, alignment=TA_LEFT)
        subtitle_style = ParagraphStyle('SubTitle', parent=styles['Normal'], fontName='Helvetica', fontSize=10, textColor=self.ACCENT, spaceAfter=15, alignment=TA_LEFT)
        heading_style = ParagraphStyle('Heading', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=12, textColor=self.DARK_BG, spaceBefore=15, spaceAfter=8)
        body_style = ParagraphStyle('Body', parent=styles['Normal'], fontName='Helvetica', fontSize=9, textColor=self.TEXT_COLOR, spaceAfter=4)
        mono_style = ParagraphStyle('Mono', parent=styles['Normal'], fontName='Courier', fontSize=7.5, textColor=self.DARK_BG)

        story.append(Paragraph('IMAGE FORENSIC ANALYSIS REPORT', title_style))
        story.append(Paragraph('TECHNICAL INTEGRITY & METADATA EXIF REPORT', subtitle_style))
        story.append(HRFlowable(color=self.ACCENT, thickness=2, width='100%', spaceAfter=10))

        risk_color = self.HIGH_COLOR if case.risk_level == 'high' else self.MEDIUM_COLOR if case.risk_level == 'medium' else self.LOW_COLOR

        data = [
            ['Case ID', f'IMG-{case.id:05d}', 'Risk Score', f'{case.risk_score}/100'],
            ['Original File', case.original_filename, 'Risk Level', case.risk_level.upper()],
            ['Date Uploaded', case.upload_time.strftime('%Y-%m-%d %H:%M'), 'Status', case.status.upper()]
        ]
        t = Table(data, colWidths=[3*cm, 6*cm, 3*cm, 5*cm])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (0,-1), self.LIGHT_BG),
            ('BACKGROUND', (2,0), (2,-1), self.LIGHT_BG),
            ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,-1), 8),
            ('GRID', (0,0), (-1,-1), 0.5, self.BORDER_COLOR),
            ('TEXTCOLOR', (3,1), (3,1), risk_color)
        ]))
        story.append(t)
        story.append(Spacer(1, 0.5*cm))

        # Forensic Findings Section
        story.append(Paragraph('FORENSIC ASSESMENT FINDINGS', heading_style))
        findings = tampering.get('findings', [])
        if findings:
            for flag in findings:
                story.append(Paragraph(f"• {flag}", body_style))
        else:
            story.append(Paragraph("No significant forensic anomalies detected in file structure.", body_style))

        # Metadata Section
        story.append(Paragraph('EXTRACTED EXIF METADATA', heading_style))
        if metadata:
            meta_data = [['Tag', 'Value']]
            for k, v in list(metadata.items())[:40]: # Show more tags in PDF
                meta_data.append([k, Paragraph(str(v), mono_style)])
            mtb = Table(meta_data, colWidths=[5*cm, 12*cm])
            mtb.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), self.DARK_BG),
                ('TEXTCOLOR', (0,0), (-1,0), colors.white),
                ('FONTSIZE', (0,0), (-1,-1), 7.5),
                ('GRID', (0,0), (-1,-1), 0.5, self.BORDER_COLOR),
                ('VALIGN', (0,0), (-1,-1), 'TOP')
            ]))
            story.append(mtb)
        else:
            story.append(Paragraph("No embedded EXIF metadata found. Indicators of intentional stripping detected.", body_style))

        story.append(Paragraph('RECOMMENDATIONS', heading_style))
        story.append(Paragraph("1. Verify the image source origin and transmission chain.", body_style))
        story.append(Paragraph("2. Analyze JPEG compression artifacts if tampering software was detected.", body_style))
        story.append(Paragraph("3. Cross-reference available timestamps with event logs.", body_style))

        doc.build(story)
        return filename, os.path.getsize(filepath)
