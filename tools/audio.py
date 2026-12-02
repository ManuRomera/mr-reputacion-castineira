#!/usr/bin/env python3
"""Banda sonora de MR- La reputación del señor Castiñeira, a partir de una biblioteca libre (ver NOTICE.md):
música de Chris Zabriskie (CC BY 4.0, discos completos del Internet Archive) y efectos CC0 de Freesound.
Obras completas (nunca bucles cortos): se quita la cola, se cierra el bucle a compás con fundido circular y se normaliza a -26 LUFS.
Las de más de 10 min se acortan en un punto parecido al de arranque (Foundry solo carga en búfer las de ≤10 min).
Fuentes en «Trabajo CASTINEIRA/audio-fuentes» (zabriskie/*.mp3, freesound/*).
Uso: python3 tools/audio.py [clave ...]"""
import json, subprocess, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parent.parent
SRC = Path("/Volumes/Datos_Dock/FoundryVTT/Trabajo CASTINEIRA/audio-fuentes")
OUT = R / "assets" / "audio"
SR = 48000
CINTA = "highpass=f=40,lowpass=f=15000,acompressor=threshold=-20dB:ratio=2:attack=15:release=250"
MAX = 570  # s

Z = "zabriskie/"
# clave -> (archivo, título de la obra, disco)
MUSICA = {
    "tema-madrid-1986": ("UVP_07_-_Undercover_Vampire_Policeman.mp3", "Undercover Vampire Policeman", "Undercover Vampire Policeman"),
    "la-tormenta": ("04_-_Cylinder_Four.mp3", "Cylinder Four", "Cylinders"),
    "el-despacho": ("02_-_What_Does_Anybody_Know_About_Anything.mp3", "What Does Anybody Know About Anything", "Direct to Video"),
    "calabozos": ("UVP_04_-_NirvanaVEVO.mp3", "NirvanaVEVO", "Undercover Vampire Policeman"),
    "barra-de-bar": ("UVP_02_-_John_Stockton_Slow_Drag.mp3", "John Stockton Slow Drag", "Undercover Vampire Policeman"),
    "el-ring": ("05_-_But_Enough_About_Me_Bill_Paxton.mp3", "But Enough About Me, Bill Paxton", "Direct to Video"),
    "hemeroteca": ("03_-_I_Need_to_Start_Writing_Things_Down.mp3", "I Need to Start Writing Things Down", "The Dark Glow of the Mountains"),
    "galerias-milan": ("UVP_05_-_The_49th_Street_Galleria.mp3", "The 49th Street Galleria", "Undercover Vampire Policeman"),
    "recreativos": ("05_-_Air_Hockey_Saloon.mp3", "Air Hockey Saloon", "Vendaface"),
    "casa-del-celador": ("02_-_Cylinder_Two.mp3", "Cylinder Two", "Cylinders"),
    "la-sierra": ("04_-_The_House_Glows_With_Almost_No_Help.mp3", "The House Glows With Almost No Help", "The Dark Glow of the Mountains"),
    "pink-diamond": ("UVP_01_-_The_Temperature_of_the_Air_on_the_Bow_of_the_Kaleetan.mp3", "The Temperature of the Air on the Bow of the Kaleetan", "Undercover Vampire Policeman"),
    "venta-montero": ("08_-_That_Hopeful_Future_Is_All_Ive_Ever_Known.mp3", "That Hopeful Future Is All I've Ever Known", "Music from Neptune Flux"),
    "iglesia": ("02_-_Brethren_Arise.mp3", "Brethren Arise", "The Dark Glow of the Mountains"),
    "sanatorio": ("05_-_I_Am_Running_Down_the_Long_Hallway_of_Viewmont_Elementary.mp3", "I Am Running Down the Long Hallway of Viewmont Elementary", "I Am a Man Who Will Fight for Your Honor"),
    "el-penta": ("04_-_I_Want_to_Fall_in_Love_on_Snapchat.mp3", "I Want to Fall in Love on Snapchat", "Direct to Video"),
    "anatomico-forense": ("01_-_The_Theatrical_Poster_for_Poltergeist_III.mp3", "The Theatrical Poster for Poltergeist III", "Vendaface"),
    "almudena": ("06_-_God_Be_With_You_Till_We_Meet_Again.mp3", "God Be With You Till We Meet Again", "Direct to Video"),
    "afrodita-films": ("01_-_Direct_to_Video.mp3", "Direct to Video", "Direct to Video"),
    "residencia-castineira": ("03_-_Your_Mothers_Daughter.mp3", "Your Mother's Daughter", "Music from Neptune Flux"),
    "el-palacete": ("01_-_The_Dark_Glow_of_the_Mountains.mp3", "The Dark Glow of the Mountains", "The Dark Glow of the Mountains"),
    "carcosa": ("02_-_Mario_Bava_Sleeps_In_a_Little_Later_Than_He_Expected_To.mp3", "Mario Bava Sleeps In a Little Later Than He Expected To", "Vendaface"),
    "el-sueno": ("05_-_Oxygen_Garden.mp3", "Oxygen Garden", "Divider"),
    "epilogo": ("07_-_Its_Always_Too_Late_to_Start_Over.mp3", "It's Always Too Late to Start Over", "Direct to Video"),
    "calles-de-madrid": ("01_-_Heliograph.mp3", "Heliograph", "Divider"),
    # motivos (MR- Dirección)
    "motivo-investigacion": ("05_-_To_Hide_Their_Secrets.mp3", "To Hide Their Secrets", "Music from Neptune Flux"),
    "motivo-tension": ("UVP_03_-_Theres_Probably_No_Time.mp3", "There's Probably No Time", "Undercover Vampire Policeman"),
    "motivo-persecucion": ("03_-_I_Am_Running_with_Temporary_Success_from_a_Monstrous_Vacuum_in_Pursuit.mp3",
                           "I Am Running with Temporary Success from a Monstrous Vacuum in Pursuit", "I Am a Man Who Will Fight for Your Honor"),
    "motivo-mitos": ("07_-_Cylinder_Seven.mp3", "Cylinder Seven", "Cylinders"),
    "motivo-desposeidos": ("01_-_Stories_About_the_World_That_Once_Was.mp3", "Stories About the World That Once Was", "Music from Neptune Flux"),
    "motivo-melancolia": ("03_-_There_Are_Many_Different_Kinds_of_Love.mp3", "There Are Many Different Kinds of Love", "Vendaface"),
    "motivo-pelea": ("03_-_CGI_Snake.mp3", "CGI Snake", "Divider"),
}
# Ambientes en bucle (Freesound CC0): clave -> archivo
AMBIENTES = {"tormenta": "tormenta.ogg", "lluvia": "lluvia.ogg", "estatica": "estatica-larga.ogg", "organillo": "organillo.ogg",
             "tragaperras": "tragaperras.mp3", "gentio-bar": "murmullo.ogg", "fluorescente": "fluorescente.mp3", "neon": "neon.ogg",
             "gentio-combate": "gentio.ogg"}
