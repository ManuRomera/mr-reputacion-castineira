#!/usr/bin/env python3
"""Arte propio de MR- La reputación del señor Castiñeira.
Escenas vacías 16:9 y figuras de cuerpo entero con alfa (de cada figura salen retrato y ficha redonda).
Genera con Codex CLI (image_gen), reanudable: salta lo que ya está en art_src/raw.
Uso: python3 tools/arte.py gen [--only a,b] [--jobs 2]   |   python3 tools/arte.py post [--only a,b]"""
import argparse, hashlib, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

R = Path(__file__).resolve().parent.parent
RAW = R / "art_src" / "raw"
sys.path.insert(0, "/Volumes/Datos_Dock/FoundryVTT/Trabajo LOGO/marca")

ESTILO = ("Art direction for the whole series: gritty neo-noir illustration set in Madrid, Spain, July 1986. Grainy 35 mm film still look, "
          "stifling summer heat, sodium-vapour orange street light, deep shadows, muted desaturated palette with sickly ochre-yellow accents "
          "(the King in Yellow), painterly realism like a Spanish 'cine quinqui' crime film crossed with cosmic horror. Period-accurate 1986 Spanish "
          "details (Seat cars, Formica, tobacco smoke, posters without legible text). One coherent style across the series. "
          "Do not draw any readable text, letters, numbers, logos or watermarks.")

