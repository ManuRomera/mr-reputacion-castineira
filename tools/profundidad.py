#!/usr/bin/env python3
"""Primeros planos de las escenas: recorta los objetos que quedan delante de los personajes (mesas, barras, sofás, coches…)
para ponerlos como baldosa por encima de las fichas, de modo que las figuras queden «al otro lado» y tapadas en parte.
1) profundidad: mapa de profundidad de cada fondo con Depth Anything V2 (Hugging Face), en art_src/profundidad/<escena>.png
2) recorte: dentro de la zona marcada a mano para cada objeto se queda solo lo que está MÁS CERCA de la cámara que el suelo donde
   se pone a los personajes (punto de referencia), así el borde sigue la silueta real del objeto. Salida assets/primer-plano/<escena>.webp
   (tamaño de la escena, transparente salvo el objeto) y content/primer-plano.json.
Necesita el entorno «Trabajo CASTINEIRA/venv-profundidad» (torch, transformers, opencv, scipy).
Uso: venv/bin/python tools/profundidad.py profundidad|recorte|prueba [escena,…]"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

R = Path(__file__).resolve().parent.parent
ESC = R / "assets" / "escenas"
DEP = R / "art_src" / "profundidad"
OUT = R / "assets" / "primer-plano"
MOD = "mr-reputacion-castineira"

# escena -> lista de (zona [(x,y)…] en fracciones de la imagen, punto de suelo detrás del objeto (x,y), margen relativo)
PRIMER_PLANO = {
    "01-la-tormenta": [([(0.12, 0.72), (0.75, 0.72), (0.75, 1), (0.12, 1)], (0.60, 0.62), 0.05)],
    "02-el-pardo-claro": [([(0, 0.68), (0.14, 0.68), (0.64, 0.92), (0.64, 1), (0, 1)], (0.50, 0.74), 0.06)],
    "04-new-eden": [([(0, 0.36), (0.56, 0.40), (0.56, 1), (0, 1)], (0.60, 0.72), 0.04)],
    "05-almacen-ventilla": [([(0, 0.87), (0.46, 0.87), (0.46, 1), (0, 1)], (0.30, 0.84), 0.05),
                            ([(0.58, 0.82), (1, 0.82), (1, 1), (0.58, 1)], (0.75, 0.80), 0.05)],
    "06-despacho-fuencarral": [([(0, 0.58), (0.70, 0.60), (0.72, 1), (0, 1)], (0.62, 0.50), 0.06)],
    "07-hemeroteca": [([(0, 0.60), (0.74, 0.60), (0.74, 1), (0, 1)], (0.50, 0.55), 0.05)],
    "08-galerias-milan": [([(0, 0.40), (0.20, 0.40), (0.20, 0.58), (0.87, 0.58), (0.87, 1), (0, 1)], (0.70, 0.60), 0.05)],
    "09-despacho-ruben": [([(0, 0.45), (0.33, 0.45), (0.33, 0.58), (0.67, 0.58), (0.67, 0.74), (1, 0.74), (1, 1), (0, 1)], (0.75, 0.60), 0.05)],
    "10-joyeria-grassy": [([(0, 0.45), (0.42, 0.58), (0.42, 1), (0, 1)], (0.55, 0.70), 0.05),
                          ([(0.73, 0.55), (1, 0.45), (1, 1), (0.73, 1)], (0.60, 0.72), 0.05)],
    "11-recreativos": [([(0, 0.72), (0.22, 0.72), (0.22, 1), (0, 1)], (0.50, 0.75), 0.05),
                       ([(0.62, 0.60), (1, 0.54), (1, 1), (0.62, 1)], (0.50, 0.75), 0.05)],
    "12-casa-celador": [([(0, 0.58), (1, 0.58), (1, 1), (0, 1)], (0.72, 0.45), 0.04),
                        ([(0.45, 0.40), (0.69, 0.40), (0.69, 0.60), (0.45, 0.60)], (0.72, 0.45), 0.04),
                        ([(0.84, 0.44), (1, 0.44), (1, 0.60), (0.84, 0.60)], (0.72, 0.45), 0.04)],
    "13-chalet-los-molinos": [([(0, 0.60), (0.42, 0.62), (0.42, 1), (0, 1)], (0.50, 0.80), 0.05),
                              ([(0.90, 0.66), (1, 0.66), (1, 1), (0.90, 1)], (0.80, 0.80), 0.05)],
    "14-buhardilla": [([(0, 0.12), (0.30, 0.12), (0.30, 0.92), (0, 0.92)], (0.45, 0.55), 0.05),
                      ([(0.74, 0.20), (1, 0.20), (1, 0.85), (0.74, 0.85)], (0.60, 0.60), 0.05)],
    "15-pink-diamond": [([(0, 0.45), (0.44, 0.55), (0.44, 1), (0, 1)], (0.60, 0.74), 0.05),
                        ([(0.77, 0.66), (1, 0.66), (1, 1), (0.77, 1)], (0.65, 0.76), 0.05)],
    "16-cuartel-los-molinos": [([(0, 0.56), (0.79, 0.58), (0.79, 1), (0, 1)], (0.55, 0.50), 0.05)],
    "17-iglesia-los-molinos": [([(0.47, 0.60), (1, 0.60), (1, 1), (0.47, 1)], (0.45, 0.75), 0.05)],
    "18-venta-montero": [([(0.48, 0.52), (1, 0.48), (1, 1), (0.50, 1)], (0.38, 0.78), 0.05),
                         ([(0, 0.72), (0.27, 0.72), (0.27, 1), (0, 1)], (0.38, 0.78), 0.05)],
    "19-sanatorio": [([(0.04, 0.50), (0.47, 0.50), (0.47, 1), (0.04, 1)], (0.42, 0.60), 0.15)],
    "20-archivo-sanatorio": [([(0.67, 0.60), (1, 0.60), (1, 1), (0.67, 1)], (0.55, 0.82), 0.05)],
    "21-el-penta": [([(0, 0.55), (0.37, 0.60), (0.37, 1), (0, 1)], (0.60, 0.75), 0.05),
                    ([(0.40, 0), (0.48, 0), (0.48, 1), (0.40, 1)], (0.60, 0.75), 0.05),
                    ([(0.62, 0.62), (1, 0.60), (1, 1), (0.62, 1)], (0.60, 0.75), 0.05)],
    "22-anatomico-forense": [([(0.15, 0.50), (0.87, 0.50), (0.87, 0.97), (0.15, 0.97)], (0.50, 0.55), 0.05),
                             ([(0, 0.64), (0.38, 0.64), (0.38, 1), (0, 1)], (0.50, 0.55), 0.05)],
    "23-almudena": [([(0.60, 0.62), (1, 0.60), (1, 1), (0.60, 1)], (0.70, 0.68), 0.05)],
    "24-afrodita-films": [([(0, 0.42), (0.41, 0.58), (0.41, 1), (0, 1)], (0.50, 0.70), 0.05),
                          ([(0.66, 0.54), (1, 0.48), (1, 1), (0.66, 1)], (0.50, 0.70), 0.05)],
    "25-residencia-castineira": [([(0, 0.44), (0.34, 0.44), (0.34, 1), (0, 1)], (0.55, 0.72), 0.05),
                                 ([(0.81, 0.44), (1, 0.44), (1, 0.82), (0.81, 0.82)], (0.70, 0.74), 0.05),
                                 ([(0.25, 0.76), (1, 0.76), (1, 1), (0.25, 1)], (0.55, 0.72), 0.04)],
    "26-palacete-ruinas": [([(0, 0.74), (0.37, 0.74), (0.37, 1), (0, 1)], (0.45, 0.85), 0.06)],
    "27-carcosa-trono": [([(0, 0.38), (0.34, 0.38), (0.34, 1), (0, 1)], (0.50, 0.66), 0.10),
                         ([(0.60, 0.38), (1, 0.38), (1, 1), (0.60, 1)], (0.50, 0.66), 0.10)],
    "28-sueno-templo": [([(0, 0), (0.13, 0), (0.13, 1), (0, 1)], (0.50, 0.84), 0.05),
                        ([(0.87, 0), (1, 0), (1, 1), (0.87, 1)], (0.50, 0.84), 0.05)],
    "29-callejon-malasana": [([(0, 0.50), (0.33, 0.50), (0.33, 1), (0, 1)], (0.55, 0.75), 0.05),
                             ([(0.76, 0), (1, 0), (1, 1), (0.76, 1)], (0.55, 0.75), 0.05)],
}


def profundidad(solo=None):
    import torch
    from transformers import pipeline
    dev = "mps" if torch.backends.mps.is_available() else "cpu"
    pipe = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Base-hf", device=dev)
    DEP.mkdir(parents=True, exist_ok=True)
    for f in sorted(ESC.glob("*.webp")):
        if solo and f.stem not in solo: continue
        im = Image.open(f).convert("RGB")
        d = pipe(im)["predicted_depth"]
        d = torch.nn.functional.interpolate(d[None] if d.dim() == 3 else d[None, None], size=im.size[::-1], mode="bicubic")[0, 0].cpu().numpy()
        d = (d - d.min()) / (d.max() - d.min() + 1e-9)
        Image.fromarray((d * 65535).astype(np.uint16)).save(DEP / f"{f.stem}.png")
        print("profundidad", f.stem, flush=True)


def mascara(img):
    import cv2
    sys.path.insert(0, str(R / "tools")); import perspectiva as P
    from scipy import ndimage
    d = np.asarray(Image.open(DEP / f"{img}.png")).astype(np.float32) / 65535.0
    H, W = d.shape
    total = np.zeros((H, W), bool)
    for zona, ref, margen in PRIMER_PLANO[img]:
        poly = np.zeros((H, W), np.uint8)
        cv2.fillPoly(poly, [np.array([[x * W, y * H] for x, y in zona], np.int32)], 1)
        # ref: los pies del personaje que queda detrás (o None = el punto de colocación más lejano de la escena). Se mide el suelo
        # justo ahí: todo lo que esté más cerca le tapa; el suelo de delante queda por debajo de sus pies y no le estorba.
        if ref is None: ref = min(P.PERSPECTIVA[img][2], key=lambda a: a[1])
        rx, ry = int(ref[0] * W), int(ref[1] * H)
        suelo = float(np.median(d[max(0, ry - 6):ry + 2, max(0, rx - 10):rx + 10]))
        cerca = d > suelo + margen          # Depth Anything: valor alto = cerca
        m = (poly > 0) & cerca
        m = ndimage.binary_opening(m, iterations=2)
        m = ndimage.binary_closing(m, iterations=4)
        m = ndimage.binary_fill_holes(m)
        lab, n = ndimage.label(m)            # fuera las islas pequeñas
        if n:
            tam = ndimage.sum(m, lab, range(1, n + 1))
            m = np.isin(lab, 1 + np.where(tam > 0.004 * H * W)[0])
        total |= m
    return total


def recorte(solo=None):
    OUT.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for img in PRIMER_PLANO:
        if solo and img not in solo:
            if (OUT / f"{img}.webp").exists(): rutas[img] = f"modules/{MOD}/assets/primer-plano/{img}.webp"
            continue
        m = mascara(img)
        a = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
        im = Image.open(ESC / f"{img}.webp").convert("RGBA"); im.putalpha(a)
        im.save(OUT / f"{img}.webp", "WEBP", quality=88, method=6)
        rutas[img] = f"modules/{MOD}/assets/primer-plano/{img}.webp"
        print("recorte", img, f"{m.mean() * 100:.1f} % de la imagen", flush=True)
    json.dump(rutas, open(R / "content" / "primer-plano.json", "w"), ensure_ascii=False, indent=1)


def prueba(carpeta, solo=None):
    """Composición de control: fondo, figuras en los puntos de colocación (con la perspectiva de Dirección) y el primer plano encima;
    a la derecha, el recorte sobre gris."""
    sys.path.insert(0, str(R / "tools")); import perspectiva as P
    out = Path(carpeta); out.mkdir(parents=True, exist_ok=True)
    figs = ["carrasco", "clara", "nino", "gordo", "rubio"]
    for img in PRIMER_PLANO:
        if solo and img not in solo: continue
        bg = Image.open(ESC / f"{img}.webp").convert("RGBA"); W, H = bg.size
        for i, (x, y) in enumerate(sorted(P.PERSPECTIVA[img][2], key=lambda a: a[1])):
            f = Image.open(R / "assets" / "actores" / "figuras" / f"{figs[i % 5]}.webp").convert("RGBA")
            f = f.crop(f.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox())
            h = max(10, round(P.alto(img, x, y) * H)); w = round(f.width * h / f.height)
            bg.alpha_composite(f.resize((w, h)), (round(x * W - w / 2), round(y * H - h)))
        fg = Image.open(OUT / f"{img}.webp").convert("RGBA")
        bg.alpha_composite(fg)
        gris = Image.new("RGBA", (W, H), (90, 140, 90, 255)); gris.alpha_composite(fg)
        hoja = Image.new("RGB", (1920, 540)); hoja.paste(bg.convert("RGB").resize((960, 540)), (0, 0)); hoja.paste(gris.convert("RGB").resize((960, 540)), (960, 0))
        hoja.save(out / f"{img}.png")


if __name__ == "__main__":
    accion = sys.argv[1]; solo = sys.argv[2].split(",") if len(sys.argv) > 2 and accion != "prueba" else None
    if accion == "profundidad": profundidad(solo)
    elif accion == "recorte": recorte(solo)
    else: prueba(sys.argv[2], sys.argv[3].split(",") if len(sys.argv) > 3 else None)
