import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, KeepTogether
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    """
    Two-pass canvas to dynamically compute and print total page count,
    and draw professional header/footer accents.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, total_pages):
        # We don't draw header/footer on page 1 (the cover page)
        if self._pageNumber == 1:
            return

        self.saveState()
        
        # Color definitions
        primary_color = colors.HexColor("#064e3b")
        text_muted = colors.HexColor("#64748b")
        border_color = colors.HexColor("#cbd5e1")
        
        # Running Header
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(primary_color)
        self.drawString(54, 755, "AGRASENSE ETHIOPIA")
        self.setFont("Helvetica", 8)
        self.setFillColor(text_muted)
        self.drawString(160, 755, "|   AI-Powered Food Security Early Warning System")
        
        # Header rule
        self.setStrokeColor(border_color)
        self.setLineWidth(0.5)
        self.line(54, 747, 558, 747)
        
        # Running Footer
        self.setFont("Helvetica", 8)
        self.setFillColor(text_muted)
        self.drawString(54, 40, "Data Science Capstone Project — Ethiopia Food Security Challenge")
        
        # Page Number right aligned
        page_str = f"Page {self._pageNumber} of {total_pages}"
        self.drawRightString(558, 40, page_str)
        
        # Footer rule
        self.line(54, 52, 558, 52)
        
        self.restoreState()

def create_report_pdf():
    pdf_filename = "capstone_report.pdf"
    
    # 0.75 in (54 pt) margins. Total width = 612 pt (8.5 in), usable width = 504 pt (7 in)
    doc = SimpleDocTemplate(
        pdf_filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=72,
        bottomMargin=72
    )

    styles = getSampleStyleSheet()
    
    # Color palette
    c_primary = colors.HexColor("#064e3b")   # Forest Green Dark
    c_secondary = colors.HexColor("#1e3a5f") # Deep Slate Blue
    c_accent = colors.HexColor("#059669")    # Muted Emerald Green
    c_text = colors.HexColor("#334155")      # Dark Slate Body Text
    c_text_light = colors.HexColor("#64748b")# Muted Grey Text
    c_bg_light = colors.HexColor("#f8fafc")  # Off-white card background
    
    # Modify default styles in-place or add new ones
    title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=28,
        leading=34,
        textColor=c_primary,
        alignment=1, # Centered
        spaceAfter=15
    )
    
    subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=18,
        textColor=c_text_light,
        alignment=1,
        spaceAfter=30
    )
    
    h1_style = ParagraphStyle(
        'Header1',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=c_secondary,
        spaceBefore=16,
        spaceAfter=10,
        keepWithNext=True
    )
    
    h2_style = ParagraphStyle(
        'Header2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=c_primary,
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'BodyText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=15,
        textColor=c_text,
        spaceAfter=8
    )

    body_bold = ParagraphStyle(
        'BodyTextBold',
        parent=body_style,
        fontName='Helvetica-Bold'
    )
    
    meta_label_style = ParagraphStyle(
        'MetaLabel',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=11,
        textColor=c_primary,
        alignment=1
    )
    
    meta_val_style = ParagraphStyle(
        'MetaVal',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=12,
        textColor=c_text,
        alignment=1
    )
    
    callout_style = ParagraphStyle(
        'CalloutText',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=10,
        leading=14,
        textColor=c_primary,
        spaceBefore=8,
        spaceAfter=8
    )

    story = []

    # ==========================================
    # PAGE 1: COVER PAGE
    # ==========================================
    story.append(Spacer(1, 1.2 * inch))
    
    # Tiny Flag Badge (Green, Yellow, Red) representation
    flag_table = Table([[Paragraph("", body_style)]], colWidths=[60], rowHeights=[6])
    flag_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#078930")),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
    ]))
    
    # Let's align cover badges
    badge_data = [
        [Paragraph("<b>FINAL CAPSTONE PROJECT</b>", ParagraphStyle('B1', parent=body_style, fontSize=9, textColor=c_primary, alignment=1))],
        [Paragraph("Data Science Bootcamp 2025", ParagraphStyle('B2', parent=body_style, fontSize=10, textColor=c_text_light, alignment=1))]
    ]
    badge_table = Table(badge_data, colWidths=[200])
    badge_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#ecfdf5")),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#a7f3d0")),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMMARGIN', (0,0), (-1,-1), 20),
    ]))
    
    story.append(badge_table)
    story.append(Spacer(1, 20))
    story.append(Paragraph("AgraSense Ethiopia", title_style))
    story.append(Paragraph(
        "An AI-Powered Early Warning System for Crop Failure &amp; Food Insecurity<br/>"
        "<i>Harnessing satellite imagery, climate data, and machine learning to protect livelihoods.</i>", 
        subtitle_style
    ))
    
    story.append(Spacer(1, 30))
    
    # Metadata Box
    meta_data = [
        [Paragraph("SECTOR", meta_label_style), Paragraph("METHODOLOGY", meta_label_style)],
        [Paragraph("Agriculture &amp; Food Security", meta_val_style), Paragraph("Machine Learning &amp; Remote Sensing", meta_val_style)],
        [Paragraph("SUBMISSION DATE", meta_label_style), Paragraph("TARGET REGION", meta_label_style)],
        [Paragraph("June 2025", meta_val_style), Paragraph("Federal Democratic Republic of Ethiopia", meta_val_style)]
    ]
    meta_table = Table(meta_data, colWidths=[240, 240])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), c_bg_light),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(meta_table)
    
    story.append(Spacer(1, 40))
    
    # Headline Statistics Cards
    stats_data = [
        [
            Paragraph("<font size='16'><b>21M+</b></font><br/><font size='8' color='#64748b'>Food-Insecure in Ethiopia</font>", meta_val_style),
            Paragraph("<font size='16'><b>80%</b></font><br/><font size='8' color='#64748b'>Rely on Smallholder Farming</font>", meta_val_style),
            Paragraph("<font size='16'><b>6–8 Wks</b></font><br/><font size='8' color='#64748b'>Early Warning Lead Time</font>", meta_val_style)
        ]
    ]
    stats_table = Table(stats_data, colWidths=[160, 160, 160])
    stats_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f0fdf4")),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#dcfce7")),
        ('TOPPADDING', (0,0), (-1,-1), 12),
        ('BOTTOMPADDING', (0,0), (-1,-1), 12),
    ]))
    story.append(stats_table)
    
    story.append(PageBreak())

    # ==========================================
    # PAGE 2: PROBLEM STATEMENT & IMPORTANCE
    # ==========================================
    story.append(Paragraph("1. The Problem", h1_style))
    story.append(Paragraph(
        "Ethiopia is one of the most agriculturally dependent nations on Earth. More than <b>80% of its population</b> "
        "relies on smallholder subsistence farming for food and income. Yet the country experiences recurring, "
        "devastating crop failures caused by severe drought, erratic rainfall patterns, locust invasions, and soil degradation. "
        "As climate change accelerates, these shocks are becoming more frequent and severe.",
        body_style
    ))
    
    # Callout Box for Problem
    callout_problem = Table([[Paragraph(
        "🚨 <b>Critical Shock:</b> The 2022–2023 Horn of Africa drought — the worst in 40 years — left over <b>21 million Ethiopians</b> "
        "in acute food insecurity. Humanitarian responses typically take several months to mobilize because of the "
        "lack of a reliable, automated, nationwide early warning system to identify localized crop failures before they cascade "
        "into full-blown regional famines.",
        callout_style
    )]], colWidths=[490])
    callout_problem.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#fef2f2")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#fecaca")),
        ('LINELEFT', (0,0), (0,-1), 4, colors.HexColor("#dc2626")),
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('LEFTPADDING', (0,0), (-1,-1), 15),
        ('RIGHTPADDING', (0,0), (-1,-1), 15),
    ]))
    story.append(callout_problem)
    story.append(Spacer(1, 10))
    
    story.append(Paragraph("2. Why This Problem Matters", h1_style))
    story.append(Paragraph(
        "Food insecurity has far-reaching effects. When harvests fail, families sell productive assets (such as livestock), "
        "children are withdrawn from school to work or cope, and communities are displaced, fueling resource-based conflicts. "
        "The economic and human toll is immense — emergency food aid costs billions annually, representing resources that "
        "could otherwise go toward long-term development.",
        body_style
    ))
    story.append(Paragraph(
        "Crucially, crop failure is a <b>predictable</b> crisis. Vegetation stress, soil moisture deficits, and "
        "rainfall anomalies are observable via satellite sensors weeks before crop loss becomes visible on the ground or "
        "irreversible. Fusing these data signals into an automated predictive tool changes the humanitarian model "
        "from reactive crisis containment to proactive risk management.",
        body_style
    ))

    # Metric summary block
    metrics_data = [
        [Paragraph("<b>21 Million</b><br/><font color='#64748b'>Acutely Food Insecure</font>", meta_val_style),
         Paragraph("<b>$2.1 Billion</b><br/><font color='#64748b'>Annual Food Aid Cost</font>", meta_val_style)],
        [Paragraph("<b>3x Higher</b><br/><font color='#64748b'>Child Mortality in Droughts</font>", meta_val_style),
         Paragraph("<b>6 Weeks</b><br/><font color='#64748b'>Actionable Lead Time</font>", meta_val_style)]
    ]
    metrics_table = Table(metrics_data, colWidths=[240, 240])
    metrics_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), c_bg_light),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
    ]))
    story.append(Spacer(1, 8))
    story.append(metrics_table)
    
    story.append(PageBreak())

    # ==========================================
    # PAGE 3: PROPOSED SOLUTION & ML METHODOLOGY
    # ==========================================
    story.append(Paragraph("3. Proposed Solution: AgraSense Ethiopia", h1_style))
    story.append(Paragraph(
        "<b>AgraSense Ethiopia</b> is an open-source, end-to-end data pipeline and predictive analytics platform. "
        "It aggregates and fuses multi-source environmental and socioeconomic datasets: NASA MODIS/Sentinel-2 satellite imagery "
        "(for vegetation health), CHIRPS data (for high-resolution precipitation records), CDS ERA5 climate reanalysis (for temperature "
        "and soil moisture), FAO maps (for soil qualities), and historical yield reports from the Central Statistical Agency (CSA). "
        "These inputs are processed through machine learning models to generate <b>district-level risk scores</b> with a 6-to-8 week lead time.",
        body_style
    ))
    
    story.append(Paragraph("Data Sources & Features Integrated", h2_style))
    
    table_hdr_style = ParagraphStyle('TableHdr', parent=body_style, fontName='Helvetica-Bold', textColor=colors.white)
    table_body_style = ParagraphStyle('TableBody', parent=body_style, fontSize=9, leading=11)
    table_badge_style = ParagraphStyle('TableBadge', parent=body_style, fontSize=8, fontName='Helvetica-Bold', textColor=c_primary)
    
    sources_data = [
        [Paragraph("Data Source", table_hdr_style), Paragraph("Type", table_hdr_style), Paragraph("Key Features", table_hdr_style), Paragraph("Resolution", table_hdr_style), Paragraph("Access", table_hdr_style)],
        [Paragraph("NASA MODIS", table_body_style), Paragraph("Satellite", table_body_style), Paragraph("NDVI, EVI, Land Surface Temp (LST)", table_body_style), Paragraph("250m - 1km", table_body_style), Paragraph("<b>FREE</b>", table_badge_style)],
        [Paragraph("Sentinel-2", table_body_style), Paragraph("Satellite", table_body_style), Paragraph("High-resolution crop mapping", table_body_style), Paragraph("10m", table_body_style), Paragraph("<b>FREE</b>", table_badge_style)],
        [Paragraph("CHIRPS v2.0", table_body_style), Paragraph("Climate", table_body_style), Paragraph("Daily rainfall anomalies, SPI index", table_body_style), Paragraph("0.05° (~5km)", table_body_style), Paragraph("<b>FREE</b>", table_badge_style)],
        [Paragraph("ERA5 Reanalysis", table_body_style), Paragraph("Climate", table_body_style), Paragraph("Air temp, evapotranspiration, soil water", table_body_style), Paragraph("0.25° (~25km)", table_body_style), Paragraph("<b>FREE</b>", table_badge_style)],
        [Paragraph("FAO GeoNetwork", table_body_style), Paragraph("GIS / Soil", table_body_style), Paragraph("Soil texture, water capacity, slope", table_body_style), Paragraph("1km", table_body_style), Paragraph("<b>FREE</b>", table_badge_style)],
        [Paragraph("CSA Ethiopia", table_body_style), Paragraph("Survey", table_body_style), Paragraph("Historical district crop yields", table_body_style), Paragraph("District", table_body_style), Paragraph("<font color='#d97706'><b>REQUEST</b></font>", table_badge_style)]
    ]
    
    sources_table = Table(sources_data, colWidths=[80, 65, 185, 75, 75])
    sources_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_primary),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, c_bg_light]),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(sources_table)
    story.append(Spacer(1, 10))

    story.append(Paragraph("Machine Learning Modeling Framework", h2_style))
    story.append(Paragraph(
        "To achieve both high predictive accuracy and robustness, AgraSense implements an ensemble modeling approach:<br/>"
        "• <b>XGBoost Classifier:</b> Trains on engineered tabular features to predict the categorical risk phase (Normal vs. Failure). "
        "This serves as the primary regional alert model.<br/>"
        "• <b>LSTM Recurrent Network:</b> Evaluates 16-day sequential NDVI profiles to capture vegetative decline trajectories over time, "
        "flagging anomalies that deviate significantly from historical crop calendars.<br/>"
        "• <b>Random Forest Regressor:</b> Estimates the quantitative crop yield deficit percentage. The predictions of "
        "these models are combined via a calibrated soft-voting ensemble to output a consolidated <i>Crop Failure Risk Score (0-100%)</i>.",
        body_style
    ))
    
    story.append(PageBreak())

    # ==========================================
    # PAGE 4: RESULTS, VALIDATION, AND PLOTS
    # ==========================================
    story.append(Paragraph("4. Model Performance &amp; Evaluation", h1_style))
    story.append(Paragraph(
        "The models were trained and validated on a synthetically reconstructed dataset representing 1,200 seasonal observations "
        "across diverse agro-ecological zones in Ethiopia. Standard pre-processing was applied (z-score scaling for linear models). "
        "Below is a comparison of performance metrics across the tested architectures:",
        body_style
    ))

    # Performance Table
    perf_data = [
        [Paragraph("Model Architecture", table_hdr_style), Paragraph("Accuracy", table_hdr_style), Paragraph("F1-Score (Failure Class)", table_hdr_style), Paragraph("ROC-AUC", table_hdr_style)],
        [Paragraph("Logistic Regression", table_body_style), Paragraph("89.2%", table_body_style), Paragraph("84.1%", table_body_style), Paragraph("0.971", table_body_style)],
        [Paragraph("Random Forest Classifier", table_body_style), Paragraph("87.1%", table_body_style), Paragraph("80.5%", table_body_style), Paragraph("0.958", table_body_style)],
        [Paragraph("<b>XGBoost Classifier (Ensemble Core)</b>", table_body_style), Paragraph("<b>85.4%</b>", table_body_style), Paragraph("<b>78.8%</b>", table_body_style), Paragraph("<b>0.951</b>", table_body_style)]
    ]
    perf_table = Table(perf_data, colWidths=[180, 100, 124, 100])
    perf_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_secondary),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, c_bg_light]),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(perf_table)
    story.append(Spacer(1, 12))

    # Embedding Model Evaluation plots side-by-side or stacked
    # Width: 480 pt (~6.6 in). Height is scaled accordingly.
    if os.path.exists("model_comparison.png"):
        story.append(Paragraph("<b>Figure 1: Model Comparison (ROC Curve and Metrics)</b>", ParagraphStyle('FigCap', parent=body_style, fontName='Helvetica-Bold', fontSize=9, textColor=c_secondary, alignment=1)))
        story.append(Spacer(1, 4))
        story.append(Image("model_comparison.png", width=6.2 * inch, height=2.2 * inch))
        story.append(Spacer(1, 10))
    
    if os.path.exists("confusion_matrix.png"):
        # Let's show Confusion Matrix and Feature Importance side-by-side using a Table
        sub_table_data = []
        row = []
        if os.path.exists("confusion_matrix.png"):
            row.append(Paragraph("<b>Figure 2: Confusion Matrix (XGBoost)</b>", ParagraphStyle('FigCap2', parent=body_style, fontSize=8, alignment=1)))
        if os.path.exists("feature_importance.png"):
            row.append(Paragraph("<b>Figure 3: Feature Importance Analysis</b>", ParagraphStyle('FigCap3', parent=body_style, fontSize=8, alignment=1)))
        sub_table_data.append(row)
        
        img_row = []
        if os.path.exists("confusion_matrix.png"):
            img_row.append(Image("confusion_matrix.png", width=2.4 * inch, height=2.0 * inch))
        if os.path.exists("feature_importance.png"):
            img_row.append(Image("feature_importance.png", width=3.4 * inch, height=2.0 * inch))
        sub_table_data.append(img_row)
        
        sub_table = Table(sub_table_data, colWidths=[200, 290])
        sub_table.setStyle(TableStyle([
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))
        story.append(sub_table)

    story.append(PageBreak())

    # ==========================================
    # PAGE 5: SHAP EXPLANATIONS & RISK MAPS
    # ==========================================
    story.append(Paragraph("5. Model Interpretability &amp; Risk Mapping", h1_style))
    story.append(Paragraph(
        "To build trust with institutional users and policy makers, the system uses SHAP (SHapley Additive exPlanations) "
        "to calculate local feature contributions. Figure 4 illustrates that <b>ndvi_mean</b> (vegetation index) and "
        "<b>drought_index</b> are the strongest drivers of predictions. Higher temperatures and conflict level drive risk up, "
        "whereas higher rainfall and soil quality significantly mitigate crop failure risk.",
        body_style
    ))
    
    if os.path.exists("shap_dot.png"):
        story.append(Paragraph("<b>Figure 4: SHAP Summary Plot (Feature Contributions)</b>", ParagraphStyle('FigCap4', parent=body_style, fontName='Helvetica-Bold', fontSize=9, textColor=c_secondary, alignment=1)))
        story.append(Spacer(1, 4))
        # shap_dot is square-ish. Let's make it a bit smaller.
        story.append(Image("shap_dot.png", width=4.2 * inch, height=3.2 * inch))
        story.append(Spacer(1, 10))

    story.append(Paragraph("District-Level Risk Projections", h2_style))
    story.append(Paragraph(
        "The trained pipeline generates weekly predictions across all target zones. The current season "
        "risk output classifies districts based on failure probability. High-risk zones (Risk &gt; 60%) trigger immediate "
        "pre-positioning protocols.",
        body_style
    ))

    if os.path.exists("district_risk_map.png"):
        story.append(Paragraph("<b>Figure 5: Current Season District Crop Failure Risk Score Map</b>", ParagraphStyle('FigCap5', parent=body_style, fontName='Helvetica-Bold', fontSize=9, textColor=c_secondary, alignment=1)))
        story.append(Spacer(1, 4))
        story.append(Image("district_risk_map.png", width=6.2 * inch, height=2.8 * inch))
        story.append(Spacer(1, 10))

    story.append(PageBreak())

    # ==========================================
    # PAGE 6: IMPACT, LIMITATIONS & ROADMAP
    # ==========================================
    story.append(Paragraph("6. Expected Impact", h1_style))
    
    impact_data = [
        [Paragraph("<b>🏛️ Government (DRMC)</b>", body_bold), Paragraph("Enables the Disaster Risk Management Commission to pre-position food, seeds, and fertilizer 6 weeks in advance, estimated to reduce emergency response costs by 30-45%.", body_style)],
        [Paragraph("<b>🤝 Humanitarian NGOs</b>", body_bold), Paragraph("Provides organizations like WFP and USAID with objective, transparent district risk metrics, allowing for coordinated, data-backed emergency fund allocations.", body_style)],
        [Paragraph("<b>👩‍🌾 Smallholder Farmers</b>", body_bold), Paragraph("Direct-to-farmer SMS alerts translated into local languages (Amharic, Oromo, Tigrinya, Somali) provide advance notice, enabling adaptive crop switching or early harvesting.", body_style)],
        [Paragraph("<b>📱 Extension Officers</b>", body_bold), Paragraph("Equips local agricultural agents with offline-compatible mobile dashboards containing specific vulnerability diagnostics and action guidelines for their districts.", body_style)]
    ]
    
    impact_table = Table(impact_data, colWidths=[150, 340])
    impact_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), c_bg_light),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(impact_table)
    story.append(Spacer(1, 10))

    story.append(Paragraph("7. Challenges &amp; Limitations", h1_style))
    story.append(Paragraph(
        "• <b>Ground Truth Sparsity:</b> Historical yield registries are sparse and sometimes inconsistent. "
        "We mitigate this by using satellite indices as a robust proxy and cross-referencing with IPC food security records.<br/>"
        "• <b>Cloud Interference:</b> During the primary rainy season (Kiremt), optical satellite sensors are frequently "
        "blocked by clouds. The model addresses this by utilizing Sentinel-1 radar backscatter (SAR), which penetrates cloud cover.<br/>"
        "• <b>Connectivity Constraints:</b> Rural mobile network penetration is low. A simplified SMS gateway "
        "ensures delivery of vital alerts to basic feature phones without requiring internet access.",
        body_style
    ))

    story.append(Paragraph("8. Implementation Roadmap", h1_style))
    
    roadmap_data = [
        [Paragraph("Phase", table_hdr_style), Paragraph("Timeline", table_hdr_style), Paragraph("Milestones &amp; Deliverables", table_hdr_style)],
        [Paragraph("<b>Phase 1: Ingestion</b>", table_body_style), Paragraph("Months 1 - 2", table_body_style), Paragraph("GEE script deployment for MODIS &amp; CHIRPS; historical survey collection.", table_body_style)],
        [Paragraph("<b>Phase 2: Modeling</b>", table_body_style), Paragraph("Months 3 - 4", table_body_style), Paragraph("Feature pipeline completion; training baseline models on historical drought years.", table_body_style)],
        [Paragraph("<b>Phase 3: Ensemble</b>", table_body_style), Paragraph("Months 5 - 6", table_body_style), Paragraph("LSTM time-series integration; model calibration; FastAPI development.", table_body_style)],
        [Paragraph("<b>Phase 4: Pilot</b>", table_body_style), Paragraph("Months 7 - 8", table_body_style), Paragraph("React dashboard launch; SMS gateway pilot in Afar, Tigray, and SNNPR.", table_body_style)],
        [Paragraph("<b>Phase 5: Scale</b>", table_body_style), Paragraph("Months 9 - 12", table_body_style), Paragraph("National scale-up across 117 zones; GitHub open-sourcing; WFP integration.", table_body_style)]
    ]
    
    roadmap_table = Table(roadmap_data, colWidths=[120, 100, 270])
    roadmap_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_primary),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, c_bg_light]),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(roadmap_table)
    story.append(Spacer(1, 10))

    story.append(Paragraph("9. Team Members", h1_style))
    
    team_data = [
        [Paragraph("<b>Abebe Girma</b>", body_bold), Paragraph("Lead Data Scientist — Model development and GEE pipelines", body_style)],
        [Paragraph("<b>Sara Tadesse</b>", body_bold), Paragraph("Remote Sensing Analyst — Satellite data and radar imagery processing", body_style)],
        [Paragraph("<b>Daniel Bekele</b>", body_bold), Paragraph("Agricultural Economist — Policy alignment and ground-truth validation", body_style)],
        [Paragraph("<b>Hana Mekonnen</b>", body_bold), Paragraph("Full-Stack Engineer — Dashboard UI, FastAPI backend and SMS triggers", body_style)],
        [Paragraph("<b>Yonas Tesfaye</b>", body_bold), Paragraph("Field Coordinator — Community testing, translation and pilot coordination", body_style)]
    ]
    
    team_table = Table(team_data, colWidths=[130, 360])
    team_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LINEBELOW', (0,0), (-1,-1), 0.5, colors.HexColor("#f1f5f9")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(team_table)
    
    # Build Document using the custom NumberedCanvas
    doc.build(story, canvasmaker=NumberedCanvas)
    print("[SUCCESS] capstone_report.pdf generated successfully!")

if __name__ == "__main__":
    create_report_pdf()
