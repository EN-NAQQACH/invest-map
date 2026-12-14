import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math

IMAGES_DIR = Path(r"C:\Users\hicha\.gemini\antigravity\scratch\investmap\frontend\public\images\projects")
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

def create_rich_project_image(
    filename: str,
    title: str,
    tag: str,
    subtag: str,
    base_color_top: tuple,
    base_color_bottom: tuple,
    accent_color: tuple,
    icon_type: str = "field"
):
    width, height = 800, 500
    img = Image.new("RGB", (width, height), color=base_color_top)
    draw = ImageDraw.Draw(img)

    # 1. Fond en dégradé riche
    for y in range(height):
        ratio = y / height
        r = int(base_color_top[0] * (1 - ratio) + base_color_bottom[0] * ratio)
        g = int(base_color_top[1] * (1 - ratio) + base_color_bottom[1] * ratio)
        b = int(base_color_top[2] * (1 - ratio) + base_color_bottom[2] * ratio)
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    # 2. Éléments graphiques contextuels en arrière-plan
    if icon_type == "agri":
        # Montagnes de l'Atlas / Saïss au fond
        draw.polygon([(0, 320), (180, 220), (360, 300), (520, 190), (700, 280), (800, 240), (800, 500), (0, 500)], fill=(34, 60, 48))
        draw.polygon([(0, 360), (220, 290), (420, 350), (600, 280), (800, 340), (800, 500), (0, 500)], fill=(40, 78, 60))
        # Rangées d'oliviers / cultures en perspective
        for i in range(12):
            x_start = 50 + i * 65
            draw.line([(x_start, 350), (x_start - 30, 500)], fill=(28, 95, 68), width=8)
            draw.ellipse([x_start - 18, 335, x_start + 18, 365], fill=(22, 101, 52))
        # Panneau solaire / Capteur IoT
        draw.rectangle([540, 240, 680, 340], fill=(15, 23, 42), outline=(16, 185, 129), width=3)
        draw.line([(540, 290), (680, 290)], fill=(51, 65, 85), width=2)
        draw.line([(610, 240), (610, 340)], fill=(51, 65, 85), width=2)
        draw.line([(610, 340), (610, 430)], fill=(148, 163, 184), width=6)
        # Point d'antenne LoRa
        draw.ellipse([604, 228, 616, 240], fill=(245, 158, 11))

    elif icon_type == "solar":
        # Dunes et soleil Drâa-Tafilalet
        draw.ellipse([540, 60, 700, 220], fill=(245, 158, 11))
        draw.polygon([(0, 320), (250, 260), (500, 320), (800, 250), (800, 500), (0, 500)], fill=(154, 70, 25))
        draw.polygon([(0, 370), (320, 310), (620, 380), (800, 320), (800, 500), (0, 500)], fill=(180, 83, 9))
        # Champs de panneaux solaires
        for r_idx in range(4):
            y_p = 340 + r_idx * 35
            w_p = 120 + r_idx * 20
            for c_idx in range(4):
                x_p = 50 + c_idx * 180
                draw.polygon([
                    (x_p, y_p + 20), (x_p + w_p, y_p), 
                    (x_p + w_p, y_p + 45), (x_p, y_p + 65)
                ], fill=(30, 58, 138), outline=(96, 165, 250), width=2)

    elif icon_type == "bio":
        # Formes douces arganier / nature
        draw.polygon([(0, 300), (200, 240), (450, 310), (800, 260), (800, 500), (0, 500)], fill=(120, 75, 40))
        # Silhouette arganier majestueux
        draw.ellipse([180, 150, 380, 320], fill=(20, 83, 45))
        draw.ellipse([250, 120, 450, 300], fill=(22, 101, 52))
        draw.rectangle([300, 280, 330, 420], fill=(69, 39, 20))
        # Bouteille d'huile d'argan dorée stylisée
        draw.rectangle([540, 240, 620, 410], fill=(217, 119, 6), outline=(251, 191, 36), width=3)
        draw.rectangle([565, 200, 595, 240], fill=(180, 83, 9))
        draw.ellipse([550, 290, 610, 350], fill=(251, 191, 36))

    elif icon_type == "logistics":
        # Entrepôt moderne Casablanca
        draw.rectangle([0, 160, 800, 380], fill=(30, 41, 59))
        for col in range(6):
            draw.rectangle([50 + col * 125, 200, 130 + col * 125, 360], fill=(15, 23, 42), outline=(51, 65, 85), width=2)
        # Camions frigorifiques blancs
        for t_idx in range(3):
            tx = 80 + t_idx * 240
            draw.rectangle([tx, 340, tx + 180, 460], fill=(248, 250, 252), outline=(148, 163, 184), width=2)
            draw.rectangle([tx + 130, 370, tx + 175, 450], fill=(16, 185, 129)) # cabine verte
            draw.ellipse([tx + 20, 450, tx + 55, 485], fill=(15, 23, 42))
            draw.ellipse([tx + 135, 450, tx + 170, 485], fill=(15, 23, 42))

    elif icon_type == "fintech":
        # Réseau digital / carte bancaire
        for grid_x in range(0, 800, 40):
            draw.line([(grid_x, 0), (grid_x, 500)], fill=(30, 58, 80), width=1)
        for grid_y in range(0, 500, 40):
            draw.line([(0, grid_y), (800, grid_y)], fill=(30, 58, 80), width=1)
        # Carte premium AtlasPay
        draw.rounded_rectangle([220, 140, 580, 360], radius=18, fill=(15, 23, 42), outline=(245, 158, 11), width=3)
        draw.rectangle([250, 180, 310, 225], fill=(234, 179, 8)) # Puce EMV
        draw.text((250, 270), "ATLASPAY MOROCCO • PREMIER", fill=(255, 255, 255))
        draw.text((250, 310), "•••• •••• •••• 2026", fill=(148, 163, 184))

    # 3. Superposition de l'ombrage cinéma inférieur
    shadow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow)
    for y in range(250, height):
        alpha = int(((y - 250) / 250) ** 1.5 * 180)
        s_draw.line([(0, y), (width, y)], fill=(9, 20, 26, alpha))
    img.paste(shadow, (0, 0), shadow)

    # 4. Badge en surimpression
    final_draw = ImageDraw.Draw(img)
    # Badge statut
    final_draw.rounded_rectangle([25, 25, 230, 60], radius=8, fill=(15, 23, 42), outline=(16, 185, 129), width=2)
    final_draw.text((38, 35), f"• {tag}", fill=(52, 211, 153))

    # Badge secondaire
    final_draw.rounded_rectangle([width - 200, 25, width - 25, 60], radius=8, fill=(15, 23, 42), outline=(245, 158, 11), width=2)
    final_draw.text((width - 185, 35), subtag, fill=(251, 191, 36))

    out_path = IMAGES_DIR / filename
    img.save(str(out_path), "JPEG", quality=92)
    print(f"Generated: {out_path}")

