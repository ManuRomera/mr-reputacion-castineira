#!/usr/bin/env python3
"""Construye la aventura de MR- La reputación del señor Castiñeira para CoC7 (Foundry v13-v14):
  _data/aventura.json          Adventure (diarios con el libro y tiradas enlazadas, actores, objetos, escenas, listas de audio)
  content/direccion-es.json    paquete de MR- Dirección (música, efectos, figuras y ayudas por escena; motivos; relojes; hitos)
Entradas: content/libro.json (tools/texto.py), tools/datos.py, tools/ayudas.py, assets/ (tools/arte.py, tools/audio.py).
Uso: python3 tools/foundry.py   y después   node scripts/build.mjs"""
import hashlib, html, json, re, shutil, sys
from pathlib import Path
from PIL import Image

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "tools")); sys.path.insert(0, "/Volumes/Datos_Dock/FoundryVTT/Trabajo LOGO/marca")
import marca  # noqa: E402
from datos import ACTORES, BASE, hab_info, TOMOS, OBJETOS, ITEM_ICONO  # noqa: E402
from ayudas import AYUDAS  # noqa: E402
import perspectiva  # noqa: E402

MOD = "mr-reputacion-castineira"
TITULO = "MR- La reputación del señor Castiñeira"
VERSION = json.loads((R / "module.json").read_text())["version"] if (R / "module.json").exists() else "1.0.0"
A = lambda rel: f"modules/{MOD}/assets/{rel}"
LIBRO = json.load(open(R / "content" / "libro.json"))
CREDITOS = json.load(open(R / "content" / "creditos-audio.json"))
ALF = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


def fid(clave):
    n = int(hashlib.sha256(f"{MOD}:{clave}".encode()).hexdigest(), 16); s = ""
    for _ in range(16): n, r = divmod(n, 62); s += ALF[r]
    return s


# ---------------------------------------------------------------- carpetas
CARPETAS = [("Actor", "Investigadores", "#7a5c1e"), ("Actor", "El culto", "#6b1d2a"), ("Actor", "Policía", "#2c4257"),
            ("Actor", "Bajos fondos", "#5a2d5e"), ("Actor", "Desposeídos y criaturas", "#3d3a1a"), ("Actor", "Otros personajes", "#4d4d4d"),
            ("Item", "Tomos y objetos de los Mitos", "#6b1d2a"), ("Item", "Armas y habilidades", "#2c4257"),
            ("Scene", "Prólogo", "#3a3a3a"), ("Scene", "Acto I. El chantaje", "#7a5c1e"), ("Scene", "Acto II. El suicidio", "#6b1d2a"),
            ("Scene", "Acto III. El encuentro", "#3d3a1a"), ("JournalEntry", TITULO, "#7a5c1e"), ("Playlist", TITULO, "#7a5c1e")]
FOLD = {(t, n): fid(f"carpeta:{t}:{n}") for t, n, _ in CARPETAS}


def carpetas():
    return [{"_id": FOLD[(t, n)], "name": n, "type": t, "folder": None, "sorting": "m", "sort": (i + 1) * 1000, "color": c,
             "flags": {MOD: {"carpeta": n}}} for i, (t, n, c) in enumerate(CARPETAS)]


# ---------------------------------------------------------------- texto del libro -> HTML
MENORES = ("de", "del", "la", "las", "los", "el", "y", "en", "a", "con")


def titulo(t):
    """El libro usa versalitas: «GalerÍas milÁn» -> «Galerías Milán»."""
    t = re.sub(r"\s+", " ", t).strip()
    raro = any(len(w) > 1 and re.search(r"[A-ZÁÉÍÓÚÑ]", w[1:]) for w in t.split() if not re.fullmatch(r"[IVX]+\.?", w))
    if raro:
        t = " ".join(w.lower() if i and w.lower() in MENORES else w[:1].upper() + w[1:].lower() for i, w in enumerate(t.split()))
    t = re.sub(r"^(\d+)\.\s*", r"\1. ", t)
    t = t.replace("Los Hermanos C los Hermanos Casti Stiñei Eira", "Los hermanos Castiñeira").replace("Los hermanos C Los hermanos CAsti stiÑeira eira", "Los hermanos Castiñeira")
    if t.lower().startswith("ambientar el escenario"): return "Ambientar el escenario en la España de los ochenta"
    return {"6. Una Ccasa Een Llos Mmolinos": "6. Una casa en Los Molinos", "6. Una ccasa een Llos mMolinos": "6. Una casa en Los Molinos"}.get(t, t)


PAG_AYUDA = {n: fid(f"pagina:ayuda:{n}") for n in AYUDAS}
J_AYUDAS = fid("diario:ayudas")
ACTOR_ID = {a["slug"]: fid(f"actor:{a['slug']}") for a in ACTORES}
for _a in ACTORES:
    if _a.get("alt"): ACTOR_ID[_a["alt"]] = fid(f"actor:{_a['alt']}")


def enlaza(h):
    h = re.sub(r"^#\s*", "• ", h)
    return re.sub(r"(ayudas? de\s*jue\s?go\s*)(\d+)(?:\s*y\s*(\d+))?",
                  lambda m: m.group(0) + "".join(f" @UUID[JournalEntry.{J_AYUDAS}.JournalEntryPage.{PAG_AYUDA[int(n)]}]{{Ayuda {n}}}"
                                                 for n in (m.group(2), m.group(3)) if n and int(n) in PAG_AYUDA), h, flags=re.I)


def bloques_html(bs):
    out, caja = [], []

    def cierra():
        if not caja: return
        tit = ""
        if len(re.sub(r"<[^>]+>", "", caja[0])) < 70 and len(caja) > 1: tit = f'<div class="keeper-title"><p>{caja.pop(0)}</p></div>'
        out.append(f'<div class="keeper-notes">{tit}<div class="keeper-body">' + "".join(f"<p>{x}</p>" for x in caja) + "</div></div>"); caja.clear()
    for b in bs:
        t, h = b["tipo"], enlaza(b["html"])
        if t == "caja": caja.append(h); continue
        cierra()
        if t in ("h1", "acto", "h2"): out.append(f"<h2>{html.escape(titulo(h))}</h2>")
        elif t == "h3": out.append(f"<h3>{html.escape(titulo(h))}</h3>" if len(h) < 70 else f"<p>{h}</p>")
        elif t == "lugar": out.append(f'<p class="mrc-lugar">{h}</p>')
        elif t == "lema": out.append(f'<p class="mrc-lema">{h}</p>')
        elif t == "dialogo": out.append(f'<div class="keeper-read-aloud"><div class="keeper-body"><p>{h}</p></div></div>')
        elif t == "stat": out.append(f'<p class="mrc-stat">{h}</p>')
        else: out.append(f"<p>{h}</p>")
    cierra()
    return "\n".join(out)


