"""Datos de juego de «La reputación del señor Castiñeira» tal y como vienen en el libro (Dramatis Personae y Los investigadores).
En el libro CAR = APA y EST = EDU. Lo que el libro no da (Cordura de PNJ, PM, MOV) sale de las reglas: COR = POD, PM = POD/5."""

# arma: (nombre, habilidad, %, daño, alcance_m, disparos_por_turno, munición, suma_BD, avería)
PELEA = ("Desarmado", "Combatir (Pelea)", None, "1D3", 0, 1, 0, True, None)

ACTORES = [
    # ---------------- investigadores pregenerados ----------------
    dict(slug="carrasco", nombre="Jesús Carrasco «el Zorro»", tipo="character", carpeta="Investigadores",
         car=dict(str=40, con=65, siz=45, dex=55, app=55, int=85, pow=80, edu=90), pv=11, suerte=50, mov=7, bd="0", corp=0,
         edad=47, ocupacion="Periodista de sucesos en El Caso (antiguo miembro de la Brigada Político-Social)", residencia="Madrid",
         hab={"Bajos fondos": 10, "Buscar libros": 55, "Ciencia (Forense)": 50, "Crédito": 35, "Derecho": 40, "Descubrir": 60, "Escuchar": 50,
              "Fotografía": 20, "Intimidar": 40, "Medicina": 36, "Otras lenguas (Francés)": 36, "Persuasión": 60, "Primeros auxilios": 60,
              "Psicología": 75, "Sigilo": 40, "Combatir (Pelea)": 35, "Armas de fuego (Arma corta)": 40},
         armas=[PELEA, ("Defensa extensible", "Combatir (Pelea)", None, "1D8", 0, 1, 0, True, None),
                ("Pistola Gabilondo «Ruby»", "Armas de fuego (Arma corta)", None, "1D8", 15, 3, 6, False, 100)],
         equipo=["Petaca con whisky", "Paquete de Celtas", "Maletín de interrogatorio"],
         contactos="Compañeros de redacción de El Caso. Personal del Anatómico Forense. Antiguos mandos policiales y dirigentes franquistas.",
         lema="Antiguo miembro de la Brigada Político-Social. En la actualidad periodista de «El Caso». Aún sueña con el cadáver de su sobrina. Varón, 47 años, 1,66 m, 56 kg. Pelo negro teñido. Ojos tristes.",
         seccion=("acto", "JESÚS CARRASCO")),
    dict(slug="nino", nombre="Roberto «el Niño» López", tipo="character", carpeta="Investigadores", alt="chiqui", alt_nombre="«la Chiqui»",
         car=dict(str=85, con=80, siz=75, dex=70, app=65, int=55, pow=45, edu=60), pv=15, suerte=50, mov=8, bd="+1D4", corp=1,
         edad=29, ocupacion="Expolicía de la brigada criminal; boxeador en combates ilegales", residencia="Madrid",
         hab={"Bajos fondos": 35, "Crédito": 5, "Charlatanería": 45, "Descubrir": 60, "Encanto": 45, "Ciencia (Farmacología)": 36, "Intimidar": 50,
              "Psicología": 35, "Saltar": 50, "Seguir rastros": 35, "Sigilo": 35, "Trepar": 35, "Combatir (Pelea)": 70, "Esquivar": 50},
         armas=[PELEA], equipo=["Placa de policía falsa", "Bolsa con cocaína", "Paquete de Fortuna", "Zippo"],
         contactos="Antiguos compañeros de la policía. Camellos y traficantes.",
         lema="Antes promesa de la policía antidroga. Ahora boxeador de mediopelo enganchado a la coca que se siente muerto por dentro. Varón, 29 años, 1,86 m, 87 kg. Pelo moreno. Ojos apagados.",
         seccion=("acto", "ROBERTO")),
    dict(slug="rubio", nombre="Alberto Temprado «el Rubio»", tipo="character", carpeta="Investigadores", alt="mechas", alt_nombre="«la Mechas»",
         car=dict(str=45, con=60, siz=55, dex=85, app=60, int=85, pow=65, edu=45), pv=11, suerte=80, mov=8, bd="0", corp=0,
         edad=38, ocupacion="Chorizo de poca monta y conductor experto", residencia="Madrid (nacido en Lavapiés)",
         hab={"Bajos fondos": 60, "Cerrajería": 61, "Charlatanería": 40, "Conducir automóvil": 65, "Crédito": 5, "Descubrir": 45, "Electricidad": 40,
              "Escuchar": 40, "Juego de manos": 35, "Lengua propia (Cheli)": 65, "Sigilo": 70, "Tasación": 40, "Trepar": 45, "Combatir (Pelea)": 50, "Esquivar": 47},
         armas=[PELEA, ("Navaja de 7 muelles de Albacete", "Combatir (Pelea)", None, "1D4+2", 0, 1, 0, True, None)],
         equipo=["Verdugo de lana negro", "Juego de ganzúas", "3 billetes de 1.000 pesetas", "Peugeot 505 blanco"],
         contactos="Camellos, chorizos, matones, peristas, prostitutas… Conoce a todo el mundo en los bajos fondos.",
         lema="Chorizo de poca monta. Experto conductor. Pese a conocer a todo el mundo no hay día que no se sienta solo. Varón, 38 años, 1,87 m, 59 kg. Pelo rubio. Ojos ojerosos.",
         seccion=("acto", "ALBERTO TEMPRADO")),

    # ---------------- Dramatis Personae ----------------
    dict(slug="ruben", nombre="Rubén Castiñeira", tipo="npc", carpeta="El culto", lema="Portador de la máscara pálida",
         car=dict(str=55, con=40, siz=70, dex=50, app=35, int=45, pow=80, edu=60), pv=11, cor=0, bd="+1D4", corp=1, edad=46,
         ocupacion="Dueño de Galerías Milán; heredero de Hastur", hab={"Crédito": 90, "Descubrir": 45, "Escuchar": 45, "Combatir (Pelea)": 55},
         armas=[PELEA], san_perdida=("1D2", "1D6+1"),
         notas="Mientras esté en Carcosa es inmune al daño de las armas de fuego. Regenera un Punto de Vida por cada dos estatuas que sigan en pie.",
         seccion=("h2", "RubÉn CastiÑeira")),
    dict(slug="clara", nombre="Clara Castiñeira", tipo="npc", carpeta="El culto", lema="Hermana manipuladora y obsesiva por el control",
         car=dict(str=55, con=70, siz=60, dex=65, app=70, int=90, pow=80, edu=75), pv=13, cor=0, bd="0", corp=0, edad=50,
         ocupacion="Cerebro del culto del Triángulo de las dos lunas (se hace pasar por Araceli Montero)",
         hab={"Buscar libros": 75, "Crédito": 90, "Descubrir": 55, "Encanto": 90, "Escuchar": 75, "Otras lenguas (Francés)": 65, "Persuasión": 90,
              "Psicología": 75, "Combatir (Pelea)": 25}, armas=[PELEA], seccion=("h2", "Clara CastiÑeira")),
    dict(slug="mikel", nombre="Mikel Goikotxea (Michele Goicoccini)", tipo="npc", carpeta="El culto", lema="Director de cine X",
         car=dict(str=55, con=50, siz=70, dex=50, app=70, int=65, pow=45, edu=65), pv=12, cor=0, bd="+1D4", corp=1, edad=45,
         ocupacion="Productor de Afrodita films", hab={"Combatir (Pelea)": 25}, armas=[PELEA],
         notas="Se encuentra en estado catatónico, por lo que difícilmente podrá usar ninguna habilidad.", seccion=("h2", "Mikel Goikotxea")),
    dict(slug="gordo", nombre="Comisario Gregorio Silvestre «el Gordo»", tipo="npc", carpeta="Policía", lema="El Reparador de reputaciones",
         car=dict(str=65, con=65, siz=80, dex=65, app=65, int=70, pow=60, edu=60), pv=15, cor=60, bd="+1D4", corp=1, edad=65,
         ocupacion="Comisario del distrito Centro", hab={"Bajos fondos": 65, "Charlatanería": 50, "Crédito": 55, "Descubrir": 65, "Escuchar": 65,
              "Intimidar": 75, "Persuasión": 90, "Psicología": 60, "Combatir (Pelea)": 50, "Armas de fuego (Arma corta)": 50},
         armas=[PELEA, ("Super STAR 9 mm", "Armas de fuego (Arma corta)", None, "1D10", 18, 3, 8, False, 100)], seccion=("h2", "Gregorio Silvestre")),
    dict(slug="frutos", nombre="Comisario Agustín Frutos Lamela", tipo="npc", carpeta="Policía", lema="Marioneta bajo las órdenes del Reparador",
         car=dict(str=50, con=55, siz=65, dex=50, app=65, int=55, pow=50, edu=75), pv=12, cor=50, bd="0", corp=0, edad=44,
         ocupacion="Comisario del distrito Fuencarral-El Pardo", hab={"Bajos fondos": 30, "Charlatanería": 65, "Ciencia (Forense)": 35,
              "Conducir automóvil": 55, "Descubrir": 35, "Escuchar": 35, "Intimidar": 35, "Persuasión": 35, "Psicología": 45, "Combatir (Pelea)": 45,
              "Armas de fuego (Arma corta)": 45},
         armas=[PELEA, ("Defensa", "Combatir (Pelea)", None, "1D3", 0, 1, 0, True, None),
                ("STAR 28 PK", "Armas de fuego (Arma corta)", None, "1D10", 15, 3, 15, False, 100)], seccion=("h2", "AgustÍn Frutos")),
    dict(slug="hombre-frutos", nombre="Hombre de Frutos", tipo="npc", carpeta="Policía", lema="Policía nacional al servicio de Frutos", generico=True,
         car=dict(str=60, con=50, siz=65, dex=50, app=50, int=65, pow=50, edu=50), pv=12, cor=50, bd="+1D4", corp=1,
         ocupacion="Agente o inspector de la Policía Nacional", hab={"Bajos fondos": 30, "Conducir automóvil": 55, "Descubrir": 60, "Escuchar": 60,
              "Intimidar": 50, "Psicología": 60, "Seguir rastros": 45, "Sigilo": 35, "Combatir (Pelea)": 45, "Armas de fuego (Arma corta)": 60},
         armas=[PELEA, ("Defensa", "Combatir (Pelea)", None, "1D6", 0, 1, 0, True, None),
                ("STAR 28 PK", "Armas de fuego (Arma corta)", None, "1D10", 15, 3, 15, False, 100)],
         texto="Agentes e inspectores de Policía al servicio de Frutos y, por lo tanto, del Reparador y de los Castiñeira."),
    dict(slug="gines", nombre="Comisario Ginés Tárrega Marín", tipo="npc", carpeta="Policía", lema="Aún quedan policías honrados",
         car=dict(str=60, con=55, siz=70, dex=50, app=60, int=75, pow=55, edu=70), pv=12, cor=55, bd="+1D4", corp=1, edad=45,
         ocupacion="Comisario de homicidios", hab={"Bajos fondos": 35, "Ciencia (Forense)": 60, "Derecho": 35, "Descubrir": 65, "Encanto": 45,
              "Escuchar": 60, "Intimidar": 35, "Persuasión": 50, "Psicología": 60, "Combatir (Pelea)": 45, "Armas de fuego (Arma corta)": 65},
         armas=[PELEA, ("STAR 28 PK", "Armas de fuego (Arma corta)", None, "1D10", 15, 3, 15, False, 100)], seccion=("h2", "GinÉs TÁrrega")),
    dict(slug="manco", nombre="Osvaldo Jiménez Pavía «el Manco»", tipo="npc", carpeta="Bajos fondos", lema="Traficante y proxeneta conocido en los bajos fondos madrileños",
         car=dict(str=55, con=75, siz=45, dex=45, app=40, int=85, pow=75, edu=65), pv=12, cor=75, bd="0", corp=0, edad=50,
         ocupacion="Señor del crimen", hab={"Bajos fondos": 90, "Contabilidad": 35, "Crédito": 65, "Derecho": 25, "Descubrir": 70, "Escuchar": 35,
              "Esquivar": 50, "Intimidar": 70, "Psicología": 70, "Tasación": 45, "Combatir (Pelea)": 35, "Armas de fuego (Arma corta)": 50},
         armas=[PELEA, ("Luger", "Armas de fuego (Arma corta)", None, "1D10", 15, 3, 8, False, 99)], seccion=("h2", "Osvaldo")),
    dict(slug="chico-manco", nombre="Chico del Manco", tipo="npc", carpeta="Bajos fondos", lema="Matón", generico=True,
         car=dict(str=80, con=50, siz=75, dex=50, app=50, int=50, pow=50, edu=50), pv=12, cor=50, bd="+1D4", corp=1,
         ocupacion="Matón de gimnasio", hab={"Bajos fondos": 45, "Conducir automóvil": 45, "Descubrir": 40, "Escuchar": 40, "Intimidar": 70,
              "Psicología": 35, "Sigilo": 35, "Combatir (Pelea)": 60, "Armas de fuego (Arma corta)": 30},
         armas=[PELEA, ("Revólver Gabilondo", "Armas de fuego (Arma corta)", None, "1D8", 15, 3, 6, False, 100)],
         texto="En su mayoría son matones de gimnasio, muchos de ellos hormonados con esteroides. Salvo los dos matones que siempre acompañan al Manco, "
               "los demás no suelen ir armados. Sin embargo, si la cosa se complica, el Manco no dudará en proveerles de revólveres."),
    dict(slug="desposeido", nombre="Desposeído", tipo="npc", carpeta="Desposeídos y criaturas", lema="Adicto a la heroína bajo el influjo de Hastur", generico=True,
         car=dict(str=80, con=50, siz=75, dex=50, app=50, int=50, pow=50, edu=50), pv=10, cor=0, bd="0", corp=0,
         ocupacion="Heroinómano en trance", hab={"Bajos fondos": 45, "Descubrir": 40, "Esquivar": 40, "Forma física": 45, "Sigilo": 75, "Combatir (Pelea)": 45},
         armas=[PELEA, ("Navaja", "Combatir (Pelea)", None, "1D4+2", 0, 1, 0, False, None)],
         notas="Mientras está en trance con Hastur, es inmune a las tiradas de CON para evitar caer inconsciente al recibir daño.",
         seccion=("h2", "DESPOSEÍDO")),
    dict(slug="servidor", nombre="Servidor del Rey de Amarillo", tipo="creature", carpeta="Desposeídos y criaturas", lema="Montura estelar", generico=True,
         car=dict(str=90, con=50, siz=90, dex=90, int=50, pow=50), pv=14, bd="+1D6", corp=2, mov=5, armadura=2, san_perdida=("1", "1D6"),
         hab={"Combatir (Pelea)": 55, "Esquivar": 45},
         armas=[("Garras", "Combatir (Pelea)", None, "1D6", 0, 1, 0, True, None),
                ("Morder y apresar (maniobra)", "Combatir (Pelea)", None, "1D6", 0, 1, 0, False, None)],
         notas="Morder y apresar: además, cada turno, incluido el primero, la víctima pierde 3D10 de FUE por drenaje de sangre. Protección: 2 puntos de piel correosa.",
         seccion=("h2", "servidor del rey de amarillo")),
    dict(slug="tentaculos", nombre="Tentáculos de Hastur", tipo="creature", carpeta="Desposeídos y criaturas", lema="Criatura no terrenal", generico=True,
         car=dict(str=80, con=120, siz=80, dex=50), pv=20, bd="+1D4", corp=1, mov=7, san_perdida=("0", "1D6"),
         hab={"Combatir (Pelea)": 35},
         armas=[("Golpear", "Combatir (Pelea)", None, "1D3", 0, 1, 0, True, None),
                ("Agarrar (maniobra)", "Combatir (Pelea)", None, "0", 0, 1, 0, True, None)],
         notas="Agarrar: si tiene éxito, comienza a constreñir a su presa, causándole cada turno daño igual a su bonificación al daño a la vez que le "
               "absorbe la esencia vital, drenándole 2D10 puntos permanentes de CON. Las armas de fuego le causan daño mínimo. Regenera 3 Puntos de Vida por turno.",
         seccion=("h2", "TENTÁCULOS DE HASTUR")),

    # ---------------- otros PNJ (sin estadísticas en el libro: características medias) ----------------
    dict(slug="dalmiro", nombre="Dalmiro Lagares Garrido", tipo="npc", carpeta="Otros personajes", lema="El chantajista", otros="Lagares Garrido"),
    dict(slug="juan-carlitos", nombre="Jorge Portugués «Juan Carlitos»", tipo="npc", carpeta="Otros personajes", lema="Interno del sanatorio La Barranca", otros="Portugués, Jorge"),
    dict(slug="ernesto", nombre="Ernesto Almendral de Castro", tipo="npc", carpeta="Otros personajes", lema="Gerente de Galerías Milán", otros="Almendral de Castro"),
    dict(slug="gervasio", nombre="Gervasio Montero López", tipo="npc", carpeta="Otros personajes", lema="Dueño de la Venta Montero", otros="Montero López, Gervasio"),
    dict(slug="sara", nombre="Sara Campoamor Martínez", tipo="npc", carpeta="Otros personajes", lema="La chica de El Pardo", otros="Campoamor Martínez"),
    dict(slug="gamez", nombre="Benito Gámez Navarro", tipo="npc", carpeta="Otros personajes", lema="Antiguo empleado de las galerías", otros="Gámez Navarro"),
    dict(slug="alambres", nombre="Adela Ocaña Cortés «la Alambres»", tipo="npc", carpeta="Otros personajes", lema="Camello de los recreativos", otros="Ocaña Cortés"),
    dict(slug="navalon", nombre="Doctora Jacinta Navalón Prieto", tipo="npc", carpeta="Otros personajes", lema="Al cargo del sanatorio La Barranca", otros="Navalón Prieto"),
    dict(slug="maria", nombre="María Ulloa García", tipo="npc", carpeta="Otros personajes", lema="Sirvienta de los Castiñeira", otros="Ulloa García"),
]

