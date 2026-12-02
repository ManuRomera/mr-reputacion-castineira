<p align="center">
  <img src="docs/img/banner.webp" alt="MR- La reputación del señor Castiñeira: género negro y Mitos de Cthulhu en el Madrid de 1986" width="100%">
</p>

<p align="center">
  <a href="https://github.com/ManuRomera"><img alt="Manu Romera · Digital RPG Design" src="https://raw.githubusercontent.com/ManuRomera/ManuRomera/main/badges/mr-firma.svg" height="28"></a>
  <img alt="Foundry VTT v13" src="https://img.shields.io/badge/Foundry%20VTT-v13-F5C518?style=for-the-badge">
  <img alt="CoC7 8.16" src="https://img.shields.io/badge/CoC7-8.16-2E5D3A?style=for-the-badge">
  <img alt="MR- Dirección" src="https://img.shields.io/badge/MR--%20Direcci%C3%B3n-integrado-B8860B?style=for-the-badge">
  <img alt="Castellano" src="https://img.shields.io/badge/idioma-ES-C8102E?style=for-the-badge">
  <img alt="Uso privado" src="https://img.shields.io/badge/uso-privado-444444?style=for-the-badge">
</p>

# MR- La reputación del señor Castiñeira

Madrid, julio de 1986. Una familia adinerada contrata, de forma extraoficial, a un grupo de expolicías para esclarecer el origen de unas
amenazas que pueden acabar con su reputación. Este módulo prepara para Foundry VTT la aventura de **Juan Vera «Sr. Perro»** (Shadowlands
Ediciones) para **La llamada de Cthulhu 7.ª edición**, completamente integrada con el sistema **CoC7** y con **MR- Dirección**.

> **Uso privado.** El texto del libro va dentro de los diarios: el módulo es para quien tiene el libro y no se publica.

## Qué trae

- **El libro entero en diarios** (prólogo, tres actos con sus quince capítulos, Dramatis Personae, historias alternativas, ambientación de
  la España de los ochenta, los Mitos y la cronología), con el estilo de aventura de CoC7 (claro y oscuro).
- **120 tiradas enlazadas**: cada «tirada Extrema de Psicología» o «pérdida de 1/1D4 de Cordura» del texto es un enlace de CoC7 que pide la
  tirada con su dificultad o la pérdida de Cordura con un clic. Las habilidades se enlazan por su identificador de CoC7 (CoC ID).
- **Investigadores pregenerados** (Carrasco, el Niño y el Rubio, más la Chiqui y la Mechas) con todas las habilidades, armas, equipo y trasfondo,
  y **PNJ** del Dramatis Personae con sus estadísticas: los Castiñeira, Michele, el Gordo, Frutos y sus hombres, Tárrega, el Manco y sus chicos,
  los desposeídos, el Servidor del Rey de Amarillo y los Tentáculos de Hastur; además, los secundarios con retrato.
- **Tomos y objetos de los Mitos** como objetos de CoC7: *Le Roi en Jaune*, el guion del segundo acto, las seis películas, el colgante con el
  Signo Amarillo, la tarjeta del Reparador, *La dinastía imperial en Europa*… y la habilidad nueva **Bajos fondos**.
- **Las 14 ayudas de juego** del libro como imágenes, enlazadas desde el texto donde se entregan.
- **31 escenas ilustradas** (lugares vacíos, para poner encima figuras de cuerpo entero) y **figuras propias** de cada personaje, con retrato y
  ficha redonda.
- **Banda sonora de época**: 32 obras completas de Chris Zabriskie (sintetizador oscuro, CC BY 4.0) en bucle sin costura, 9 ambientes y 17
  efectos (teléfono, contestador, máquina de escribir, VHS, Polaroid, campana del ring…).
- **Importación automática** en un mundo vacío y portada del mundo.

## Con MR- Dirección

La barra de dirección viene configurada escena a escena: música, efectos propios de cada lugar, reparto de figuras, ayudas de juego y el
capítulo que toca leer. Motivos con fundido cruzado (investigación, tensión, persecución, pelea, los Mitos, desposeídos, melancolía), relojes
(**Hasta el 25 de julio**, **La deuda con el Manco**, **Salirse del tiesto**, **El influjo de Hastur**) e hitos con las pistas principales.

## Instalación

1. Sistema **Call of Cthulhu 7th Edition** (8.x) y, recomendado, **MR- Dirección**.
2. Copia la carpeta del módulo en `Data/modules/mr-reputacion-castineira` y actívalo en el mundo.
3. En un mundo vacío la aventura se importa sola; si no, el módulo pregunta. Empieza por el diario **00 · Cómo usar este módulo**.

## Reconstruir

```bash
npm install
python3 tools/texto.py      # texto del libro -> content/libro.json (con las tiradas enlazadas)
python3 tools/ayudas.py     # ayudas de juego recortadas del PDF
python3 tools/arte.py gen && python3 tools/arte.py post   # escenas y figuras (Codex), marca MR
python3 tools/audio.py      # banda sonora (fuentes en «Trabajo CASTINEIRA/audio-fuentes»)
python3 tools/foundry.py    # aventura + paquete de MR- Dirección
node scripts/build.mjs      # compendio LevelDB y dist/mr-reputacion-castineira.zip
```

Créditos y licencias en [NOTICE.md](NOTICE.md).