def rango(p0, p1):
    return [b for b in LIBRO if p0 <= b["pag"] <= p1]


def partir(bs, corta, primero):
    """Lista de [título, bloques]. `corta(b)` -> True si el bloque abre página."""
    pags = [[primero, []]]
    for b in bs:
        if corta(b):
            if pags[-1][1] and titulo(b["html"]) != pags[-1][0]: pags.append([titulo(b["html"]), []])
            elif pags[-1][1]: continue
            else: pags[-1][0] = titulo(b["html"])
            continue
        pags[-1][1].append(b)
    return pags


def seccion(tipo, empieza):
    """Bloques desde el título (tipo, texto que empieza por) hasta el siguiente del mismo nivel o superior."""
    nivel = {"acto": 0, "h1": 1, "h2": 2, "h3": 3}
    i = next((k for k, b in enumerate(LIBRO) if b["tipo"] == tipo and b["html"].startswith(empieza)), None)
    if i is None: return []
    out = []
    for b in LIBRO[i + 1:]:
        if b["tipo"] in nivel and nivel[b["tipo"]] <= nivel[tipo]: break
        out.append(b)
    return out


# ---------------------------------------------------------------- diarios
PAGINAS = {}  # clave -> uuid de página (para Dirección)


def pagina(jid, clave, nombre, contenido, orden, img=None):
    pid = fid(f"pagina:{clave}")
    PAGINAS[clave] = f"JournalEntry.{jid}.JournalEntryPage.{pid}"
    base = {"_id": pid, "name": nombre, "title": {"show": True, "level": 1}, "sort": orden * 100, "ownership": {"default": -1}, "flags": {MOD: {"clave": clave}}}
    if img: return {**base, "type": "image", "src": img, "image": {"caption": nombre}}
    return {**base, "type": "text", "text": {"format": 1, "content": contenido}}


def diario(clave, nombre, paginas, orden):
    return {"_id": fid(f"diario:{clave}"), "name": nombre, "pages": paginas, "folder": FOLD[("JournalEntry", TITULO)], "sort": orden * 1000,
            "ownership": {"default": 0}, "flags": {MOD: {"clave": clave}, "CoC7": {"css-adventure-entry": True}}, "categories": []}


def guia():
    musica = "".join(f"<li><i>{m['titulo']}</i> ({m['disco']})</li>" for m in CREDITOS["musica"])
    fs = "".join(f"<li>{html.escape(f['titulo'])} — {html.escape(f['autor'])} (freesound.org/s/{f['id']}, CC0)</li>" for f in CREDITOS["freesound"])
    j = fid("diario:guia")
    ps = [
        pagina(j, "guia", "Cómo usar este módulo", f"""
<p class="mrc-lema">Madrid, julio de 1986. Una familia adinerada contrata, de forma extraoficial, a un grupo de expolicías para esclarecer el origen de unas
amenazas que pueden acabar con su reputación.</p>
<h2>Qué trae</h2>
<ul><li><b>El libro entero en diarios</b>, capítulo a capítulo, con cada tirada del texto convertida en un enlace de CoC7: un clic pide la tirada
(con su dificultad) o la pérdida de Cordura; arrástralo al chat o a una ficha.</li>
<li><b>Los tres investigadores pregenerados</b> (y sus versiones femeninas, la Chiqui y la Mechas) con todas sus habilidades, armas y equipo,
<b>los PNJ del Dramatis Personae</b> con sus estadísticas y los secundarios con retrato. Cada ficha trae su figura de cuerpo entero.</li>
<li><b>Las 14 ayudas de juego</b> como imágenes listas para mostrar a la mesa.</li>
<li><b>Tomos y objetos de los Mitos</b> (<i>Le Roi en Jaune</i>, el guion del segundo acto, las películas, el colgante con el Signo Amarillo…) y la habilidad
<b>Bajos fondos</b>.</li>
<li><b>31 escenas</b> ilustradas (lugares vacíos, para poner encima las figuras) y una <b>banda sonora</b> de sintetizador ochentero.</li></ul>
<h2>Con MR- Dirección</h2>
<p>Si tienes activo <b>MR- Dirección</b>, su barra ya viene configurada: cada escena trae su música, sus efectos (teléfono, contestador,
máquina de escribir, campana del ring, estática del televisor…), sus figuras y sus ayudas de juego, y el botón de lectura abre el capítulo del libro
que toca. Los <b>motivos</b> (investigación, tensión, persecución, pelea, los Mitos, desposeídos, melancolía) cambian la música con fundido cruzado.</p>
<p>Relojes preparados: <b>Hasta el 25 de julio</b> (la llegada del Rey de Amarillo, un día por casilla), <b>La deuda con el Manco</b>, <b>Salirse del tiesto</b>
(la presión del culto) y <b>El influjo de Hastur</b> (la degeneración de los desposeídos). Los hitos son las pistas principales del diagrama de flujo del libro.</p>
<h2>Consejos</h2>
<ul><li>No digas a la mesa la dificultad de la tirada de @coc7.check[subtype:skill,name:i.skill.psychology,difficulty:3]{{Psicología}} con la clienta:
el enlace ya la lleva, pero el libro recomienda no revelarla.</li>
<li>La habilidad <b>Bajos fondos</b> es nueva: tirar por ella supone, como mínimo, 1D4 horas de visitas y contactos.</li>
<li>Las pérdidas de Cordura de cada sueño están enlazadas en <i>Los investigadores en la aventura</i>.</li></ul>""", 1),
        pagina(j, "creditos", "Créditos y licencias", f"""
<p><i>La reputación del señor Castiñeira</i> es un escenario de Juan Vera «Sr. Perro» para <i>La llamada de Cthulhu</i> 7.ª edición, publicado por
Shadowlands Ediciones bajo licencia de Edge Studio. Call of Cthulhu es una marca registrada de Chaosium Inc. Este módulo es de uso privado para
quien tenga el libro.</p>
<p>Adaptación a Foundry, escenas, retratos y figuras: Manuel Romera Chinchilla (MR-).</p>
<h2>Música</h2><p>Chris Zabriskie (chriszabriskie.com), licencia <b>Creative Commons Atribución 4.0</b>; discos completos del Internet Archive:</p><ul>{musica}</ul>
<h2>Efectos y ambientes</h2><p>Freesound.org, dominio público (CC0):</p><ul>{fs}</ul>""", 2)]
    return diario("guia", "00 · Cómo usar este módulo", ps, 0)