# Efectos sueltos: clave -> archivo
EFECTOS = {"telefono": "telefono.ogg", "contestador": "contestador.ogg", "maquina-escribir": "maquina-escribir.ogg", "vhs": "vhs.ogg",
           "polaroid": "polaroid.ogg", "campanas": "campanas.ogg", "golpes-puerta": "golpes-puerta.ogg", "coche": "coche.ogg",
           "campana-ring": "campana-ring.ogg", "disparo": "disparo.ogg", "amartillar": "amartillar.mp3", "latido": "latido.mp3",
           "sirena": "sirenas-guardia.ogg", "radio-policia": "radio.mp3", "cristal": "cristal.ogg", "punetazo": "punetazo.mp3",
           "estatica-tv": "estatica.ogg"}


def lee(ruta):
    cmd = ["ffmpeg", "-v", "error", "-i", str(ruta), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


def sin_cola(x, umbral=-50):
    e = np.abs(x).max(axis=1); s = np.where(e > 10 ** (umbral / 20))[0]
    return x[s[0]: s[-1] + 1] if len(s) else x


def corte(x, n, ini_max=25, fin_desde=None):
    """Punto de cierre c y arranque s0 con envolventes parecidas (para que el fundido circular no descuadre el pulso)."""
    from numpy.lib.stride_tricks import sliding_window_view as ventanas
    h = SR // 100; mono = x.mean(axis=1); L = len(mono) // h * h
    env = np.sqrt(np.add.reduceat(mono[:L] ** 2, np.arange(0, L, h)) / h)
    m = 2 * n // h
    norm = lambda W: (W - W.mean(axis=-1, keepdims=True)) / (W.std(axis=-1, keepdims=True) + 1e-9)
    c0 = fin_desde if fin_desde is not None else max(m + ini_max * 100, len(env) - 4500)
    W = norm(ventanas(env[c0:c0 + 6000], m)); S = norm(ventanas(env[: ini_max * 100 + m], m)[::10])
    Rm = S @ W.T / m; Rm[0] += 0.05
    a, b = np.unravel_index(np.argmax(Rm), Rm.shape)
    return a * 10 * h, (c0 + b) * h, float(Rm[a, b])


def bucle(x, xf):
    n = int(xf * SR); t = np.linspace(0, np.pi / 2, n)[:, None]
    return np.concatenate([x[-n:] * np.cos(t) + x[:n] * np.sin(t), x[n:-n]])


def escribe(x, destino, lufs, br, filtro=CINTA):
    destino.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-af", f"{filtro},loudnorm=I={lufs}:TP=-2:LRA=11", "-ar", "48000", "-c:a", "libopus", "-b:a", br, str(destino)],
                   input=x.astype(np.float32).tobytes(), check=True)
    print("hecho", destino.relative_to(R), f"{len(x) / SR:.0f} s")