# Escenas: lugares VACÍOS (sin personas ni siluetas). id -> descripción
ESCENAS = {
    "00-portada": "Night view down the Gran Vía of Madrid in 1986 from a rooftop, wet asphalt after a summer storm, neon glow, a faint pale yellow crescent sigil formed by clouds over the city, empty rooftop in foreground.",
    "01-la-tormenta": "Small cheap Madrid apartment at 2 a.m. during a summer thunderstorm: worn sofa, old CRT television glowing with static, VHS player, a used syringe and a belt on the coffee table, lightning through the window, sweat-damp heat. Empty room.",
    "02-el-pardo-claro": "Early morning grove by the Manzanares river in the El Pardo woods: a huge old oak, freshly disturbed muddy earth at its roots after a storm, police tape, mist. No people, no body.",
    "03-calabozos": "Police station holding cell in central Madrid, 1986: tiled walls with scratches, metal bench, barred door, bloodstains on the floor, flickering fluorescent tube. Empty.",
    "04-new-eden": "Seedy cocktail bar near calle Atocha at early evening: long bar with a grimy rag, red velvet booth in the back with a brandy glass and a whisky glass, smoke haze, dim pink lamps. Nobody present.",
    "05-almacen-ventilla": "Abandoned animal-feed warehouse in La Ventilla at midnight turned into an illegal boxing venue: improvised ring with sagging ropes under a single hanging lamp, crates, a chalkboard, cigarette smoke. Empty, before the crowd.",
    "06-despacho-fuencarral": "Tiny half-furnished detective office on a third floor of an old building on calle Fuencarral, 1986: metal filing cabinet, desk with an Olivetti typewriter, lamp and a telephone with answering machine, paint buckets, window over the street and a café opposite. Empty.",
    "07-hemeroteca": "Magazine and newspaper archive in Madrid: towering shelves of bound gossip magazines and newspapers, reading table with a green lamp, dust in the light shafts. Empty.",
    "08-galerias-milan": "Executive offices of a luxury fashion department store in an art-deco building on the Gran Vía, 1986: secretary's desk with an electric typewriter, glass partitions, fashion sketches on the walls, mannequins, view of the Gran Vía. Empty.",
    "09-despacho-ruben": "Austere, obsessively tidy executive office of a fashion magnate: a large portrait painting on the wall swung open to reveal a wall safe, dark wood desk, venetian blinds. Empty.",
    "10-joyeria-grassy": "Elegant old jewellery shop in Madrid: glass display cases with gold pieces, velvet trays, brass scales, a workshop door in the back. Empty.",
    "11-recreativos": "Arcade hall in the Tetuán district, 1986: rows of glowing arcade cabinets and slot machines, a pinball, cigarette butts on the floor, neon. Empty.",
    "12-casa-celador": "Squalid small apartment of a heroin addict in Tetuán by day: chaos, magazines cut up for ransom-note letters, glue, Polaroid photos, a VHS tape, a television showing snow. Nobody in it.",
    "13-chalet-los-molinos": "Detached family chalet in a faded 1960s urbanisation near Los Molinos in the Madrid mountains, summer afternoon, pine trees, overgrown garden, front door ajar. Empty.",
    "14-buhardilla": "Dusty windowless attic reached by a folding wooden ladder: a single bare bulb, piles of old furniture, boxes and suitcases, a small safe at the far end, a dust-free sports bag on some boxes, two trails of footprints in the dust. Empty.",
    "15-pink-diamond": "Hostess bar in 1986 Madrid at night: pink neon diamond shape above the door, red booths, mirrored bar, a back corridor with curtains, smoky. Empty.",
    "16-cuartel-los-molinos": "Small Guardia Civil barracks office in a mountain village, 1986: old wooden desk, Spanish flag, typewriter, rifle rack, filing boxes. Empty.",
    "17-iglesia-los-molinos": "Interior of a stone village church in the Sierra de Guadarrama: wooden pews, candles, sacristy door with parish registers on a table. Empty.",
    "18-venta-montero": "Roadside inn on the mountain road outside Los Molinos: cosy bar with a long zinc counter, stuffed animal heads, old framed photographs, tables with checked cloths. Empty.",
    "19-sanatorio": "Former tuberculosis sanatorium in the pine forests of the Madrid sierra turned decaying psychiatric hospital: long institutional corridor with peeling paint, wheelchairs, barred windows onto pines, hard daylight. Empty.",
    "20-archivo-sanatorio": "Basement archive of an old psychiatric hospital: metal shelves with patient files, an index card cabinet, a single lamp, damp. Empty.",
    "21-el-penta": "Small music club in Malasaña, heart of the Movida madrileña, 1986: tiny stage with amplifiers, a bar wall covered in photographs, dance floor, coloured lights. Empty.",
    "22-anatomico-forense": "Forensic institute morgue in Madrid: mustard-yellow tiled walls, humming fluorescent tube, metal autopsy table with a sheet, instrument tray, refrigerated drawers. No body visible.",
    "23-almudena": "Almudena cemetery in Madrid at dusk: rows of niches and family pantheons, cypresses, withered flowers. Empty.",
    "24-afrodita-films": "Converted ground-floor flat used as an adult-film production company in 1986 Madrid: reception with plastic plants and a small sofa, editing desk with VHS decks and a monitor, studio lights around a bed. Empty.",
    "25-residencia-castineira": "Luxury villa interior in a gated urbanisation north of Madrid: sober elegant living room, drinks cabinet, ashtray with lipstick-stained cigarettes, staircase, closed bedroom door. Empty.",
    "26-palacete-ruinas": "Burned-out ruined small palace in the El Pardo woods under a waxing moon: collapsed roof, fallen statues in a dead garden, a broken stone wall, sickly yellow glow from the attic. Empty.",
    "27-carcosa-trono": "Throne room of Carcosa: golden decadent hall open to a sky with twin suns, strange moons and black stars over the cloudy lake of Hali, six white-and-pink marble statues of women in agony forming a ring around a portal, an empty golden throne with an ochre cape. No living people.",
    "28-sueno-templo": "Dream church of white marble and gold with three columns on each side and a vault painted with an unknown starry sky, a small glass coffin on the altar, a hurdy-gurdy barrel organ in a corner. Empty.",
    "29-callejon-malasana": "Night alley in Malasaña, Madrid 1986: graffiti, overflowing bins, used syringes, a phone booth, steam, faint yellow light from above. Empty.",
}

