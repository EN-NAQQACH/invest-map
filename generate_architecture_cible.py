"""Génère l'architecture cible InvestMap, sans file de tâches ni Docling."""

from pathlib import Path
import shutil
import subprocess

from reportlab.graphics import renderPDF, renderSVG
from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


ROOT = Path(__file__).resolve().parent
W, H = 1200, 920
pdfmetrics.registerFont(TTFont("InvestSans", r"C:\Windows\Fonts\arial.ttf"))
pdfmetrics.registerFont(TTFont("InvestSansBold", r"C:\Windows\Fonts\arialbd.ttf"))

PALETTE = {
    "ink": "#17233B",
    "muted": "#526079",
    "line": "#B8C4D7",
    "violet": "#6856CB",
    "violet_soft": "#F0EEFC",
    "teal": "#17856F",
    "teal_soft": "#EAF7F2",
    "coral": "#B65E42",
    "coral_soft": "#FFF1EB",
    "gray_soft": "#F7F9FC",
    "white": "#FFFFFF",
}


def color(name):
    return HexColor(PALETTE.get(name, name))


diagram = Drawing(W, H)


def box(x, y, width, height, fill="white", stroke="line", radius=14, line_width=1.5):
    diagram.add(
        Rect(
            x,
            H - y - height,
            width,
            height,
            rx=radius,
            ry=radius,
            fillColor=color(fill),
            strokeColor=color(stroke),
            strokeWidth=line_width,
        )
    )


def text(x, y, value, size=15, fill="ink", bold=False):
    diagram.add(
        String(
            x,
            H - y,
            value,
            fontName="InvestSansBold" if bold else "InvestSans",
            fontSize=size,
            fillColor=color(fill),
        )
    )


def line(x1, y1, x2, y2, stroke="line", width=2):
    diagram.add(
        Line(x1, H - y1, x2, H - y2, strokeColor=color(stroke), strokeWidth=width)
    )


def down(x, y1, y2, stroke="line"):
    line(x, y1, x, y2 - 8, stroke)
    diagram.add(
        Polygon(
            [x - 5, H - y2 + 8, x + 5, H - y2 + 8, x, H - y2],
            fillColor=color(stroke),
            strokeColor=None,
        )
    )


def right(x1, x2, y, stroke="line"):
    line(x1, y, x2 - 8, y, stroke)
    diagram.add(
        Polygon(
            [x2 - 8, H - y + 5, x2 - 8, H - y - 5, x2, H - y],
            fillColor=color(stroke),
            strokeColor=None,
        )
    )


def card(x, y, width, height, title, subtitle, fill, stroke, title_size=18):
    box(x, y, width, height, fill, stroke)
    text(x + 21, y + 36, title, title_size, "ink", True)
    text(x + 21, y + 62, subtitle, 13, "muted")


# Fond blanc et titre.
box(0, 0, W, H, "white", "white", 0, 0)
text(48, 55, "Architecture cible · InvestMap", 29, "ink", True)
text(48, 83, "Flux direct entre l'API, les services métier et les données", 15, "muted")
line(48, 103, 1152, 103, "line", 1.2)

# Flux principaux, placés avant les cartes pour rester lisibles.
for x in (215, 600, 985):
    down(x, 172, 207)
down(600, 306, 347, "violet")
line(600, 442, 600, 460, "violet")
line(190, 460, 1000, 460, "violet")
for x in (190, 600, 1000):
    down(x, 460, 479, "violet")
down(190, 574, 612, "coral")
down(600, 574, 612, "coral")
down(1000, 574, 612, "teal")
right(330, 385, 395, "violet")
right(330, 385, 659, "coral")
right(815, 860, 659, "teal")

# Utilisateurs et interface.
for x, title in (
    (48, "Porteur de projet"),
    (433, "Investisseur"),
    (818, "Administrateur"),
):
    box(x, 119, 334, 53, "gray_soft", "line", 11)
    text(x + 21, 152, title, 17, "ink", True)

card(
    48, 207, 1104, 99,
    "Interface web · React + TypeScript",
    "Un espace adapté à chaque rôle · catalogue, projets, reels et assistant",
    "violet_soft", "violet", 21,
)

# Accès et orchestration.
card(48, 347, 282, 95, "Supabase Auth", "Connexion et jetons", "violet_soft", "violet")
card(
    385, 347, 767, 95,
    "API FastAPI",
    "Vérification des jetons, autorisations et logique métier",
    "violet_soft", "violet", 20,
)

# Services et données : l'API appelle directement le traitement.
card(48, 479, 282, 95, "Assistant RAG", "Questions et sources citées", "coral_soft", "coral")
card(385, 479, 430, 95, "Lecture PDF + OCR", "pypdf · OCR pour les documents scannés", "coral_soft", "coral")
card(860, 479, 292, 95, "Stockage privé", "PDF et vidéos des projets", "teal_soft", "teal")

card(
    48, 612, 282, 94,
    "Modèles IA",
    "Réponses et synthèses",
    "coral_soft", "coral", 19,
)
card(
    385, 612, 430, 94,
    "4 agents de préparation",
    "Faits · résumé · contrôle · indexation",
    "coral_soft", "coral", 19,
)
card(
    860, 612, 292, 94,
    "PostgreSQL · Supabase",
    "Projets, faits et droits",
    "teal_soft", "teal", 17,
)

box(48, 744, 1104, 97, "gray_soft", "line")
text(70, 780, "Traitement des documents", 19, "ink", True)
text(70, 811, "FastAPI déclenche directement la lecture et les 4 étapes de préparation ; aucun service de tâches séparé.", 14, "muted")

line(48, 869, 1152, 869, "line", 1.2)
text(48, 894, "Architecture proposée · Les composants à déployer sont à distinguer du MVP actuel.", 13, "muted")

svg_path = ROOT / "architecture_cible_simplifiee.svg"
pdf_path = ROOT / "architecture_cible_simplifiee.pdf"
renderSVG.drawToFile(diagram, str(svg_path))
renderPDF.drawToFile(diagram, str(pdf_path))
svg = svg_path.read_text(encoding="utf-8")
svg = svg.replace("<title>...</title>", "<title>Architecture cible simplifiée InvestMap</title>")
svg = svg.replace("font-family: InvestSansBold;", "font-family: Arial, sans-serif; font-weight: 700;")
svg = svg.replace("font-family: InvestSans;", "font-family: Arial, sans-serif; font-weight: 400;")
svg_path.write_text(svg, encoding="utf-8")

if shutil.which("pdftoppm"):
    subprocess.run(
        ["pdftoppm", "-f", "1", "-singlefile", "-png", "-r", "100", str(pdf_path), str(ROOT / "architecture_cible_simplifiee")],
        check=True,
    )

print(svg_path)
