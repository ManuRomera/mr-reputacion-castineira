# Cambios

## 1.3.1 — 19 de diciembre de 2026

- **Primer plano sin cortes:** al mover una ficha o cambiar de ánimo, la elevación de los pies se ajusta cuando acaba la animación, en vez de cortarla. El fundido de *MR- Dirección* (0.18.3) entre ánimos y el desplazamiento de las fichas se ven ahora enteros. Probado en v13 y v14.

## 1.3.0 — 5 de diciembre de 2026

- **Delante y detrás de verdad.** Cada objeto de primer plano es ahora una baldosa propia, recortada a su silueta y colocada a la
  altura de su base. Cada ficha toma la altura de sus pies al colocarla y al moverla, así que tras la camilla del Anatómico, las sillas
  del celador o el sillón de la residencia queda tapada, y si se pone delante queda encima. Antes, la baldosa única tapaba también a
  quien estaba delante del objeto. La elevación no se muestra junto a la ficha.
- Los recortes siguen la inclinación del suelo: el suelo que queda delante de una mesa o una barra ya no entra en la pieza ni
  tapa los pies de las fichas. Las dos mesas del fondo del Penta van por separado.
- La marca animada va por encima de todo.
- Comprobado en Foundry VTT v13 (351) y v14 (371) con CoC7 8.16 y MR- Dirección 0.13.0.
- Los mundos importados con una versión anterior se ponen al día solos al cargar: se cambia la baldosa antigua por las nuevas y se
  ordenan las fichas que ya estaban puestas.

*English.* **Proper in front and behind.** Every foreground object is now its own tile, cut to its silhouette and placed at the height
of its base. Each token takes the height of its feet when it is placed or moved, so it is hidden behind the dissecting table, the
caretaker's chairs or the residence armchair, and drawn on top when it stands in front. Before, the single full-scene tile also
covered tokens standing in front of the object. The elevation is not shown next to the token. Cut-outs follow the slope of the floor, so the floor in front of a table or bar no longer
covers tokens' feet. The animated MR mark sits above everything. Tested on Foundry VTT v13 (351) and v14 (371). Worlds imported with an earlier version are updated on load: the old tile is replaced and existing tokens are re-sorted.

## 1.2.0 — 3 de diciembre de 2026

- **Primer plano delante de las fichas.** En 28 escenas, los objetos que quedan cerca de la cámara (escritorios, mesas, barras,
  taburetes, sillas, vitrinas, la silla de ruedas, la camilla, el mostrador de Afrodita, la tumba, las estatuas de Carcosa, los cubos
  de basura y la cabina…) van en una baldosa por encima de las fichas: los personajes quedan al otro lado y tapados en parte.
  El recorte sigue la silueta real de cada objeto, calculada con un mapa de profundidad del fondo.
- Puntos de colocación detrás de esos objetos (Clara tras el escritorio del despacho, Dalmiro tras la mesa de su piso, los
  investigadores tras la camilla del Anatómico…), con el tamaño correcto aunque los pies queden ocultos.
- Los mundos importados con una versión anterior reciben las baldosas solos al cargar el mundo.

## 1.1.0 — 3 de diciembre de 2026

- **Perspectiva calibrada escena a escena en MR- Dirección.** Cada uno de los 30 fondos se ha medido con objetos de tamaño conocido
  (puertas, mesas, barras, armarios, el ring…) para fijar su horizonte y su escala, y trae puntos de colocación sobre el suelo libre:
  las figuras salen a la altura correcta y no subidas a mesas o taburetes. El porche del chalet de Los Molinos es un plano elevado.
- **El cuadro de selección ya no crece con la figura**: se queda en una casilla a los pies y el tamaño va en la escala de la imagen
  (requiere MR- Dirección 0.13.0 o posterior).
- Comprobado en Foundry colocando el reparto de las 31 escenas.

## 1.0.1 — 2 de diciembre de 2026

- Descripción actualizada en el gestor de módulos de Foundry VTT.
- Instalación desde la URL del manifiesto documentada en el README.

## 1.0.0 — 2 de diciembre de 2026

Primera versión.

- El libro completo en nueve diarios con el estilo de aventura de CoC7 y 120 tiradas y pérdidas de Cordura enlazadas al sistema.
- 26 fichas de CoC7: los tres investigadores pregenerados y sus versiones femeninas, el Dramatis Personae con estadísticas, criaturas y secundarios.
- Tomos y objetos de los Mitos, armas de la época y la habilidad Bajos fondos.
- 14 ayudas de juego, 31 escenas ilustradas con su marca animada y figuras de cuerpo entero propias.
- Banda sonora de Chris Zabriskie (CC BY 4.0) y efectos CC0 de Freesound.
- Paquete de MR- Dirección: música, efectos, figuras, ayudas y lectura por escena; motivos, relojes e hitos.
- Importación automática en un mundo vacío, portada del mundo y piel «Madrid, 1986» para fichas y tiradas.
