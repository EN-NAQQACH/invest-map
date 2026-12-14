import math
from pathlib import Path
from app.config import settings

def generate_pitch_video(
    output_path: Path,
    project_title: str,
    tagline: str,
    region: str,
    sector: str,
    amount_dh: str,
    primary_color=(5, 150, 105),    # BGR: Emerald green
    secondary_color=(15, 23, 42),  # BGR: Midnight blue
    duration_seconds: int = 6,
    fps: int = 24
) -> Path:
    import cv2
    import numpy as np

    output_path.parent.mkdir(parents=True, exist_ok=True)
    width, height = 720, 1280  # Format vertical standard 9:16
    total_frames = duration_seconds * fps

    # Codec MP4V ou AVC1 / H264
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))

    for frame_idx in range(total_frames):
        # Création d'un fond dégradé vertical
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        
        # Dégradé bleu nuit vers vert sombre
        t = frame_idx / total_frames
        pulse = (math.sin(frame_idx * 0.1) + 1.0) * 0.5  # 0.0 à 1.0

        for y in range(height):
            ratio = y / height
            b = int(24 * (1 - ratio) + 15 * ratio)
            g = int(35 * (1 - ratio) + 60 * ratio * (0.8 + 0.2 * pulse))
            r = int(15 * (1 - ratio) + 10 * ratio)
            frame[y, :] = [b, g, r]

        # Carte d'accroche centrale (style carte InvestMap)
        cv2.rectangle(frame, (60, 240), (660, 1040), (30, 41, 59), -1)
        cv2.rectangle(frame, (60, 240), (660, 1040), (16, 185, 129), 3)

        # En-tête : Badge InvestMap Pitch
        cv2.putText(frame, "INVESTMAP REELS", (210, 160), cv2.FONT_HERSHEY_DUPLEX, 1.0, (255, 255, 255), 2, cv2.LINE_AA)
        cv2.putText(frame, "PITCH OFFICIEL", (260, 200), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (16, 185, 129), 2, cv2.LINE_AA)

        # Titre du Projet
        cv2.putText(frame, project_title.upper(), (90, 360), cv2.FONT_HERSHEY_DUPLEX, 1.6, (255, 255, 255), 3, cv2.LINE_AA)
        
        # Tags Région & Secteur
        badge_text = f"{sector}  |  {region}"
        cv2.putText(frame, badge_text, (90, 430), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (16, 185, 129), 2, cv2.LINE_AA)

        # Ligne de séparation
        cv2.line(frame, (90, 480), (630, 480), (71, 85, 105), 2)

        # Tagline / Pitch
        words = tagline.split()
        line1 = " ".join(words[:4])
        line2 = " ".join(words[4:9])
        line3 = " ".join(words[9:]) if len(words) > 9 else ""
        cv2.putText(frame, line1, (90, 560), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (226, 232, 240), 2, cv2.LINE_AA)
        if line2:
            cv2.putText(frame, line2, (90, 610), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (226, 232, 240), 2, cv2.LINE_AA)
        if line3:
            cv2.putText(frame, line3, (90, 660), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (226, 232, 240), 2, cv2.LINE_AA)

        # Montant recherché encadré
        cv2.rectangle(frame, (90, 760), (630, 890), (15, 23, 42), -1)
        cv2.rectangle(frame, (90, 760), (630, 890), (52, 211, 153), 2)
        cv2.putText(frame, "MONTANT RECHERCHE", (120, 805), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (148, 163, 184), 1, cv2.LINE_AA)
        cv2.putText(frame, amount_dh, (120, 865), cv2.FONT_HERSHEY_DUPLEX, 1.4, (255, 255, 255), 2, cv2.LINE_AA)

        # Bouton d'action fictif animé
        btn_y = 960
        btn_glow = int(185 + 40 * pulse)
        cv2.rectangle(frame, (90, btn_y), (630, btn_y + 60), (5, btn_glow, 105), -1)
        cv2.putText(frame, "VOIR LA FICHE PROJET", (160, btn_y + 40), cv2.FONT_HERSHEY_DUPLEX, 0.85, (255, 255, 255), 2, cv2.LINE_AA)

        # Footer timer
        progress_width = int((frame_idx / total_frames) * 600)
        cv2.rectangle(frame, (60, 1150), (660, 1156), (51, 65, 85), -1)
        cv2.rectangle(frame, (60, 1150), (60 + progress_width, 1156), (16, 185, 129), -1)

        writer.write(frame)

    writer.release()
    return output_path