def diarios_libro():
    out = []
    # 01 · Antes de que todo dé comienzo
    j = fid("diario:antes")
    intro = [dict(b, tipo="h2" if b["tipo"] in ("h1", "acto") else b["tipo"]) for b in rango(8, 19)]
    ps = [pagina(j, "intro", "¿Qué encontrarás en este libro?", bloques_html(intro), 1)]
    for i, (t, bs) in enumerate(partir(rango(20, 37), lambda b: b["tipo"] in ("h1", "acto") or b["html"].startswith("Los investigadores en la aventura"), "La historia hasta ahora")):
        if bs: ps.append(pagina(j, f"antes-{i}", t, bloques_html(bs), i + 2))
    out.append(diario("antes", "01 · Antes de que todo dé comienzo", ps, 1))
    # 02 · Prólogo
    j = fid("diario:prologo")
    pr = partir(rango(40, 44), lambda b: b["tipo"] in ("h1", "h3", "acto"), "La tormenta")
    ps = [pagina(j, f"prologo-{i}", re.split(r" (Calabozos|Redacción|Almacén)", t)[0], bloques_html(bs), i + 1) for i, (t, bs) in enumerate(pr) if bs]
    out.append(diario("prologo", "02 · Prólogo", ps, 2))
    # 03-05 · Actos
    for k, (nombre, p0, p1) in enumerate([("03 · Acto I. El chantaje", 46, 70), ("04 · Acto II. El suicidio", 72, 108),
                                          ("05 · Acto III. El encuentro", 110, 136)]):
        j = fid(f"diario:acto{k + 1}")
        ps = []
        for i, (t, bs) in enumerate(partir([b for b in rango(p0, p1) if b["tipo"] != "acto"], lambda b: b["tipo"] == "h1", "Introducción")):
            if not bs: continue
            m = re.match(r"(\d+)\.", t)
            ps.append(pagina(j, f"cap-{m.group(1)}" if m else f"acto{k + 1}-{i}", t, bloques_html(bs), i + 1))
        out.append(diario(f"acto{k + 1}", nombre, ps, 3 + k))
    # 06 · Ayudas para el Guardián
    j = fid("diario:guardian")
    claves = ("Dramatis Personae", "Otros personajes", "historias alternativas", "Ambientar el escenario", "Sucesos en 1986", "Los Mitos y este escenario", "Cronología")
    ps = []
    for i, (t, bs) in enumerate(partir(rango(139, 180), lambda b: b["tipo"] in ("h1", "h2", "h3") and b["html"].startswith(claves), "Dramatis Personae")):
        cuerpo = bloques_html(bs)
        if t.startswith("Dramatis"):  # enlace a la ficha tras cada PNJ
            for a in ACTORES:
                sec = a.get("seccion")
                if sec and sec[0] == "h2":
                    tt = html.escape(titulo(next((b["html"] for b in LIBRO if b["tipo"] == "h2" and b["html"].startswith(sec[1])), "")))
                    if tt: cuerpo = cuerpo.replace(f"<h2>{tt}</h2>", f"<h2>{tt}</h2><p>@UUID[Actor.{ACTOR_ID[a['slug']]}]{{Ficha de {a['nombre']}}}</p>", 1)
        ps.append(pagina(j, f"guardian-{i}", t[:1].upper() + t[1:], cuerpo, i + 1))
    out.append(diario("guardian", "06 · Ayudas para el Guardián", ps, 6))
    # 07 · Los investigadores (trasfondos)
    j = fid("diario:investigadores")
    ps = []
    for i, a in enumerate([a for a in ACTORES if a["tipo"] == "character"]):
        fichas = f"@UUID[Actor.{ACTOR_ID[a['slug']]}]{{Ficha}}" + (f" · @UUID[Actor.{ACTOR_ID[a['alt']]}]{{Ficha de {a['alt_nombre']}}}" if a.get("alt") else "")
        ps.append(pagina(j, f"pj-{a['slug']}", a["nombre"], f"<p>{fichas}</p><p class=\"mrc-lema\">{a['lema']}</p>" + bloques_html(seccion(*a["seccion"])), i + 1))
    out.append(diario("investigadores", "07 · Los investigadores", ps, 7))
    # 08 · Ayudas de juego (imágenes)
    ps = []
    for n, (t, _, _) in AYUDAS.items():
        p = pagina(J_AYUDAS, f"ayuda:{n}", f"Ayuda {n} · {t}", "", n, A(f"ayudas/ayuda-{n:02d}.webp"))
        p["_id"] = PAG_AYUDA[n]; PAGINAS[f"ayuda:{n}"] = f"JournalEntry.{J_AYUDAS}.JournalEntryPage.{PAG_AYUDA[n]}"; ps.append(p)
    out.append(diario("ayudas", "08 · Ayudas de juego", ps, 8))
    return out


# ---------------------------------------------------------------- objetos CoC7
def skill(owner, nombre, valor, combate=False):
    cid, ico, esp, sub = hab_info(nombre)
    props = {"special": bool(esp), "rarity": False, "push": not combate, "combat": combate, "fighting": nombre.startswith("Combatir"),
             "firearm": nombre.startswith("Armas de fuego"), "onlyone": nombre.startswith("Lengua propia")}
    return {"_id": fid(f"skill:{owner}:{nombre}"), "name": nombre, "type": "skill", "img": ico,
            "system": {"skillName": sub, "specialization": esp or "", "description": {"value": "", "chat": "", "keeper": ""},
                       "base": valor, "value": valor, "bonusDice": 0, "adjustments": {"personal": None, "occupation": None, "archetype": None, "experience": None},
                       "attributes": {}, "properties": props, "flags": {}},
            "effects": [], "folder": None, "sort": 0, "ownership": {"default": 0},
            "flags": {"CoC7": {"cocidFlag": {"id": cid, "lang": "es", "priority": 0}} if cid else {}}}