# Figuras (cuerpo entero, fondo transparente). id -> descripción
FIGURAS = {
    "carrasco": "Jesús 'el Zorro' Carrasco, 47-year-old former Francoist political-police interrogator now crime reporter, short and wiry, dyed black hair, sad eyes, thin half smile, cheap grey suit, holding a hip flask and a cigarette.",
    "nino": "Roberto 'el Niño' López, 29-year-old ex-cop boxer, tall and heavy, dark hair, dead tired eyes, bruised knuckles, leather jacket over a tank top, boxer's stance.",
    "chiqui": "'la Chiqui' López, 29-year-old Spanish woman ex-cop turned full-contact kickboxer, tall and strong, dark hair, tired eyes, taped hands, leather jacket, 1986.",
    "rubio": "Alberto 'el Rubio' Temprado, 38-year-old small-time Madrid thief and getaway driver, tall and very skinny, blond hair, baggy eyes, denim jacket, flick knife, car keys in hand.",
    "mechas": "'la Mechas' Temprado, 38-year-old Spanish woman small-time thief and getaway driver, skinny, bleached highlighted hair, baggy eyes, denim jacket, car keys in hand.",
    "gordo": "Comisario Gregorio Silvestre 'el Gordo', 65, heavy man in an expensive tailored suit, dyed black thinning hair and dyed bushy moustache, reading glasses, big rough hands, golden cigarette case.",
    "clara": "Clara Castiñeira, 50, slim elegant Spanish woman, blonde bob, light make-up, cold gaze, sober fitted black designer dress, pearl necklace, cigarette in hand.",
    "ruben": "Rubén Castiñeira after the ritual: thin 46-year-old man with slumped shoulders in a long ochre cape and a pure gold crown, his face a waxy mass of tentacles and protuberances, cosmic horror.",
    "frutos": "Comisario Agustín Frutos, 40s, arrogant Spanish police commissioner, perfect shave, slicked-back gelled brown hair, flashy expensive suit, contemptuous look.",
    "hombre-frutos": "Plain-clothes Spanish national police inspector in 1986, moustache, leather jacket, holstered pistol, police baton.",
    "manco": "Osvaldo 'el Manco' Jiménez, Madrid crime lord, rat-like face, crooked dirty teeth, greasy comb-over, ill-fitting brown flannel suit and loose tie, a stump instead of a left hand.",
    "chico-manco": "Steroid-pumped gym thug working for a Madrid pimp, 1986, tracksuit jacket, gold chain, mullet hair, cracking his knuckles.",
    "mikel": "Mikel Goikotxea alias Michele Goicoccini, 45, once-dapper porn film director now catatonic, colourful expensive suit dishevelled, blond brilliantined hair with white streaks and bald patches, thin moustache, dead stare.",
    "gines": "Comisario Ginés Tárrega, homicide chief, tall broad-shouldered honest cop in his 40s, moustache, greying temples, raincoat over a suit, firm stance.",
    "desposeido": "Dispossessed heroin addict in a trance, 1986 Madrid, emaciated youth in dirty clothes, violet blotches and weeping sores on the skin, blank eyes rolled up, flick knife.",
    "servidor": "Servant of the King in Yellow, a winged star-steed: hybrid of crow, mole, vulture, ant and decomposed human, leathery wings, cosmic horror creature.",
    "tentaculos": "Tentacles of Hastur: a writhing mass of huge waxy ochre tentacles with lamprey mouths rising from a rift, cosmic horror creature.",
    "dalmiro": "Dalmiro Lagares, 36, psychiatric orderly and heroin addict, thin with strong arms, aquiline nose, longish curly dark hair, week-old beard, hollow eyes, striped shirt, camera around the neck.",
    "juan-carlitos": "'Juan Carlitos' Jorge Portugués, 42, former private eye now asylum inmate, hospital pyjamas, scars from a fall, wild hair, paper crown made from a newspaper, haunted eyes.",
    "ernesto": "Ernesto Almendral, 71, loyal old manager of a fashion store, impeccable three-piece suit, white hair, gentle tired face.",
    "gervasio": "Gervasio Montero, 45, owner of a mountain roadside inn, burly, apron over a short-sleeved shirt, grieving angry eyes.",
    "sara": "Sara Campoamor, 16, thin pale aspiring actress from Soria in Madrid's Movida, black hair, punk-pop 1986 clothes, hopeful expression.",
    "gamez": "Benito Gámez, 43, former jewellery buyer, nervous man in a modest suit, old scars on his hands.",
    "alambres": "'la Alambres' Adela Ocaña, 15, quinqui girl street dealer in 1986 Madrid, wiry, tight jeans, denim jacket, defiant look.",
    "navalon": "Doctora Jacinta Navalón, 57, director of a psychiatric sanatorium, white coat, grey bun, glasses on a chain.",
    "maria": "María Ulloa, 37, brainwashed maid of a rich family, black maid uniform with white apron, empty obedient stare.",
}