def musica(clave):
    x = sin_cola(lee(SRC / Z / MUSICA[clave][0]))
    x = x[: len(x) - int(4 * SR)]                     # fuera el final con ritardando
    n = int(3 * SR)
    fin = int((MAX - 45) * 100) if len(x) / SR > MAX else None   # cerrar antes de los 10 min
    s0, c, r = corte(x, n, fin_desde=fin)
    t = np.linspace(0, np.pi / 2, n)[:, None]
    y = np.concatenate([x[c:c + n] * np.cos(t) + x[s0:s0 + n] * np.sin(t), x[s0 + n:c]])
    print(f"  {clave}: {s0 / SR:.1f}–{c / SR:.1f} s de {len(x) / SR:.0f} s (parecido {r:.2f})")
    escribe(y, OUT / "musica" / f"{clave}.ogg", -26, "112k")


def ambiente(clave):
    x = sin_cola(lee(SRC / "freesound" / AMBIENTES[clave]))
    x = x[: int(min(len(x) / SR, 240) * SR)]
    escribe(bucle(x, 4.0), OUT / "ambientes" / f"{clave}.ogg", -30, "80k", "highpass=f=30")


def efecto(clave):
    x = sin_cola(lee(SRC / "freesound" / EFECTOS[clave]), -55)
    x = x[: int(min(len(x) / SR, 20) * SR)].copy()
    n = int(0.15 * SR); x[-n:] *= np.linspace(1, 0, n)[:, None]
    escribe(x, OUT / "efectos" / f"{clave}.ogg", -18, "80k", "highpass=f=30")


def creditos():
    """Créditos de la banda sonora para NOTICE y el diario."""
    fs = {}
    for ln in (SRC / "freesound" / "lista.txt").read_text().splitlines():
        p = ln.split(" ", 3)
        if len(p) >= 3: fs[p[0]] = (p[1].split("_")[0], p[2].replace("%20", " "), p[3] if len(p) > 3 else "")
    out = {"musica": [{"clave": k, "titulo": v[1], "disco": v[2]} for k, v in MUSICA.items()], "freesound": []}
    for k, f in {**AMBIENTES, **EFECTOS}.items():
        base = Path(f).stem
        if base in fs: out["freesound"].append({"clave": k, "id": fs[base][0], "autor": fs[base][1], "titulo": fs[base][2]})
    (R / "content").mkdir(exist_ok=True)
    json.dump(out, open(R / "content" / "creditos-audio.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    claves = sys.argv[1:] or (list(MUSICA) + [f"amb:{k}" for k in AMBIENTES] + [f"sfx:{k}" for k in EFECTOS])
    for k in claves:
        if k.startswith("amb:"): ambiente(k[4:])
        elif k.startswith("sfx:"): efecto(k[4:])
        else: musica(k)
    creditos()
