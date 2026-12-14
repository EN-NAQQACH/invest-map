from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from app.config import settings

def generate_smartdrop_pdf(output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    
    # Custom palette
    midnight_blue = colors.HexColor("#0F172A")
    emerald_green = colors.HexColor("#059669")
    slate_gray = colors.HexColor("#475569")
    bg_light = colors.HexColor("#F8FAFC")

    title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=28,
        leading=34,
        textColor=midnight_blue,
        alignment=1
    )

    subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=14,
        leading=18,
        textColor=emerald_green,
        alignment=1
    )

    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=midnight_blue,
        spaceAfter=12
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        leading=16,
        textColor=slate_gray,
        spaceAfter=10
    )

    highlight_style = ParagraphStyle(
        'Highlight',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=18,
        textColor=emerald_green,
        spaceAfter=8
    )

    story = []

    # ==================== PAGE 1 : COUVERTURE & RÉSUMÉ ====================
    story.append(Spacer(1, 40))
    story.append(Paragraph("SMARTDROP MAROC", title_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph("Système d'Irrigation Intelligente et Autonome pour l'AgriTech Marocaine", subtitle_style))
    story.append(Spacer(1, 40))

    meta_data = [
        ["Projet :", "SmartDrop"],
        ["Secteur :", "AgriTech / Gestion de l'Eau"],
        ["Région :", "Fès-Meknès (Bassin du Saïss)"],
        ["Stade :", "Prototype / MVP validé en conditions réelles"],
        ["Montant recherché :", "800 000 DH"],
        ["Date du dossier :", "2026 - InvestMap Deal Room"]
    ]
    t_meta = Table(meta_data, colWidths=[150, 320])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg_light),
        ('TEXTCOLOR', (0,0), (0,-1), midnight_blue),
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('TEXTCOLOR', (1,0), (1,-1), slate_gray),
        ('PADDING', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 30))
    story.append(Paragraph("Résumé Exécutif", h1_style))
    story.append(Paragraph(
        "Face au défi historique du stress hydrique au Maroc et dans le cadre du Plan National de l'Eau, "
        "SmartDrop conçoit et déploie une solution globale d'irrigation intelligente. En combinant des sondes tensiométriques "
        "de sol connectées via LoRaWAN et des électrovannes modulaires alimentées par micro-panneaux solaires, "
        "SmartDrop optimise l'apport en eau des cultures maraîchères et arboricoles sans nécessiter de raccordement au réseau électrique.",
        body_style
    ))
    story.append(PageBreak())

    # ==================== PAGE 2 : SOLUTION TECHNIQUE & IMPACT ====================
    story.append(Paragraph("Solution Technique et Efficacité Hydrique", h1_style))
    story.append(Paragraph(
        "La technologie développée par SmartDrop repose sur trois composantes brevetables conçues et assemblées au Maroc :",
        body_style
    ))
    story.append(Paragraph("1. Sondes IoT Multi-profondeurs", highlight_style))
    story.append(Paragraph(
        "Nos capteurs mesurent l'humidité volumétrique, la température et la salinité du sol à 20 cm, 40 cm et 60 cm. "
        "Ces sondes transmettent les données toutes les 15 minutes à une station centrale avec une autonomie de batterie de 3 ans.",
        body_style
    ))
    story.append(Paragraph("2. Station Centrale Autonome à Énergie Solaire", highlight_style))
    story.append(Paragraph(
        "Une station solaire compacte traite localement les algorithmes agronomiques d'évapotranspiration "
        "et commande les ouvertures de vannes sans dépendre d'une connexion Internet permanente.",
        body_style
    ))
    story.append(Paragraph("3. Impact Mesuré : 40% d'Économie d'Eau", highlight_style))
    story.append(Paragraph(
        "Les tests pilotes conduits sur 12 hectares d'oliviers et d'arbres fruitiers dans la plaine du Saïss "
        "ont démontré une réduction effective de 40% du volume d'eau pompé, tout en maintenant un rendement de récolte équivalent.",
        body_style
    ))
    story.append(PageBreak())

    # ==================== PAGE 3 : PLAN FINANCIER & BESOIN ====================
    story.append(Paragraph("Besoin de Financement et Allocation du Capital", h1_style))
    story.append(Paragraph(
        "Pour franchir le cap de la pré-commercialisation et équiper 50 exploitations agricoles pilotes dans la région Fès-Meknès, "
        "SmartDrop recherche un financement en amorçage de 800 000 DH.",
        highlight_style
    ))
    story.append(Spacer(1, 15))

    budget_data = [
        ["Poste de Dépense", "Montant (DH)", "Part (%)", "Livrables clés"],
        ["R&D et Industrialisation Stations Solaires", "360 000 DH", "45%", "Moulage boîtiers IP67, certification locale"],
        ["Déploiement Commercial Saïss & Salons", "280 000 DH", "35%", "50 kits pilotes installés, force commerciale"],
        ["Fonds de Roulement & Homologation", "160 000 DH", "20%", "Stocks de sécurité, conformité ONSSA / OMPIC"],
        ["TOTAL LEVÉE RECHERCHÉE", "800 000 DH", "100%", "Amorçage complet sur 18 mois"]
    ]
    t_budget = Table(budget_data, colWidths=[180, 100, 60, 170])
    t_budget.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), midnight_blue),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BACKGROUND', (0,1), (-1,-2), bg_light),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor("#DCFCE7")),
        ('TEXTCOLOR', (0,-1), (-1,-1), emerald_green),
        ('PADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_budget)
    story.append(Spacer(1, 20))
    story.append(Paragraph(
        "Projections de chiffre d'affaires prévisionnel : 1,4 M DH en Année 1, 3,8 M DH en Année 2 et 8,2 M DH en Année 3.",
        body_style
    ))
    story.append(PageBreak())

    # ==================== PAGE 4 : ÉQUIPE FONDATRICE ====================
    story.append(Paragraph("Équipe Fondatrice et Gouvernance", h1_style))
    story.append(Paragraph(
        "SmartDrop est porté par une équipe complémentaire combinant expertise agronomique de terrain et maîtrise des technologies embarquées :",
        body_style
    ))
    story.append(Spacer(1, 10))

    team_data = [
        [
            "Amine El Fassi — CEO & Co-fondateur (Profil MRE)",
            "Ingénieur agronome diplômé de l'IAV Hassan II à Rabat, puis titulaire d'un Master en Gestion Hydrique à Montpellier. "
            "Après 7 années passées en France en tant que chef de projet irrigation de précision chez IrriSys Europe, "
            "Amine a fait le choix de rentrer au Maroc pour créer SmartDrop et apporter son expertise aux agriculteurs nationaux."
        ],
        [
            "Youssef Bennani — CTO & Co-fondateur",
            "Ingénieur d'État en Systèmes Embarqués et Télécommunications (INPT Rabat). "
            "Ancien lead firmware chez TechMaroc, expert en protocoles LoRaWAN et conception de cartes électroniques basse consommation. "
            "Il pilote l'architecture matérielle et la plateforme Cloud locale."
        ]
    ]
    t_team = Table(team_data, colWidths=[180, 330])
    t_team.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg_light),
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('TEXTCOLOR', (0,0), (0,-1), midnight_blue),
        ('TEXTCOLOR', (1,0), (1,-1), slate_gray),
        ('PADDING', (0,0), (-1,-1), 10),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(t_team)
    story.append(Spacer(1, 25))
    story.append(Paragraph(
        "Contact porteur de projet : Amine El Fassi — amine.elfassi@smartdrop.ma — Fès, Maroc.",
        highlight_style
    ))

    doc.build(story)
    return output_path