TAM = {"escena": "1536x1024", "figura": "1024x1536"}


def lista():
    return [("escena", k, v) for k, v in ESCENAS.items()] + [("figura", k, v) for k, v in FIGURAS.items()]


def valida(p, size):
    try: w, h = Image.open(p).size
    except Exception: return False
    rw, rh = map(int, size.split("x"))
    return min(w, h) >= 900 and abs(w / h - rw / rh) < 0.15


def uno(tipo, clave, desc, modelo):
    out = f"art_src/raw/{tipo}-{clave}.png"; size = TAM[tipo]
    if tipo == "escena":
        extra = " EMPTY location: absolutely no characters, no people, no bodies, no silhouettes of people."
    else:
        extra = " Full body, standing, whole figure visible from head to feet, isolated on a fully transparent background (real alpha channel), no floor, no shadow plane."
    prompt = (f"Usa tu herramienta de generación de imágenes para crear UNA sola imagen, tamaño {size}. Descripción: {desc} {ESTILO}{extra}\n"
              f"Después copia EL PNG QUE TU HERRAMIENTA ACABA DE DEVOLVER EN ESTA SESIÓN (usa su ruta exacta; nunca busques el archivo más reciente "
              f"de la carpeta, puede ser de otra sesión) a {out}. No generes más de una imagen ni modifiques otros archivos.")
    t0 = time.time(); r = None
    for _ in range(2):
        r = subprocess.run(["codex", "exec", "-m", modelo, "-c", 'model_reasoning_effort="low"', "--skip-git-repo-check", "-s", "workspace-write", prompt],
                           cwd=R, capture_output=True, text=True, timeout=900, stdin=subprocess.DEVNULL)
        p = R / out
        if p.exists() and not valida(p, size): p.unlink()
        if p.exists(): return f"OK  {tipo}-{clave} {time.time() - t0:.0f}s"
    return f"ERR {tipo}-{clave} {(r.stdout + r.stderr)[-200:]}".replace("\n", " ")


def gen(a):
    RAW.mkdir(parents=True, exist_ok=True)
    only = set(a.only.split(",")) if a.only else None
    todo = [t for t in lista() if (not only or t[1] in only) and not (RAW / f"{t[0]}-{t[1]}.png").exists()]
    print("pendientes:", len(todo), flush=True)
    with ThreadPoolExecutor(a.jobs) as ex:
        for res in ex.map(lambda t: uno(*t, a.modelo), todo): print(res, flush=True)
    h = {}
    for f in sorted(RAW.iterdir()): h.setdefault(hashlib.md5(f.read_bytes()).hexdigest(), []).append(f.name)
    for fs in h.values():
        if len(fs) > 1: print("DUPLICADOS:", fs)


# ---------- posproceso ----------
def guarda(im, rel, q=86):
    p = R / "assets" / rel; p.parent.mkdir(parents=True, exist_ok=True); im.save(p, "WEBP", quality=q, method=6)


