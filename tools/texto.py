#!/usr/bin/env python3
"""Lee el PDF de «La reputación del señor Castiñeira» y deja el texto del Guardián en content/libro.json:
bloques {pag, tipo, html} con tipo acto/h1/h2/h3/p/caja/dialogo/lugar/lema/stat. Las tiradas del texto salen como enlaces de CoC7
(@coc7.check / @coc7.sanloss), de modo que el Guardián las pide con un clic desde el diario.
Uso: python3 tools/texto.py [ruta.pdf]"""
import html, json, re, sys
from pathlib import Path
import fitz

R = Path(__file__).resolve().parent.parent
PDF = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/Volumes/Datos_Dock/Rol/02 Aventuras y campañas/Colección de aventuras/"
                                                       "La Llamada de Cthulhu 7.ª edición (CoC7)/La reputación del señor Castiñeira.pdf")

# Español (como en el libro) -> CoC ID del sistema CoC7. Nombre visible = el del libro.
HAB = {
    "Antropología": "i.skill.anthropology", "Arqueología": "i.skill.archaeology", "Buscar libros": "i.skill.library-use",
    "Cerrajería": "i.skill.locksmith", "Charlatanería": "i.skill.fast-talk", "Contabilidad": "i.skill.accounting",
    "Crédito": "i.skill.credit-rating", "Derecho": "i.skill.law", "Descubrir": "i.skill.spot-hidden", "Disfrazarse": "i.skill.disguise",
    "Electricidad": "i.skill.electrical-repair", "Electrónica": "i.skill.electronics", "Encanto": "i.skill.charm",
    "Escuchar": "i.skill.listen", "Esquivar": "i.skill.dodge", "Historia": "i.skill.history", "Intimidar": "i.skill.intimidate",
    "Juego de manos": "i.skill.sleight-of-hand", "Lanzar": "i.skill.throw", "Medicina": "i.skill.medicine",
    "Mecánica": "i.skill.mechanical-repair", "Mitos de Cthulhu": "i.skill.cthulhu-mythos", "Nadar": "i.skill.swim",
    "Naturaleza": "i.skill.natural-world", "Ocultismo": "i.skill.occult", "Orientarse": "i.skill.navigate",
    "Persuasión": "i.skill.persuade", "Persuadir": "i.skill.persuade", "Primeros auxilios": "i.skill.first-aid",
    "Psicología": "i.skill.psychology", "Psicoanálisis": "i.skill.psychoanalysis", "Saltar": "i.skill.jump",
    "Seguir rastros": "i.skill.track", "Sigilo": "i.skill.stealth", "Tasación": "i.skill.appraise", "Tasar": "i.skill.appraise",
    "Trepar": "i.skill.climb", "Fotografía": "i.skill.art-craft-photography", "Farmacología": "i.skill.science-pharmacy",
    "Ciencia (Farmacología)": "i.skill.science-pharmacy", "Ciencia (Forense)": "i.skill.science-forensics",
    "Conducir": "i.skill.drive-auto", "Conducir automóvil": "i.skill.drive-auto",
    "Combatir (Pelea)": "i.skill.fighting-brawl", "Bajos fondos": "Bajos fondos",
}
CAR = {"Inteligencia": "int", "Idea": "int", "Fuerza": "str", "Destreza": "dex", "Constitución": "con", "Poder": "pow",
       "Educación": "edu", "Apariencia": "app", "Tamaño": "siz", "CON": "con", "FUE": "str", "DES": "dex", "INT": "int", "POD": "pow"}
DIF = {"normal": 1, "difícil": 2, "dificil": 2, "extrema": 3, "extremo": 3, "crítico": 4, "crítica": 4}
HAB_L = {k.lower(): (k, v) for k, v in HAB.items()}
NOMBRES = sorted(set(list(HAB) + list(CAR) + ["Cordura", "Suerte"]), key=len, reverse=True)
RX_HAB = re.compile(r"(?<![\wÁÉÍÓÚáéíóúñ@:])(" + "|".join(re.escape(n) for n in NOMBRES) + r")(?![\wáéíóúñ])", re.I)
DADO = r"\d*D\d+(?:\s?[+-]\s?\d*D?\d+)?|\d+"
RX_SAN = re.compile(rf"(?:tirada de Cordura[^.;()<]{{0,40}}?|Cordura[^.;()<]{{0,25}}?|pérdida de )\(?({DADO})\s?/\s?({DADO})\)?", re.I)

