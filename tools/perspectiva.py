#!/usr/bin/env python3
"""Perspectiva de cada escena para MR- Dirección: horizonte (eye), escala (k) y puntos de suelo libres donde colocar figuras.
Modelo de Dirección: una persona de pie (1,75 m) con los pies en y mide (y − eye) × k del alto de la imagen.
Medido sobre cada fondo con objetos de tamaño conocido (puertas, mesas, barras, armarios). Coordenadas en fracciones de la imagen.
Uso: python3 tools/perspectiva.py [carpeta]  -> simula cada escena pegando figuras reales con esa fórmula (para revisar a ojo)."""
import sys
from pathlib import Path

# imagen: (eye, k, [(x, y_pies), ...])
PERSPECTIVA = {
    "00-portada": (0.52, 1.25, [(0.20, 0.93), (0.30, 0.86), (0.12, 0.97)]),
    "01-la-tormenta": (0.45, 1.25, [(0.55, 0.76), (0.66, 0.76), (0.92, 0.97)]),
    "02-el-pardo-claro": (0.42, 1.10, [(0.50, 0.72), (0.62, 0.82), (0.35, 0.90)]),
    "03-calabozos": (0.48, 1.18, [(0.55, 0.86), (0.72, 0.90), (0.40, 0.92)]),
    "04-new-eden": (0.34, 1.22, [(0.60, 0.72), (0.72, 0.74), (0.62, 0.86)]),
    "05-almacen-ventilla": (0.45, 1.20, [(0.30, 0.85), (0.62, 0.80), (0.85, 0.85)]),
    "06-despacho-fuencarral": (0.52, 1.60, [(0.62, 0.86), (0.75, 0.88), (0.72, 0.95)]),
    "07-hemeroteca": (0.45, 1.45, [(0.80, 0.80), (0.88, 0.86), (0.70, 0.76)]),
    "08-galerias-milan": (0.45, 1.50, [(0.90, 0.88), (0.62, 0.64), (0.30, 0.64)]),
    "09-despacho-ruben": (0.50, 2.00, [(0.65, 0.80), (0.35, 0.80), (0.85, 0.82)]),
    "10-joyeria-grassy": (0.44, 1.35, [(0.55, 0.70), (0.62, 0.80), (0.50, 0.90)]),
    "11-recreativos": (0.45, 1.35, [(0.45, 0.72), (0.38, 0.80), (0.52, 0.90)]),
    "12-casa-celador": (0.13, 1.17, [(0.70, 0.53), (0.55, 0.52), (0.90, 0.60)]),
    "13-chalet-los-molinos": (0.53, 1.00, [(0.70, 0.69), (0.60, 0.88), (0.50, 0.92)]),
    "14-buhardilla": (0.09, 0.85, [(0.45, 0.55), (0.60, 0.65), (0.35, 0.72)]),
    "15-pink-diamond": (0.42, 1.33, [(0.60, 0.75), (0.50, 0.80), (0.70, 0.82)]),
    "16-cuartel-los-molinos": (0.45, 1.50, [(0.80, 0.86), (0.95, 0.92), (0.88, 0.99)]),
    "17-iglesia-los-molinos": (0.48, 1.45, [(0.55, 0.68), (0.44, 0.78), (0.50, 0.90)]),
    "18-venta-montero": (0.50, 1.70, [(0.35, 0.80), (0.45, 0.75), (0.28, 0.88)]),
    "19-sanatorio": (0.43, 1.60, [(0.62, 0.60), (0.55, 0.70), (0.72, 0.75)]),
    "20-archivo-sanatorio": (0.45, 1.50, [(0.50, 0.82), (0.45, 0.90), (0.62, 0.85)]),
    "21-el-penta": (0.45, 1.20, [(0.60, 0.75), (0.70, 0.80), (0.50, 0.85)]),
    "22-anatomico-forense": (0.42, 1.60, [(0.75, 0.80), (0.62, 0.88), (0.88, 0.85)]),
    "23-almudena": (0.58, 1.90, [(0.42, 0.72), (0.38, 0.82), (0.48, 0.92)]),
    "24-afrodita-films": (0.42, 1.35, [(0.55, 0.70), (0.62, 0.80), (0.48, 0.90)]),
    "25-residencia-castineira": (0.38, 1.40, [(0.55, 0.75), (0.68, 0.78), (0.42, 0.78)]),
    "26-palacete-ruinas": (0.50, 0.90, [(0.50, 0.75), (0.60, 0.82), (0.40, 0.88)]),
    "27-carcosa-trono": (0.39, 1.30, [(0.50, 0.57), (0.32, 0.80), (0.70, 0.80)]),
    "28-sueno-templo": (0.50, 0.95, [(0.50, 0.84), (0.30, 0.88), (0.65, 0.90)]),
    "29-callejon-malasana": (0.52, 1.65, [(0.55, 0.75), (0.62, 0.82), (0.50, 0.90)]),
}


# imagen: [(cuadrilátero del plano elevado en fracciones, ancho real en m, k del plano)]
PLANOS = {"13-chalet-los-molinos": [([[0.60, 0.665], [0.86, 0.665], [0.86, 0.72], [0.60, 0.72]], 4.0, 1.8)]}


def stage(img):
    eye, k, anchors = PERSPECTIVA[img]
    st = {"method": "manual", "mode": "horizon", "eye": eye, "k": k, "fine": 1, "anchors": [list(a) for a in anchors]}
    if img in PLANOS: st["planes"] = [{"quad": q, "widthM": w, "k": pk} for q, w, pk in PLANOS[img]]
    return st


def alto(img, x, y):
    """Altura de una persona con los pies en (x, y), como Dirección (planeK)."""
    eye, k, _ = PERSPECTIVA[img]
    for q, _, pk in PLANOS.get(img, []):
        c = False
        for i in range(4):
            (xi, yi), (xj, yj) = q[i], q[i - 1]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi: c = not c
        if c: k = pk
    return max(0.0, (y - eye) * k)


def simula(out, solo=None):
    from PIL import Image, ImageDraw
    R = Path(__file__).resolve().parent.parent
    figs = ["carrasco", "clara", "nino", "gordo", "rubio"]
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    for img, (eye, k, anchors) in PERSPECTIVA.items():
        if solo and img not in solo: continue
        bg = Image.open(R / "assets" / "escenas" / f"{img}.webp").convert("RGBA"); W, H = bg.size
        d = ImageDraw.Draw(bg); d.line([(0, eye * H), (W, eye * H)], fill=(0, 255, 255, 255), width=3)
        for i, (x, y) in enumerate(sorted(anchors, key=lambda a: a[1])):
            f = Image.open(R / "assets" / "actores" / "figuras" / f"{figs[i % len(figs)]}.webp").convert("RGBA")
            f = f.crop(f.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox())
            h = max(10, round(alto(img, x, y) * H)); w = round(f.width * h / f.height)
            bg.alpha_composite(f.resize((w, h)), (round(x * W - w / 2), round(y * H - h)))
            d.ellipse([x * W - 8, y * H - 8, x * W + 8, y * H + 8], outline=(255, 0, 0, 255), width=3)
        bg.convert("RGB").resize((960, 540)).save(out / f"{img}.png")


if __name__ == "__main__":
    simula(sys.argv[1] if len(sys.argv) > 1 else "/tmp/perspectiva", sys.argv[2].split(",") if len(sys.argv) > 2 else None)