# Habilidades base que se añaden a los investigadores si el libro no da otro valor (era moderna, 1986).
BASE = {"Antropología": 1, "Arqueología": 1, "Buscar libros": 20, "Cerrajería": 1, "Charlatanería": 5, "Contabilidad": 5, "Crédito": 0,
        "Derecho": 5, "Descubrir": 25, "Disfrazarse": 5, "Electricidad": 10, "Electrónica": 1, "Encanto": 15, "Escuchar": 20, "Historia": 5,
        "Informática": 5, "Intimidar": 15, "Juego de manos": 10, "Lanzar": 20, "Mecánica": 10, "Medicina": 1, "Mitos de Cthulhu": 0, "Nadar": 20,
        "Naturaleza": 10, "Ocultismo": 5, "Orientarse": 10, "Persuasión": 10, "Primeros auxilios": 30, "Psicología": 10, "Saltar": 20,
        "Seguir rastros": 10, "Sigilo": 20, "Tasación": 5, "Trepar": 20, "Conducir automóvil": 20, "Combatir (Pelea)": 25,
        "Armas de fuego (Arma corta)": 20, "Armas de fuego (Fusil/Escopeta)": 25, "Bajos fondos": 5}

S = "systems/CoC7/assets/icons/skills/"
TABLA_HAB = {
    "Antropología": ("anthropology", "anthropology"), "Arqueología": ("archaeology", "archaeology"), "Buscar libros": ("library-use", "library_use"),
    "Cerrajería": ("locksmith", "locksmith"), "Charlatanería": ("fast-talk", "fast_talk"), "Contabilidad": ("accounting", "accounting"),
    "Crédito": ("credit-rating", "credit_rating"), "Derecho": ("law", "law"), "Descubrir": ("spot-hidden", "spot_hidden"),
    "Disfrazarse": ("disguise", "disguise"), "Electricidad": ("electrical-repair", "electrical_repair"), "Electrónica": ("electronics", "electronics"),
    "Encanto": ("charm", "charm"), "Escuchar": ("listen", "listen"), "Esquivar": ("dodge", "dodge"), "Historia": ("history", "history"),
    "Informática": ("computer-use", "computer_use"), "Intimidar": ("intimidate", "intimidate"), "Juego de manos": ("sleight-of-hand", "sleight_of_hand"),
    "Lanzar": ("throw", "fighting_throw"), "Mecánica": ("mechanical-repair", "mechanical_repair"), "Medicina": ("medicine", "medicine"),
    "Mitos de Cthulhu": ("cthulhu-mythos", "cthulhu_mythos"), "Nadar": ("swim", "swim"), "Naturaleza": ("natural-world", "natural_world"),
    "Ocultismo": ("occult", "occult"), "Orientarse": ("navigate", "navigate"), "Persuasión": ("persuade", "persuade"),
    "Primeros auxilios": ("first-aid", "first_aid"), "Psicología": ("psychology", "psychology"), "Saltar": ("jump", "jump"),
    "Seguir rastros": ("track", "track"), "Sigilo": ("stealth", "stealth"), "Tasación": ("appraise", "appraise"), "Trepar": ("climb", "climb"),
    "Conducir automóvil": ("drive-auto", "drive_auto"), "Combatir (Pelea)": ("fighting-brawl", "fighting_brawl"),
    "Armas de fuego (Arma corta)": ("firearms-handgun", "firearms_handgun"), "Armas de fuego (Fusil/Escopeta)": ("firearms-rifle-shotgun", "firearms_rifle_shotgun"),
    "Ciencia (Forense)": ("science-forensics", "science_forensics"), "Ciencia (Farmacología)": ("science-pharmacy", "science_pharmacy"),
    "Fotografía": ("art-craft-photography", "art_craft_photography"),
}
ESPECIALIDAD = {"Combatir": "Combatir", "Armas de fuego": "Armas de fuego", "Ciencia": "Ciencia", "Otras lenguas": "Otras lenguas", "Lengua propia": "Lengua propia"}