def arma(owner, a, skill_id):
    nombre, hab, _, dano, alc, usos, mun, bd, ave = a
    distancia = hab.startswith("Armas de fuego")
    return {"_id": fid(f"arma:{owner}:{nombre}"), "name": nombre, "type": "weapon",
            "img": "systems/CoC7/assets/icons/skills/" + ("firearms_handgun.svg" if distancia else "fighting_brawl.svg"),
            "system": {"description": {"value": "", "chat": "", "special": "", "keeper": ""}, "wpnType": "",
                       "skill": {"main": {"name": hab, "id": skill_id}, "alternativ": {"name": "", "id": ""}},
                       "range": {"normal": {"value": alc, "units": "m" if distancia else "", "damage": dano}, "long": {"value": 0, "units": "", "damage": ""},
                                 "extreme": {"value": 0, "units": "", "damage": ""}},
                       "usesPerRound": {"normal": usos, "max": usos, "burst": None}, "bullets": mun or None, "ammo": mun or 0,
                       "malfunction": ave, "blastRadius": None, "properties": {"rngd": distancia, "melee": not distancia, "addb": bd, "ahdb": False}, "price": {}},
            "effects": [], "folder": None, "sort": 0, "ownership": {"default": 0}, "flags": {}}


def objeto(clave, nombre, img, desc, carpeta=None):
    return {"_id": fid(f"item:{clave}"), "name": nombre, "type": "item", "img": img,
            "system": {"description": {"value": desc, "chat": "", "keeper": ""}, "quantity": 1, "weight": 0, "attributes": {}, "price": {}},
            "effects": [], "folder": carpeta, "sort": 0, "ownership": {"default": 0}, "flags": {MOD: {"slug": clave}}}


def tomo(t):
    return {"_id": fid(f"tomo:{t['slug']}"), "name": t["nombre"], "type": "book", "img": t["img"],
            "system": {"alternativeNames": [], "author": "", "content": "", "date": "", "description": {"value": t["desc"], "chat": "", "keeper": ""},
                       "difficultyLevel": "regular", "fullStudies": 0, "gains": {"cthulhuMythos": {"initial": t["mitos"][0], "final": t["mitos"][1]}, "occult": 0, "others": []},
                       "initialReading": False, "language": t["idioma"], "mythosRating": t["porcentaje"], "sanityLoss": t["cordura"], "spells": [],
                       "study": {"necessary": t["estudio"][0], "progress": 0, "units": t["estudio"][1]}, "type": {"mythos": True, "occult": False, "other": False}},
            "effects": [], "folder": FOLD[("Item", "Tomos y objetos de los Mitos")], "sort": 0, "ownership": {"default": 0}, "flags": {MOD: {"slug": t["slug"]}}}


def objetos_mundo():
    out = [tomo(t) for t in TOMOS]
    out += [objeto(c, n, i, d, FOLD[("Item", "Tomos y objetos de los Mitos")]) for c, n, i, d in OBJETOS]
    bf = skill("mundo", "Bajos fondos", 5)
    bf["folder"] = FOLD[("Item", "Armas y habilidades")]
    bf["system"]["description"]["value"] = ("<p><b>Bajos fondos</b>: conocimiento de personas y negocios que se mueven al margen de la legalidad. Permite encontrar "
                                            "peristas que venden objetos robados, mercados negros e información sobre rumores. Normalmente implica recurrir a un conocido, "
                                            "desplazarse y un par de visitas a diferentes lugares: obtener algo por estos medios supone un mínimo de 1D4 horas.</p>")
    out.append(bf)
    vistas = set()
    for a in ACTORES:
        for w in a.get("armas", []):
            if w[0] in vistas or w[0] in ("Desarmado", "Garras", "Golpear") or "maniobra" in w[0]: continue
            vistas.add(w[0]); x = arma("mundo", w, ""); x["folder"] = FOLD[("Item", "Armas y habilidades")]; out.append(x)
    return out


# ---------------------------------------------------------------- actores
CAR = [("str", "CHARAC.STR", "CHARAC.Strength"), ("con", "CHARAC.CON", "CHARAC.Constitution"), ("siz", "CHARAC.SIZ", "CHARAC.Size"),
       ("dex", "CHARAC.DEX", "CHARAC.Dexterity"), ("app", "CHARAC.APP", "CHARAC.Appearance"), ("int", "CHARAC.INT", "CHARAC.Intelligence"),
       ("pow", "CHARAC.POW", "CHARAC.Power"), ("edu", "CHARAC.EDU", "CHARAC.Education")]


def bio(a):
    partes = []
    if a.get("lema"): partes.append(f'<p class="mrc-lema">{a["lema"]}</p>')
    if a.get("texto"): partes.append(f"<p>{a['texto']}</p>")
    if a.get("seccion"): partes.append(bloques_html([b for b in seccion(*a["seccion"]) if b["tipo"] != "stat"]))
    if a.get("otros"):
        b = next((b for b in LIBRO if b["pag"] in (155, 156) and re.sub(r"<[^>]+>", "", b["html"]).startswith(a["otros"])), None)
        if b: partes.append(f"<p>{b['html']}</p>")
    if a.get("contactos"): partes.append(f"<p><b>Contactos:</b> {a['contactos']}</p>")
    if a.get("notas"): partes.append(f"<p><b>Reglas especiales:</b> {a['notas']}</p>")
    return "\n".join(partes)


