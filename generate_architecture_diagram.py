"""Génère le schéma d'architecture InvestMap en SVG et PDF vectoriels."""
from pathlib import Path
import shutil
import subprocess
from PIL import Image
from reportlab.graphics.shapes import Drawing, Rect, Line, String, Circle, Polygon
from reportlab.graphics import renderSVG, renderPDF
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parent
W, H = 1680, 1120

pdfmetrics.registerFont(TTFont("InvestSans", r"C:\Windows\Fonts\arial.ttf"))
pdfmetrics.registerFont(TTFont("InvestSansBold", r"C:\Windows\Fonts\arialbd.ttf"))

COLORS = {
    "white": "#FFFFFF",
    "ink": "#10251D",
    "muted": "#577066",
    "line": "#DDE9E2",
    "pale": "#F5FAF7",
    "green": "#087B55",
    "green_soft": "#E8F7EF",
    "teal": "#0E877E",
    "teal_soft": "#E9F7F5",
    "blue": "#326C9E",
    "blue_soft": "#EDF5FB",
    "amber": "#A66D15",
    "amber_soft": "#FFF5E4",
    "shadow": "#E8EFEB",
}

def color(name):
    return HexColor(COLORS.get(name, name))

d = Drawing(W, H)

def box(x, y, w, h, fill="white", stroke="line", radius=17, sw=1.3, shadow=False):
    if shadow:
        d.add(Rect(x + 3, H - y - h - 5, w, h, rx=radius, ry=radius,
                   fillColor=color("shadow"), strokeColor=None))
    d.add(Rect(x, H - y - h, w, h, rx=radius, ry=radius,
               fillColor=color(fill), strokeColor=color(stroke) if stroke else None,
               strokeWidth=sw))

def rect(x, y, w, h, fill, stroke=None, sw=1):
    d.add(Rect(x, H - y - h, w, h, fillColor=color(fill),
               strokeColor=color(stroke) if stroke else None, strokeWidth=sw))

def line(x1, y1, x2, y2, stroke="line", sw=1.5, dash=None):
    item = Line(x1, H - y1, x2, H - y2, strokeColor=color(stroke), strokeWidth=sw)
    if dash:
        item.strokeDashArray = dash
    d.add(item)

def circle(cx, cy, r, fill, stroke=None, sw=1):
    d.add(Circle(cx, H - cy, r, fillColor=color(fill),
                 strokeColor=color(stroke) if stroke else None, strokeWidth=sw))

def label(x, y, value, size=15, fill="ink", bold=False):
    d.add(String(x, H - y - size, value, fontName="InvestSansBold" if bold else "InvestSans",
                 fontSize=size, fillColor=color(fill)))

def arrow_down(x, y1, y2, stroke="green", sw=2.2, dashed=False):
    line(x, y1, x, y2 - 8, stroke, sw, [5, 5] if dashed else None)
    d.add(Polygon([x - 6, H - y2 + 9, x + 6, H - y2 + 9, x, H - y2],
                  fillColor=color(stroke), strokeColor=None))

def chip(x, y, w, text, fill="green_soft", fg="green"):
    box(x, y, w, 33, fill=fill, stroke=None, radius=9)
    label(x + 13, y + 7, text, 13, fg, True)

# Fond et en-tête
rect(0, 0, W, H, "white")
rect(0, 0, W, 8, "green")
circle(93, 71, 24, "green")
rect(80, 71, 6, 13, "white")
rect(90, 64, 6, 20, "white")
rect(100, 57, 6, 27, "amber_soft")
label(132, 48, "INVESTMAP", 16, "green", True)
label(70, 89, "Architecture technique de la plateforme", 35, "ink", True)
label(72, 135, "Vue du MVP actuel  •  du parcours utilisateur aux données et services", 16, "muted")
chip(1412, 55, 197, "MVP ACTUEL", "green_soft", "green")
line(70, 170, 1610, 170, "line", 1.4)

# Connecteurs principaux, placés sous les cartes
for cx in (315, 840, 1365):
    arrow_down(cx, 285, 314, "green", 2.2)
arrow_down(840, 452, 512, "green", 2.5)
for cx, c in ((315, "blue"), (840, "teal"), (1365, "amber")):
    arrow_down(cx, 851, 914, c, 2.3, c == "amber")

# Acteurs
personas = [
    (70, "PORTEUR DE PROJET", "Dépose un projet, un PDF et un pitch vidéo", "green", "green_soft"),
    (595, "INVESTISSEUR", "Explore, interroge les dossiers et contacte", "teal", "teal_soft"),
    (1120, "ADMINISTRATEUR", "Valide les profils, projets et vidéos", "blue", "blue_soft"),
]
for px, title, desc, accent, soft in personas:
    box(px, 193, 490, 92, "white", "line", 15, shadow=True)
    rect(px, 193, 7, 92, accent)
    circle(px + 34, 224, 15, soft)
    circle(px + 34, 219, 5, accent)
    line(px + 24, 235, px + 44, 235, accent, 2)
    label(px + 62, 207, title, 16, "ink", True)
    label(px + 62, 236, desc, 14, "muted")

# Frontend
box(70, 314, 1540, 138, "pale", "line", 19, shadow=True)
chip(96, 334, 145, "INTERFACE")
label(255, 335, "Application web responsive", 20, "ink", True)
label(1201, 340, "React 19  +  Vite  +  Tailwind CSS", 14, "green", True)
line(96, 377, 1584, 377, "line", 1)
front_chips = [
    (96, 270, "Catalogue & filtres"),
    (380, 290, "Fiches projet & graphiques"),
    (684, 241, "Pitchs Reels"),
    (939, 294, "Mise en relation sécurisée"),
    (1247, 337, "Assistant & espaces de gestion"),
]
for x, width, text in front_chips:
    chip(x, 393, width, text, "white", "ink")