IGNORA = ("MrsEaves", "Marydale", "TheBoldFont", "1942report", "Typeka", "Chandler", "AmericanTypewriter", "806Typography",
          "Dymo", "Asturica", "ImpactLabelReversed", "AcuminPro", "PortadaText", "BookAntiqua")


def linea(ln):
    out = ""
    for s in ln["spans"]:
        t = s["text"].replace("\xad", "\x00")   # guion blando: marca de corte
        if not t.strip(): out += t; continue
        lead, core, tail = re.match(r"^(\s*)(.*?)(\s*)$", t, re.S).groups()
        core = html.escape(core, quote=False)
        if "Bold" in s["font"] or "Semibold" in s["font"]: core = f"<b>{core}</b>"
        if "Italic" in s["font"]: core = f"<i>{core}</i>"
        out += lead + core + tail
    return re.sub(r"\x00((?:</[bi]>)+)", lambda m: m.group(1) + "\x00", out).rstrip() if out.rstrip().endswith(("\x00</b>", "\x00</i>")) else out


def bloque(b):
    """Une las líneas del bloque quitando las repetidas (las cajas del libro llevan el texto duplicado como sombra)."""
    ls, previas = [], []
    for ln in b["lines"]:
        plano = "".join(s["text"] for s in ln["spans"]).strip()
        if not plano or plano in previas[-3:]: continue
        mitad = len(plano) // 2
        if len(plano) > 6 and plano[:mitad].strip() == plano[mitad:].strip():
            ln = {"spans": ln["spans"][: max(1, len(ln["spans"]) // 2)]}
        previas.append(plano); ls.append(linea(ln))
    t = ""
    for x in ls:
        if t.endswith("\x00"): t = t[:-1] + x.lstrip()
        else: t = (t + " " + x) if t else x
    t = re.sub(r"\x00\s*(?!$)", "", t)
    t = re.sub(r"</b>(\s*)<b>", r"\1", t); t = re.sub(r"</i>(\s*)<i>", r"\1", t)
    return re.sub(r"[ \t\n]+", " ", t).strip()


def enlaces(h):
    """Tiradas del texto -> enlaces CoC7."""
    h = RX_SAN.sub(lambda m: m.group(0) + f" @coc7.sanloss[sanMin:{m.group(1).replace(' ', '')},sanMax:{m.group(2).replace(' ', '')}]"
                   f"{{Cordura {m.group(1).replace(' ', '')}/{m.group(2).replace(' ', '')}}}", h)
    plano = h

    def hab(m, base):
        nombre = m.group(1)
        if nombre[0].islower() or (nombre.upper() in ("CON", "FUE", "DES", "INT", "POD") and nombre != nombre.upper()): return nombre
        antes = re.sub(r"<[^>]+>|@coc7\.[a-z]+\[[^\]]*\]", "", base[max(0, m.start() - 80):m.start()]).lower()
        if not re.search(r"(tirada|éxito|tiran|tirar|tire|tiren|dado de|supera|enfrentad)[^.;]*$", antes): return nombre
        dif, pos = 1, -1
        for k, v in DIF.items():
            for mm in re.finditer(rf"\b{k}\b", antes):
                if mm.start() > pos and not re.search(r"[.;]", antes[mm.end():]): dif, pos = v, mm.start()
        if nombre.lower() == "cordura": return f"@coc7.check[subtype:attrib,name:san]{{{nombre}}}"
        if nombre.lower() == "suerte": return f"@coc7.check[subtype:attrib,name:lck]{{{nombre}}}"
        etiqueta = nombre + {1: "", 2: " (Difícil)", 3: " (Extrema)", 4: " (Crítica)"}[dif]
        car = next((v for k, v in CAR.items() if k.lower() == nombre.lower()), None)
        if car: return f"@coc7.check[subtype:charac,name:{car},difficulty:{dif}]{{{etiqueta}}}"
        return f"@coc7.check[subtype:skill,name:{HAB_L[nombre.lower()][1]},difficulty:{dif}]{{{etiqueta}}}"

    # solo en el texto: no dentro de etiquetas ni de enlaces ya puestos
    out, pos = [], 0
    for m in re.finditer(r"<[^>]+>|@coc7\.[a-z]+\[[^\]]*\]\{[^}]*\}", plano):
        trozo = plano[pos:m.start()]
        out.append(RX_HAB.sub(lambda x: hab(type("M", (), {"group": lambda s, i: x.group(i), "start": lambda s: pos + x.start()})(), plano), trozo))
        out.append(m.group(0)); pos = m.end()
    trozo = plano[pos:]
    out.append(RX_HAB.sub(lambda x: hab(type("M", (), {"group": lambda s, i: x.group(i), "start": lambda s: pos + x.start()})(), plano), trozo))
    return "".join(out)


def tipo_de(b):
    s0 = b["lines"][0]["spans"][0]
    f, z = s0["font"], round(s0["size"])
    txt = "".join(s["text"] for l in b["lines"] for s in l["spans"]).strip()
    if any(f.startswith(x) for x in IGNORA): return None
    if f.startswith("Bison-Bold") and z == 18: return None          # cabecera corrida
    if f.startswith("Bison-Bold") and z >= 40: return "acto"
    if f.startswith("ImpactLabel") and z >= 17: return "h1"
    if f.startswith("ImpactLabel"): return "h3"
    if f.startswith("PerfectThought"): return "h2"
    if f.startswith("Bison-Bold") and z == 24: return "h2"
    if f.startswith("Bison"): return "h3" if len(txt) < 60 else "stat"
    if f.startswith(("ToxTypewriter", "BohemianTypewriter")): return "caja"
    if f.startswith("ACaslonPro-Semibold") and z >= 11: return "lema"
    if f.startswith("ACaslonPro-Bold") and len(txt) < 120 and re.search(r"\d{4}|Madrid|calle", txt): return "lugar"
    if f.startswith("ACaslonPro-Italic") and txt.startswith("—"): return "dialogo"
    return "p"


def main():
    doc = fitz.open(PDF)
    out = []
    for i, page in enumerate(doc):
        pag = i + 1
        if pag < 8 or pag in (13, 14, 15, 16, 189): continue
        for b in page.get_text("dict")["blocks"]:
            if b["type"] != 0 or not b["lines"] or b["bbox"][1] > 735: continue
            # un bloque del PDF puede llevar un título pegado al párrafo: se parte por líneas de distinto tipo de título
            runs = []
            for ln in b["lines"]:
                if not ln["spans"]: continue
                tl = tipo_de({"lines": [ln]})
                cab = tl in ("h1", "h2", "h3", "acto")
                if runs and runs[-1][0] == cab and (not cab or runs[-1][1] == tl): runs[-1][2].append(ln)
                else: runs.append([cab, tl, [ln]])
            for cab, tl, lns in runs:
                sub = {"lines": lns}
                t = tl if cab else tipo_de(sub)
                if not t: continue
                h = bloque(sub)
                if not re.sub(r"<[^>]+>", "", h).strip(): continue
                if t in ("h1", "h2", "h3", "acto"):
                    h = re.sub(r"<[^>]+>", "", h)
                    if out and out[-1]["tipo"] == t and out[-1]["pag"] == pag and len(out[-1]["html"]) < 40:
                        out[-1]["html"] += h if re.search(r"[A-Za-zÁÉÍÓÚáéíóú]$", out[-1]["html"]) and h[:1].islower() else " " + h
                        continue
                out.append({"pag": pag, "tipo": t, "html": h})
    # párrafos partidos por salto de columna o de página
    fus = []
    for x in out:
        if fus and x["tipo"] == fus[-1]["tipo"] and x["tipo"] in ("p", "caja") and not re.search(r"[.:?!»)…]\s*(</[bi]>)?$", fus[-1]["html"]):
            prev = fus[-1]["html"]
            fus[-1]["html"] = prev[:-1] + x["html"] if prev.endswith("\x00") else prev + " " + x["html"]
        else:
            fus.append(x)
    for x in fus:
        x["html"] = x["html"].replace("\x00", "")
        if x["tipo"] == "lema": x["html"] = re.sub(r"</b>.*$", "</b>", x["html"])
        if x["tipo"] in ("h1", "h2"): x["html"] = re.sub(r"^(\d+)\.\s*", r"\1. ", x["html"])
        if x["tipo"] in ("p", "caja", "dialogo", "stat"): x["html"] = enlaces(x["html"])
    (R / "content").mkdir(exist_ok=True)
    json.dump(fus, open(R / "content" / "libro.json", "w"), ensure_ascii=False, indent=0)
    n = sum(x["html"].count("@coc7.") for x in fus)
    print(f"content/libro.json: {len(fus)} bloques, {n} enlaces de tirada")


if __name__ == "__main__":
    main()