def actor(a, slug=None, nombre=None, figura=None):
    slug = slug or a["slug"]; nombre = nombre or a["nombre"]; figura = figura or a["slug"]
    car = a.get("car", dict(str=50, con=50, siz=50, dex=50, app=50, int=50, pow=50, edu=50))
    pj = a["tipo"] == "character"
    hab = dict(BASE) if pj else {}
    if pj:
        hab["Esquivar"] = car["dex"] // 2
        if "Lengua propia (Cheli)" not in a["hab"]: hab["Lengua propia (Español)"] = car["edu"]
    hab.update(a.get("hab", {}))
    if "Esquivar" not in hab and "dex" in car: hab["Esquivar"] = car["dex"] // 2
    items, ids = [], {}
    for n, v in sorted(hab.items()):
        s = skill(slug, n, v, combate=n.startswith(("Combatir", "Armas de fuego", "Esquivar"))); items.append(s); ids[n] = s["_id"]
    for w in a.get("armas", []):
        if w[1] not in ids:
            s = skill(slug, w[1], hab.get(w[1], 25), True); items.append(s); ids[w[1]] = s["_id"]
        items.append(arma(slug, w, ids[w[1]]))
    for e in a.get("equipo", []):
        items.append(objeto(f"{slug}:{e}", e, ITEM_ICONO.get(e, "icons/containers/bags/case-embossed-leather-tan.webp"), ""))
    pod = car.get("pow", 50)
    cor = pod if pj else a.get("cor", pod)
    pv = a.get("pv", (car.get("con", 50) + car.get("siz", 50)) // 10)
    tipo = a["tipo"]
    infos = {"type": a.get("lema", "")} if tipo == "creature" else {
        "occupation": a.get("ocupacion", ""), "age": str(a.get("edad", "")), "sex": "", "residence": a.get("residencia", "Madrid"),
        "birthplace": "", "archetype": "", "organization": ""}
    san = a.get("san_perdida", ("0", "0"))
    texto = bio(a)
    malos = ("El culto", "Desposeídos y criaturas", "Bajos fondos")
    return {
        "_id": fid(f"actor:{slug}"), "name": nombre, "type": tipo, "img": A(f"actores/retratos/{figura}.webp"),
        "system": {
            "characteristics": {k: {"value": car.get(k, 0), "tempValue": None, "short": s, "label": l, "formula": None, "bonusDice": 0} for k, s, l in CAR},
            "attribs": {"hp": {"value": pv, "max": pv, "short": "HP", "label": "Hit points", "auto": False},
                        "mp": {"value": pod // 5, "max": pod // 5, "short": "MP", "label": "Magic points", "auto": False},
                        "lck": {"value": a.get("suerte", 50), "short": "LCK", "label": "Luck", "max": 99, "bonusDice": 0},
                        "san": {"value": cor, "max": 99, "short": "SAN", "label": "Sanity", "auto": False, "dailyLoss": 0, "bonusDice": 0},
                        "mov": {"value": a.get("mov", 8), "max": a.get("mov", 8), "short": "MOV", "label": "Movement rate", "auto": False, "type": "walk"},
                        "db": {"value": a.get("bd", "0"), "short": "DB", "label": "Damage bonus", "auto": False},
                        "build": {"current": a.get("corp", 0), "value": a.get("corp", 0), "short": "BLD", "label": "Build", "auto": False},
                        "armor": {"value": a.get("armadura", 0), "localized": False, "locations": [], "auto": False}},
            "infos": infos,
            "special": {"sanLoss": {"checkPassed": san[0], "checkFailled": san[1]}, "attacksPerRound": 1, "movement": [], "macros": []},
            "biography": {"personalDescription": {"value": texto}},
            "backstory": texto if pj else "",
            "description": {"keeper": f"<p>{a['notas']}</p>" if a.get("notas") else ""},
            "conditions": {}, "flags": {}},
        "prototypeToken": {"name": nombre if a.get("generico") else re.sub(r"^Comisari[oa] |Doctora ", "", nombre).split(" (")[0],
                           "displayName": 30, "actorLink": not a.get("generico"),
                           "texture": {"src": A(f"actores/figuras/{figura}.webp"), "scaleX": 1, "scaleY": 1},
                           "width": 1, "height": 1, "disposition": 1 if pj else (-1 if a["carpeta"] in malos else 0), "ring": {"enabled": False}},
        "items": items, "effects": [], "folder": FOLD[("Actor", a["carpeta"])], "sort": 0, "ownership": {"default": 0},
        "flags": {MOD: {"slug": slug, "figura": figura}}}


def actores():
    out = []
    for i, a in enumerate(ACTORES):
        d = actor(a); d["sort"] = (i + 1) * 100; out.append(d)
        if a.get("alt"):
            nombre = {"chiqui": "Roberta «la Chiqui» López", "mechas": "Alberta Temprado «la Mechas»"}[a["alt"]]
            d = actor(a, slug=a["alt"], nombre=nombre, figura=a["alt"]); d["sort"] = (i + 1) * 100 + 50; out.append(d)
    return out


# ---------------------------------------------------------------- audio
def listas():
    def snd(clave, nombre, ruta, repetir, vol, i):
        return {"_id": fid(f"sonido:{clave}"), "name": nombre, "path": A(ruta), "playing": False, "repeat": repetir, "volume": vol,
                "fade": 1500, "sort": i * 100, "flags": {MOD: {"slug": clave}}}
    titulos = {m["clave"]: m["titulo"] for m in CREDITOS["musica"]}
    musica = [snd(k, k.replace("-", " ").capitalize() + f" — {t}", f"audio/musica/{k}.ogg", True, 0.5, i) for i, (k, t) in enumerate(titulos.items()) if not k.startswith("motivo-")]
    motivos = [snd(k, "Motivo · " + k[7:] + f" — {t}", f"audio/musica/{k}.ogg", True, 0.5, i) for i, (k, t) in enumerate(titulos.items()) if k.startswith("motivo-")]
    amb = sorted(p.stem for p in (R / "assets/audio/ambientes").glob("*.ogg"))
    efe = sorted(p.stem for p in (R / "assets/audio/efectos").glob("*.ogg"))
    ambientes = [snd(f"amb-{k}", "Ambiente · " + ETIQ.get(k, k), f"audio/ambientes/{k}.ogg", True, 0.35, i) for i, k in enumerate(amb)]
    efectos = [snd(f"sfx-{k}", "Efecto · " + ETIQ.get(k, k), f"audio/efectos/{k}.ogg", False, 0.7, i) for i, k in enumerate(efe)]
    pl = lambda c, n, s, modo, i: {"_id": fid(f"lista:{c}"), "name": n, "mode": modo, "playing": False, "fade": 1500, "sorting": "m",
                                   "folder": FOLD[("Playlist", TITULO)], "sort": i * 100, "sounds": s, "ownership": {"default": 0}, "flags": {MOD: {"slug": c}}}
    return [pl("musica", "Castiñeira · Música", musica, -1, 1), pl("motivos", "Castiñeira · Motivos", motivos, -1, 2),
            pl("ambientes", "Castiñeira · Ambientes", ambientes, -1, 3), pl("efectos", "Castiñeira · Efectos", efectos, -1, 4)]


# ---------------------------------------------------------------- escenas
# (imagen, nombre, carpeta, música, efectos y ambientes, figuras, ayudas, página de lectura)
ESC = [
    ("00-portada", "Madrid, julio de 1986", "Prólogo", "tema-madrid-1986", ["amb-lluvia"], [], [], "guia"),
    ("01-la-tormenta", "La tormenta", "Prólogo", "la-tormenta", ["amb-tormenta", "sfx-estatica-tv"], [], [], "prologo-1"),
    ("02-el-pardo-claro", "Monte de El Pardo", "Prólogo", "la-tormenta", ["sfx-radio-policia", "sfx-sirena"], [], [], "prologo-1"),
    ("03-calabozos", "Calabozos del distrito Centro", "Prólogo", "calabozos", ["sfx-punetazo", "sfx-golpes-puerta"], ["gordo", "rubio"], [], "prologo-2"),
    ("04-new-eden", "El New Eden", "Prólogo", "barra-de-bar", ["amb-gentio-bar", "sfx-telefono"], ["gordo", "carrasco", "rubio"], [], "prologo-3"),
    ("05-almacen-ventilla", "El almacén de La Ventilla", "Prólogo", "el-ring", ["amb-gentio-combate", "sfx-campana-ring", "sfx-punetazo"],
     ["nino", "manco", "chico-manco"], [], "prologo-4"),
    ("06-despacho-fuencarral", "Ejecutivas Fuencarral", "Acto I. El chantaje", "el-despacho",
     ["sfx-telefono", "sfx-contestador", "sfx-maquina-escribir", "sfx-golpes-puerta"], ["clara", "gordo"], [1], "cap-1"),
    ("07-hemeroteca", "La hemeroteca", "Acto I. El chantaje", "hemeroteca", ["sfx-maquina-escribir"], [], [], "cap-1"),
    ("08-galerias-milan", "Oficinas de Galerías Milán", "Acto I. El chantaje", "galerias-milan", ["sfx-telefono", "sfx-maquina-escribir"], ["ernesto"], [], "cap-3"),
    ("09-despacho-ruben", "El despacho de Rubén Castiñeira", "Acto I. El chantaje", "galerias-milan", ["sfx-telefono", "sfx-contestador"], [], [2], "cap-3"),
    ("10-joyeria-grassy", "Joyería Grassy", "Acto I. El chantaje", "motivo-investigacion", [], ["gamez"], [], "cap-3"),
    ("11-recreativos", "Los recreativos El Jienense", "Acto I. El chantaje", "recreativos", ["amb-tragaperras"], ["alambres"], [], "cap-4"),
    ("12-casa-celador", "La casa del celador", "Acto I. El chantaje", "casa-del-celador", ["amb-estatica", "sfx-vhs", "sfx-polaroid"], ["dalmiro"], [3, 4], "cap-4"),
    ("13-chalet-los-molinos", "El chalet de Los Molinos", "Acto II. El suicidio", "la-sierra", ["sfx-golpes-puerta"], [], [5], "cap-6"),
    ("14-buhardilla", "La buhardilla", "Acto II. El suicidio", "la-sierra", ["sfx-latido"], [], [6, 7, 8], "cap-6"),
    ("15-pink-diamond", "El Pink Diamond", "Acto II. El suicidio", "pink-diamond", ["amb-neon", "amb-gentio-bar", "sfx-amartillar"], ["manco", "chico-manco"], [], "cap-7"),
    ("16-cuartel-los-molinos", "Cuartel de la Guardia Civil de Los Molinos", "Acto II. El suicidio", "la-sierra", ["sfx-maquina-escribir", "sfx-telefono"], [], [5], "cap-8"),
    ("17-iglesia-los-molinos", "La iglesia de Los Molinos", "Acto II. El suicidio", "iglesia", ["sfx-campanas"], [], [], "cap-8"),
    ("18-venta-montero", "Venta Montero", "Acto II. El suicidio", "venta-montero", ["amb-gentio-bar", "sfx-coche"], ["gervasio"], [], "cap-8"),
    ("19-sanatorio", "Sanatorio La Barranca", "Acto II. El suicidio", "sanatorio", [], ["navalon", "juan-carlitos"], [9], "cap-9"),
    ("20-archivo-sanatorio", "El archivo del sanatorio", "Acto II. El suicidio", "sanatorio", ["amb-fluorescente"], [], [9], "cap-9"),
    ("21-el-penta", "El Penta", "Acto II. El suicidio", "el-penta", ["amb-gentio-bar"], ["sara"], [6], "cap-10"),
    ("22-anatomico-forense", "Instituto Anatómico Forense", "Acto II. El suicidio", "anatomico-forense", ["amb-fluorescente"], [], [5, 7], "cap-10"),
    ("23-almudena", "El cementerio de la Almudena", "Acto II. El suicidio", "almudena", ["sfx-campanas"], [], [], "cap-10"),
    ("24-afrodita-films", "Afrodita films", "Acto III. El encuentro", "afrodita-films", ["sfx-vhs", "sfx-telefono", "amb-estatica"], [], [10, 11], "cap-11"),
    ("25-residencia-castineira", "Residencia Castiñeira", "Acto III. El encuentro", "residencia-castineira", ["sfx-telefono", "sfx-contestador", "sfx-golpes-puerta"],
     ["clara", "mikel", "maria"], [12], "cap-12"),
    ("26-palacete-ruinas", "El palacete en ruinas", "Acto III. El encuentro", "el-palacete", ["sfx-latido", "amb-organillo"], ["desposeido", "servidor"], [], "cap-13"),
    ("27-carcosa-trono", "Carcosa: la sala del trono", "Acto III. El encuentro", "carcosa", ["sfx-latido"], ["ruben", "tentaculos", "servidor"], [], "cap-13"),
    ("28-sueno-templo", "El sueño: el templo de mármol", "Acto III. El encuentro", "el-sueno", ["amb-organillo", "sfx-campanas", "sfx-cristal"], ["gordo"], [], "en-la-aventura"),
    ("29-callejon-malasana", "Un callejón de Malasaña", "Acto I. El chantaje", "calles-de-madrid", ["sfx-sirena", "sfx-cristal", "sfx-disparo"], ["desposeido", "chico-manco"], [], "en-la-aventura"),
    ("00-portada", "Epílogo", "Acto III. El encuentro", "epilogo", ["amb-lluvia", "sfx-sirena"], [], [13, 14], "cap-15"),
]


PRIMER = json.load(open(R / "content" / "primer-plano.json")) if (R / "content" / "primer-plano.json").exists() else {}


def primeros_planos(slug, img, w, h):
    """Objetos de primer plano (tools/profundidad.py): una baldosa por objeto, recortada a su silueta, a elevación = altura de su base
    ×100. scripts/primer-plano.mjs da a cada ficha la elevación de sus pies ×100: quien está detrás del objeto queda tapado y quien está
    delante, encima. La marca animada va por encima de todo (1000). Bloqueadas y sin desvanecerse."""
    return [{"_id": fid(f"tile:{slug}:primer-plano:{n}"), "texture": {"src": o["src"], "scaleX": 1, "scaleY": 1, "tint": "#ffffff", "alphaThreshold": 0.75,
                                                                     "fit": "fill", "anchorX": 0.5, "anchorY": 0.5},
             "x": round(o["x"] * w), "y": round(o["y"] * h), "width": round(o["w"] * w), "height": round(o["h"] * h),
             "elevation": round(o["base"] * 100, 2), "sort": 0, "rotation": 0, "alpha": 1, "hidden": False, "locked": True,
             "restrictions": {"light": False, "weather": False}, "occlusion": {"mode": 0, "alpha": 0}, "video": {"loop": False, "autoplay": False, "volume": 0},
             "flags": {MOD: {"primerPlano": o["base"]}}} for n, o in enumerate(PRIMER.get(img, []))]


def escenas():
    (R / "assets" / "marca").mkdir(exist_ok=True)
    shutil.copy("/Volumes/Datos_Dock/FoundryVTT/Trabajo LOGO/marca/mr-marca.webm", R / "assets" / "marca" / "mr-marca.webm")
    out = []
    for i, (img, nombre, carpeta, *_r) in enumerate(ESC):
        slug = f"e{i:02d}"
        w, h = Image.open(R / "assets" / "escenas" / f"{img}.webp").size
        mx, my, mw, mh = marca.caja_animada(w, h)
        tile = {"_id": fid(f"tile:{slug}"), "texture": {"src": A("marca/mr-marca.webm"), "scaleX": 1, "scaleY": 1, "tint": "#ffffff", "alphaThreshold": 0,
                                                         "fit": "fill", "anchorX": 0.5, "anchorY": 0.5},
                "x": mx, "y": my, "width": mw, "height": mh, "elevation": 1000, "sort": 0, "rotation": 0, "alpha": 1, "hidden": False, "locked": True,
                "restrictions": {"light": False, "weather": False}, "occlusion": {"mode": 0, "alpha": 0}, "video": {"loop": True, "autoplay": True, "volume": 0}, "flags": {}}
        tiles = [tile] + primeros_planos(slug, img, w, h)
        out.append({"_id": fid(f"escena:{slug}"), "name": f"{i:02d} · {nombre}", "navName": nombre, "active": False, "navigation": i < 7, "navOrder": i,
                    "background": {"src": A(f"escenas/{img}.webp"), "anchorX": 0, "anchorY": 0, "offsetX": 0, "offsetY": 0, "scaleX": 1, "scaleY": 1, "tint": "#ffffff"},
                    "width": w, "height": h, "padding": 0, "backgroundColor": "#110d0a",
                    "grid": {"type": 0, "size": 160, "style": "solidLines", "thickness": 1, "color": "#000000", "alpha": 0, "distance": 1, "units": "m"},
                    "tokenVision": False, "fog": {"exploration": False}, "environment": {"darknessLevel": 0}, "initial": None,
                    "playlist": None, "playlistSound": None, "walls": [], "lights": [], "tokens": [], "notes": [], "tiles": tiles, "drawings": [], "sounds": [],
                    "templates": [], "regions": [], "thumb": A(f"escenas/thumbs/{img}.webp"), "folder": FOLD[("Scene", carpeta)], "sort": i * 100,
                    "ownership": {"default": 0}, "flags": {MOD: {"slug": slug, "escena": i}}})
    return out


# ---------------------------------------------------------------- MR- Dirección
ICONO = {"telefono": "phone", "contestador": "voicemail", "maquina-escribir": "keyboard", "vhs": "video", "polaroid": "camera", "campanas": "bell",
         "golpes-puerta": "door-closed", "coche": "car", "campana-ring": "bell-concierge", "disparo": "gun", "amartillar": "hand-point-right",
         "latido": "heart-pulse", "sirena": "truck-medical", "radio-policia": "walkie-talkie", "cristal": "wine-glass", "punetazo": "hand-fist",
         "estatica-tv": "tv", "tormenta": "cloud-bolt", "lluvia": "cloud-rain", "estatica": "tv", "organillo": "music", "tragaperras": "coins",
         "gentio-bar": "users", "fluorescente": "lightbulb", "neon": "lightbulb", "gentio-combate": "people-group"}
ETIQ = {"telefono": "Teléfono", "contestador": "Contestador", "maquina-escribir": "Máquina de escribir", "vhs": "Vídeo VHS", "polaroid": "Polaroid",
        "campanas": "Campanas", "golpes-puerta": "Llaman a la puerta", "coche": "Coche", "campana-ring": "Campana del ring", "disparo": "Disparo",
        "amartillar": "Amartillar", "latido": "Latido", "sirena": "Sirena", "radio-policia": "Radio de la policía", "cristal": "Cristales rotos",
        "punetazo": "Puñetazo", "estatica-tv": "Televisor sin señal", "tormenta": "Tormenta", "lluvia": "Lluvia", "estatica": "Estática del televisor",
        "organillo": "Organillo", "tragaperras": "Tragaperras", "gentio-bar": "Gente en el bar", "fluorescente": "Fluorescente", "neon": "Neón",
        "gentio-combate": "Público del combate"}


def direccion():
    ref = lambda k: {"flag": [MOD, "slug", k]}
    cue = lambda k: {"label": ETIQ[k.split("-", 1)[1]], "icon": ICONO[k.split("-", 1)[1]], "sound": ref(k)}
    motivos = [("investigacion", "Investigación", "magnifying-glass"), ("tension", "Tensión", "eye"), ("persecucion", "Persecución", "person-running"),
               ("pelea", "Pelea", "hand-fist"), ("mitos", "Los Mitos", "ghost"), ("desposeidos", "Desposeídos", "syringe"), ("melancolia", "Melancolía", "cloud-rain")]
    dias = ["Miércoles 16: el Rubio sale del calabozo, el Gordo cita a Carrasco y el Niño sube al ring.",
            "Jueves 17: la clienta llega al despacho de Fuencarral a las diez.",
            "Viernes 18: comida del 50 aniversario del alzamiento; los albañiles pintan el despacho.",
            "Sábado 19: vence el plazo del Manco.",
            "Domingo 20: los desposeídos del portal ya no piden: miran.",
            "Lunes 21: granadas contra el Ministerio de Defensa; la policía, aún más nerviosa.",
            "Martes 22: los yonquis caminan en grupos hacia el norte.",
            "Miércoles 23: los sueños duran ya toda la noche.",
            "Jueves 24: Madrid está lleno de desposeídos en trance.",
            "Viernes 25: el Rey de Amarillo cruza el portal."]
    pack = {"schema": 1, "id": MOD, "title": TITULO, "version": VERSION, "author": "Manuel Romera Chinchilla", "license": "Uso privado",
            "settings": {"fade": 3.5,
                         "motifs": [{"id": i, "label": l, "icon": c, "music": ref(f"motivo-{i}")} for i, l, c in motivos],
                         "effects": [cue("sfx-disparo"), cue("sfx-latido"), cue("sfx-sirena")],
                         "markers": {
                             "clocks": [
                                 {"id": "rey", "label": "Hasta el 25 de julio", "segments": 10, "public": False, "announce": False, "phrases": dias},
                                 {"id": "manco", "label": "La deuda con el Manco", "segments": 4, "public": True, "announce": True,
                                  "phrases": ["Los matones del Manco os recuerdan la deuda: 40.000 duros.", "Alguien ha registrado vuestra casa.",
                                              "Los chicos del Manco os siguen a todas partes.", "El Manco viene a cobrar."]},
                                 {"id": "tiesto", "label": "Salirse del tiesto", "segments": 4, "public": False, "announce": False,
                                  "phrases": ["El Gordo os pide que no le jodáis la jubilación.", "«Desde arriba piden vuestras cabezas».",
                                              "Los hombres de Frutos os acosan; amenazas contra vuestras familias.", "El culto pasa a la acción."]},
                                 {"id": "influjo", "label": "El influjo de Hastur", "segments": 6, "public": False, "announce": False,
                                  "phrases": ["Los mendigos del portal se chutan de vez en cuando.", "Manchas violáceas en la piel.", "Se vuelven asociales y agresivos.",
                                              "Llagas abiertas; trances cada vez más largos.", "Trance permanente.", "Marchan en grupos hacia El Pardo."]}],
                             "milestones": [{"id": k, "label": l, "public": True} for k, l in [
                                 ("anonimo", "El anónimo: enviado desde Tetuán"), ("coche", "El coche del chantajista"), ("dalmiro", "La dirección de Dalmiro"),
                                 ("informe", "El informe del suicidio"), ("pertenencias", "Las pertenencias de la chica de El Pardo"),
                                 ("guardia-civil", "La Guardia Civil no entró en la casa"), ("foto-boda", "La foto de la Venta Montero"),
                                 ("celador", "El celador de La Barranca"), ("signo", "El Signo Amarillo"), ("afrodita", "Afrodita films"),
                                 ("palacete", "La antigua residencia de los Castiñeira")]]}},
            "scenes": []}
    nombres = {a["slug"]: a["nombre"] for a in ACTORES}
    for i, (img, nombre, _c, mus, cues, figs, ays, lectura) in enumerate(ESC):
        pack["scenes"].append({
            "ref": {"flag": [MOD, "slug", f"e{i:02d}"]}, "order": i, "name": nombre,
            "reading": {"uuid": PAGINAS[lectura]} if lectura in PAGINAS else None,
            "music": ref(mus), "motifs": None, "cues": [cue(c) for c in cues], "ambient": None,
            "figures": [{"ref": {"uuid": f"Actor.{ACTOR_ID[f]}"}, "label": re.sub(r"^Comisari[oa] ", "", nombres[f]).split(" «")[0].split(" (")[0]} for f in figs],
            "handouts": [{"ref": {"uuid": PAGINAS[f"ayuda:{n}"]}, "label": f"Ayuda {n} · {AYUDAS[n][0]}"} for n in ays],
            "notes": "", "thumb": A(f"escenas/thumbs/{img}.webp"), "stage": perspectiva.stage(img)})
    json.dump(pack, open(R / "content" / "direccion-es.json", "w"), ensure_ascii=False, indent=1)
    # para el script: los objetos de primer plano de cada escena (los mundos importados con una versión anterior los reciben al cargar)
    json.dump({f"e{i:02d}": PRIMER[e[0]] for i, e in enumerate(ESC) if e[0] in PRIMER}, open(R / "content" / "primer-plano-escenas.json", "w"), indent=1)
    return pack


def main():
    acts = actores()
    js = [guia()] + diarios_libro()
    for d in js:
        for p in d["pages"]:
            if p["name"].startswith("Los investigadores en la aventura"): PAGINAS["en-la-aventura"] = PAGINAS[p["flags"][MOD]["clave"]]
    aventura = {"_id": fid("aventura"), "name": TITULO, "img": A("escenas/00-portada.webp"), "sort": 0,
                "caption": "Madrid, julio de 1986 · La llamada de Cthulhu 7.ª edición",
                "description": "<p>Género negro y Mitos de Cthulhu en el Madrid de 1986. Investigadores pregenerados, Dramatis Personae, el libro en diarios con "
                               "las tiradas enlazadas, 14 ayudas de juego, 31 escenas, banda sonora de época e integración con MR- Dirección.</p>",
                "actors": acts, "items": objetos_mundo(), "scenes": escenas(), "journal": js, "playlists": listas(), "tables": [], "macros": [],
                "cards": [], "combats": [], "folders": carpetas(), "flags": {MOD: {"version": VERSION}}}
    (R / "_data").mkdir(exist_ok=True)
    json.dump([aventura], open(R / "_data" / "aventura.json", "w"), ensure_ascii=False)
    pack = direccion()
    faltan = [e[7] for e in ESC if e[7] not in PAGINAS]
    n = sum(len(d["pages"]) for d in js)
    print(f"aventura: {len(acts)} actores, {len(aventura['items'])} objetos, {len(aventura['scenes'])} escenas, {len(js)} diarios ({n} páginas), "
          f"{sum(len(p['sounds']) for p in aventura['playlists'])} sonidos; Dirección: {len(pack['scenes'])} escenas; lecturas sin página: {faltan}")


if __name__ == "__main__":
    main()
