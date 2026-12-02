#!/usr/bin/env python3
"""Recorta las 14 ayudas de juego del PDF a assets/ayudas/ayuda-NN.webp (200 ppp, marca MR en la esquina).
Rectángulos en puntos PDF (página 612×792). Uso: python3 tools/ayudas.py"""
import io, sys
from pathlib import Path
import fitz
from PIL import Image

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "tools")); sys.path.insert(0, "/Volumes/Datos_Dock/FoundryVTT/Trabajo LOGO/marca")
from texto import PDF  # noqa: E402

# n: (título, página, rectángulo)
AYUDAS = {
    1: ("El anónimo", 50, (112, 22, 428, 412)),
    2: ("Tarjeta de visita del Reparador", 62, (75, 530, 435, 760)),
    3: ("Anónimo sin terminar", 66, (290, 85, 580, 460)),
    4: ("Grabación", 68, (0, 40, 575, 775)),
    5: ("Informe del suicidio", 81, (0, 0, 612, 792)),
    6: ("Caja de cerillas", 89, (395, 420, 605, 725)),
    7: ("DNI de Sara Campoamor", 90, (25, 500, 565, 725)),
    8: ("Colgante", 88, (290, 500, 560, 768)),
    9: ("Ficha médica de Rubén Cabañas", 100, (95, 274, 532, 470)),
    10: ("Afrodita films en las páginas amarillas", 111, (310, 68, 585, 262)),
    11: ("Agenda de Michele", 116, (15, 185, 485, 775)),
    12: ("El Rey de Amarillo", 120, (50, 0, 540, 785)),
    13: ("Noticia en el periódico (héroes)", 134, (0, 0, 612, 792)),
    14: ("Noticia en el periódico (villanos)", 135, (0, 0, 612, 792)),
}


def main():
    import marca
    d = fitz.open(PDF)
    out = R / "assets" / "ayudas"; out.mkdir(parents=True, exist_ok=True)
    for n, (_, pag, rect) in AYUDAS.items():
        pm = d[pag - 1].get_pixmap(dpi=200, clip=fitz.Rect(*rect))
        im = Image.open(io.BytesIO(pm.tobytes("png"))).convert("RGB")
        im.thumbnail((2000, 2000))
        marca.esquina(im).save(out / f"ayuda-{n:02d}.webp", "WEBP", quality=88, method=6)
        print(n, im.size)


if __name__ == "__main__":
    main()