box(742, 467, 196, 31, "white", "line", 15)
label(762, 473, "API REST · JSON · JWT", 12, "green", True)

# Backend et ses modules
box(70, 512, 1540, 339, "white", "line", 19, shadow=True)
chip(96, 533, 162, "SERVEUR API")
label(274, 534, "FastAPI  •  logique métier et contrôles d'accès", 20, "ink", True)
label(1229, 539, "Python  +  SQLAlchemy", 14, "muted", True)
line(96, 575, 1584, 575, "line", 1)

modules = [
    (96, "01", "Accès & sécurité", "JWT · 3 rôles · habilitations", "Validation des investisseurs", "green", "green_soft"),
    (470, "02", "Projets & modération", "Fiches, versions et publication", "Demandes de mise en relation", "teal", "teal_soft"),
    (844, "03", "Documents & médias", "Dépôt PDF / MP4 · extraction pypdf", "Faits, résumé et contrôle", "blue", "blue_soft"),
    (1218, "04", "Assistant documentaire", "Recherche de passages autorisés", "Réponses avec citations de pages", "amber", "amber_soft"),
]
for mx, number, title, body1, body2, accent, soft in modules:
    box(mx, 595, 350, 153, "white", "line", 14)
    circle(mx + 29, 625, 18, soft)
    label(mx + 20, 614, number, 13, accent, True)
    label(mx + 57, 607, title, 17, "ink", True)
    line(mx + 18, 650, mx + 332, 650, "line", 1)
    label(mx + 19, 665, body1, 13, "muted")
    label(mx + 19, 692, body2, 13, "muted")

box(96, 768, 1488, 58, "pale", None, 12)
label(117, 776, "FLUX DOCUMENTAIRE", 11, "green", True)
label(117, 795, "PDF", 14, "ink", True)
for xx, txt in ((223, "Extraction paginée"), (498, "Faits + synthèse"), (759, "Passages indexés"), (1057, "Réponse citée")):
    label(xx, 794, txt, 14, "ink", True)
for xx in (190, 466, 724, 1017):
    line(xx, 803, xx + 19, 803, "green", 2)
    d.add(Polygon([xx + 13, H - 798, xx + 13, H - 808, xx + 22, H - 803],
                  fillColor=color("green"), strokeColor=None))

# Labels des flux de données
for x, w, text, fg in ((227, 176, "SQLAlchemy", "blue"),
                       (747, 187, "Lecture / écriture", "teal"),
                       (1247, 238, "Si activé hors mode démo", "amber")):
    box(x, 867, w, 28, "white", "line", 14)
    label(x + 13, 872, text, 11, fg, True)

# Persistance et service optionnel
stores = [
    (70, "BASE DE DONNÉES", "SQLite en local", "Utilisateurs · projets · versions", "Autorisations · journal d'audit", "blue", "blue_soft"),
    (595, "FICHIERS", "Stockage privé sur disque", "PDF dans storage/documents", "MP4 dans storage/reels", "teal", "teal_soft"),
    (1120, "SERVICE OPTIONNEL", "OpenAI, si configuré", "Assistant : génération de réponse", "Sinon, réponse déterministe en démo", "amber", "amber_soft"),
]
for sx, heading, title, sub1, sub2, accent, soft in stores:
    box(sx, 914, 490, 144, "white", "line", 16, shadow=True)
    rect(sx, 914, 490, 5, accent)
    circle(sx + 37, 948, 16, soft)
    label(sx + 27, 936, "•", 21, accent, True)
    label(sx + 65, 929, heading, 12, accent, True)
    label(sx + 24, 964, title, 19, "ink", True)
    label(sx + 24, 994, sub1, 13, "muted")
    label(sx + 24, 1018, sub2, 13, "muted")

line(70, 1080, 1610, 1080, "line", 1.2)
label(72, 1089, "Architecture issue du code actuel  •  SQLite en local, PostgreSQL dans la configuration Docker.", 12, "muted")
label(1462, 1089, "INVESTMAP  /  01", 12, "green", True)

svg_path = ROOT / "architecture_investmap.svg"
pdf_path = ROOT / "architecture_investmap.pdf"
renderSVG.drawToFile(d, str(svg_path))
renderPDF.drawToFile(d, str(pdf_path))
svg = svg_path.read_text(encoding="utf-8")
svg = svg.replace("<title>...</title>", "<title>Architecture technique InvestMap</title>")
svg = svg.replace("<desc>...</desc>", "<desc>Schéma des utilisateurs, de l'interface React, des services FastAPI et des données du MVP InvestMap.</desc>")
svg = svg.replace("font-family: InvestSansBold;", "font-family: Arial, sans-serif; font-weight: 700;")
svg = svg.replace("font-family: InvestSans;", "font-family: Arial, sans-serif; font-weight: 400;")
svg_path.write_text(svg, encoding="utf-8")
(ROOT / "frontend" / "public" / "architecture_investmap.svg").write_bytes(svg_path.read_bytes())
if shutil.which("pdftoppm"):
    subprocess.run(["pdftoppm", "-f", "1", "-singlefile", "-png", "-r", "120", str(pdf_path), str(ROOT / "architecture_investmap")], check=True)
    png_path = ROOT / "architecture_investmap.png"
    Image.open(png_path).convert("RGB").save(ROOT / "architecture_investmap.jpg", quality=94, optimize=True)
    (ROOT / "frontend" / "public" / "architecture_investmap.png").write_bytes(png_path.read_bytes())
    (ROOT / "frontend" / "public" / "architecture_investmap.jpg").write_bytes((ROOT / "architecture_investmap.jpg").read_bytes())
print(svg_path)
print(pdf_path)