def recorta_alfa(im):
    bb = im.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox()
    return im.crop(bb) if bb else im


def sin_fondo(im):
    """Si Codex no devolvió alfa real, quita un fondo liso por inundación desde las esquinas."""
    if im.getchannel("A").getextrema()[0] < 250: return im
    rgb = im.convert("RGB"); w, h = rgb.size
    base = Image.new("RGB", (w + 2, h + 2), rgb.getpixel((0, 0))); base.paste(rgb, (1, 1))
    ImageDraw.floodfill(base, (0, 0), (255, 0, 255), thresh=40)
    fondo = Image.eval(ImageChops.difference(base, Image.new("RGB", base.size, (255, 0, 255))).convert("L"), lambda v: 0 if v < 8 else 255)
    im.putalpha(fondo.crop((1, 1, w + 1, h + 1))); return im


def figura(im, lado=1024, visible=0.96, pie=0.02):
    import marca
    alto = round(lado * visible); ancho = round(im.width * alto / im.height)
    if ancho > lado: ancho, alto = lado, round(im.height * lado / im.width)
    im = im.resize((ancho, alto), Image.LANCZOS); out = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    out.alpha_composite(im, ((lado - ancho) // 2, round(lado * (1 - pie)) - alto)); return marca.hombro(out)


def redondo(cab, lado=400):
    s = min(cab.size); cab = cab.crop(((cab.width - s) // 2, 0, (cab.width + s) // 2, s)).resize((lado, lado), Image.LANCZOS)
    fondo = Image.new("RGBA", (lado, lado), (34, 28, 20, 255)); fondo.alpha_composite(cab)
    m = Image.new("L", (lado, lado), 0); ImageDraw.Draw(m).ellipse((2, 2, lado - 3, lado - 3), fill=255)
    out = Image.new("RGBA", (lado, lado), (0, 0, 0, 0)); out.paste(fondo, (0, 0), m)
    ImageDraw.Draw(out).ellipse((4, 4, lado - 5, lado - 5), outline=(214, 170, 60, 255), width=8); return out


def post(a):
    import marca
    only = set(a.only.split(",")) if a.only else None
    for tipo, clave, _ in lista():
        if only and clave not in only: continue
        raw = RAW / f"{tipo}-{clave}.png"
        if not raw.exists(): continue
        im = Image.open(raw).convert("RGBA")
        if tipo == "escena":
            w, h = im.size; nh = round(w * 9 / 16); y0 = (h - nh) // 2
            im = im.crop((0, y0, w, y0 + nh)).convert("RGB").resize((2560, 1440), Image.LANCZOS)
            guarda(marca.esquina(im), f"escenas/{clave}.webp", 84)
            guarda(im.resize((400, 225), Image.LANCZOS), f"escenas/thumbs/{clave}.webp", 80)
        else:
            fig = recorta_alfa(sin_fondo(im))
            guarda(figura(fig), f"actores/figuras/{clave}.webp", 88)
            cab = fig.crop((0, 0, fig.width, min(fig.height, int(fig.width * 0.95))))
            ret = Image.new("RGBA", (512, 512), (40, 33, 24, 255)); c = cab.copy(); c.thumbnail((512, 512))
            ret.alpha_composite(c, ((512 - c.width) // 2, 0)); guarda(marca.esquina(ret.convert("RGB")), f"actores/retratos/{clave}.webp")
            guarda(marca.discreta(redondo(cab), 329, 329, 17, contraste=.22), f"actores/tokens/{clave}.webp")
        print("hecho", tipo, clave)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("accion", choices=["gen", "post"]); ap.add_argument("--only")
    ap.add_argument("--jobs", type=int, default=2); ap.add_argument("--modelo", default="gpt-6.1-sol")
    a = ap.parse_args(); gen(a) if a.accion == "gen" else post(a)