def hab_info(nombre):
    """-> (CoC ID o None, icono, especialidad o None, nombre de la habilidad)."""
    esp, sub = None, nombre
    if "(" in nombre:
        base, s = nombre.split("(", 1)
        if base.strip() in ESPECIALIDAD: esp, sub = ESPECIALIDAD[base.strip()], s.rstrip(")").strip()
    if nombre in TABLA_HAB:
        cid, ico = TABLA_HAB[nombre]
        if nombre == "Fotografía": esp, sub = "Arte/Artesanía", "Fotografía"
        return f"i.skill.{cid}", S + ico + ".svg", esp, sub
    if esp == "Otras lenguas": return "i.skill.language-any", S + "language.svg", esp, sub
    if esp == "Lengua propia": return "i.skill.language-own", S + "language.svg", esp, sub
    return None, S + ("stealth.svg" if nombre == "Bajos fondos" else "jump.svg"), esp, sub


TOMOS = [
    dict(slug="le-roi-en-jaune", nombre="Le Roi en Jaune (libreto medio quemado)", idioma="Francés", cordura="1D8", mitos=(1, 2), porcentaje=15,
         estudio=(9, "CoC7.weeks"), img="icons/sundries/books/book-worn-brown-grey.webp",
         desc="<p>Copia medio quemada de la obra de teatro <i>El Rey de Amarillo</i> (París, 1889) con el Triángulo de las dos lunas en la cubierta. "
              "Clara Castiñeira obtuvo de ella los rituales del culto y Michele basó en ella su adaptación. Está abierta por la escena del ritual "
              "(ayuda de juego 12).</p><p>Pese a que no está completa, leerla es tan peligroso como una fuente de saber de los Mitos; el tiempo de "
              "lectura se triplica por su mal estado (3 semanas × 3).</p>"),
    dict(slug="guion-segundo-acto", nombre="El rey de amarillo, segundo acto (guion de Michele Goicoccini)", idioma="Castellano", cordura="1D4", mitos=(1, 2),
         porcentaje=6, estudio=(1, "CoC7.days"), img="icons/sundries/documents/document-sealed-brown-red.webp",
         desc="<p>Adaptación cinematográfica del ritual que abrió la puerta a Hastur. Los puntos de Mitos obtenidos al leer el guion cuentan para el máximo "
              "que se puede obtener por leer el original en francés.</p>"),
]
PELICULAS = ("<p>Seis cintas de vídeo sin registro rotuladas «Acto primero», numeradas del uno al seis, «Una producción de Michele Goicoccini». "
             "Cada una protagonizada por una de las Pléyades: Maya, Celeno, Alcíone, Electra, Estérope y Táigete.</p>"
             "<p><b>Ver cada película</b> conlleva una pérdida de @coc7.sanloss[sanMin:1,sanMax:1D4+1]{Cordura 1/1D4+1} y permite una tirada de "
             "@coc7.check[subtype:charac,name:int,difficulty:3]{Inteligencia}: Extrema tras ver la primera, Difícil tras la segunda, Normal tras la "
             "tercera y con un dado de bonificación para las demás. Pasarla permite entender el mensaje que ocultan (y ganar 5 puntos de Mitos de Cthulhu).</p>")