create_rich_project_image(
    "smartdrop.jpg",
    "SmartDrop — Irrigation Connectée",
    "PILOTE ACTIF • SAÏSS",
    "BREVET OMPIC",
    (15, 60, 45), (10, 30, 24), (16, 185, 129),
    icon_type="agri"
)

create_rich_project_image(
    "atlas_solar.jpg",
    "Atlas Solar Pumping",
    "OUARZAZATE • SOLAIRE",
    "AUDIT CRI CONFORME",
    (30, 41, 59), (120, 53, 15), (245, 158, 11),
    icon_type="solar"
)

create_rich_project_image(
    "argantrace.jpg",
    "ArganTrace — Traçabilité Bio",
    "AGADIR • BIO & EXPORT",
    "16 COOPÉRATIVES",
    (40, 25, 15), (78, 45, 22), (217, 119, 6),
    icon_type="bio"
)

create_rich_project_image(
    "coldchain.jpg",
    "Casablanca ColdChain",
    "CASABLANCA • LOGISTIQUE",
    "FLOTTE ÉLECTRIQUE",
    (15, 23, 42), (30, 41, 59), (56, 189, 248),
    icon_type="logistics"
)

create_rich_project_image(
    "atlaspay.jpg",
    "AtlasPay — Fintech MRE",
    "FINTECH • CASABLANCA",
    "AGRÉMENT BAM",
    (10, 25, 47), (15, 23, 42), (16, 185, 129),
    icon_type="fintech"
)

print("All project images generated successfully.")