OBJETOS = [
    ("colgante-signo", "Colgante con el Signo Amarillo", "icons/equipment/neck/amulet-geometric-gold-red.webp",
     "<p>Colgante de oro puro con el Triángulo de las dos lunas que llevaba la elegida. Quien posee una representación del Signo atrae la atención de "
     "Hastur, pero está protegido de su ira.</p><p>Quien ya ha abierto su mente a Carcosa ve la forma auténtica del Signo: "
     "@coc7.sanloss[sanMin:1D4+1,sanMax:2D6]{Cordura 1D4+1/2D6} (solo la primera vez).</p>"),
    ("peliculas-acto-primero", "Películas «Acto primero» (seis cintas)", "icons/sundries/documents/document-symbol-eye.webp", PELICULAS),
    ("cinta-dalmiro", "Cinta de vídeo copiada por Dalmiro", "icons/sundries/documents/document-symbol-eye.webp",
     "<p>Copia de una de las películas que forman el primer acto de <i>El Rey de Amarillo</i>, hecha por Dalmiro en Afrodita films el domingo 13.</p>" + PELICULAS),
    ("informe-cabanas", "Informe Cabañas", "icons/sundries/documents/document-official-capital.webp",
     "<p>Ficha médica del sanatorio Santo Ángel de la Guarda (La Barranca) a nombre de Rubén Cabañas, el nombre falso con el que ingresó Rubén Castiñeira (ayuda de juego 9).</p>"),
    ("tarjeta-reparador", "Tarjeta de Armaduras y Aceros Las Lunas Toledanas", "icons/sundries/documents/document-torn-diagram-tan.webp",
     "<p>Tarjeta con el número del contestador del Reparador (ayuda de juego 2). No existe ninguna armería con ese nombre.</p>"),
    ("dinastia-imperial", "La dinastía imperial en Europa", "icons/sundries/books/book-embossed-gold-red.webp",
     "<p>Tomo manuscrito por muchas manos con genealogías de poder que empiezan en Hastur y pasan por Julio César, Carlomagno o Napoleón. "
     "En la última página escrita: Francisco Franco Bahamonde, del que salen dos líneas, una al monarca (tachada con saña) y otra a Rubén Castiñeira.</p>"),
]
ITEM_ICONO = {
    "Petaca con whisky": "icons/consumables/drinks/alcohol-spirits-bottle-blue.webp", "Paquete de Celtas": "icons/sundries/misc/pipe-wooden-straight-brown.webp",
    "Maletín de interrogatorio": "icons/containers/chest/chest-reinforced-steel-cherry.webp", "Placa de policía falsa": "icons/commodities/treasure/token-gold-cross.webp",
    "Bolsa con cocaína": "icons/consumables/potions/potion-bottle-corked-white.webp", "Paquete de Fortuna": "icons/sundries/misc/pipe-wooden-straight-brown.webp",
    "Zippo": "icons/sundries/lights/torch-black.webp", "Verdugo de lana negro": "icons/equipment/head/hood-cloth-blue-white.webp",
    "Juego de ganzúas": "icons/tools/hand/lockpicks-steel-grey.webp", "3 billetes de 1.000 pesetas": "icons/commodities/currency/coins-plain-stack-gold-yellow.webp",
    "Peugeot 505 blanco": "icons/sundries/misc/key-brass.webp",
}
