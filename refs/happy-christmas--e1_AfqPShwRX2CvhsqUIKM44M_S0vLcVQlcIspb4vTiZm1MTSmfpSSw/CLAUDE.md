# Flat lay navideño con cinta en forma de árbol sobre fondo bordó — referencia gráfica

> Anuncio de Navidad de una marca de cuidado de la piel: sobre un fondo bordó liso, una cinta roja, ramas de pino, piñas, esferas y cuatro productos forman la silueta de un árbol; la decisión que lo define es **el árbol dibujado con objetos reales sobre fondo plano**, con un titular dorado serif cursiva arriba.

**Fuente:** pin subido por el usuario (sin URL) · marca «Claymi Skincare» (pin titulado «Happy Christmas!»)  ·  **Formato:** 1080×1350 4:5  ·  **Ficha:** `ref.json` · **Medido:** `analysis.json`

## Composición
- Formato 4:5, eje central, simetría aproximada. Fondo bordó plano de borde a borde.
- **Logo** de la marca centrado (≈ 14 % del ancho) en y 3,5–12 %.
- **Titular** «MERRY CHRISTMAS!» en una línea, x 17–83 % (≈ 66 % del ancho), y 15,5–22,5 %; altura de mayúscula ≈ 5 % del alto.
- **Subtítulo** blanco, una línea, x 12–88 %, y 23–25,5 % (≈ 2,3 % del alto), pegado al titular.
- **Árbol de objetos** de y 26 % a 100 % y x 12–85 %: la **cinta roja** serpentea en zigzag (≈ 5 pasadas, cada una más ancha hacia abajo) y define la silueta triangular; sobre ella, **cuatro productos** (frasco con gotero, tarro, botella con dosificador y botella con bomba) repartidos en diagonal, ramas de pino, piñas y esferas rojas y doradas en los vértices.
- **Pie:** una línea blanca en y 93,5–96 % (≈ 1,8 % del alto) con el nombre de la marca en negrita.
- Los productos son pequeños (≈ 9–12 % del ancho cada uno) y están sobre la cinta, no tapándola. `zonas_calmas` (medio-der, medio-izq, arriba-der) coincide con los lados de la cuña del árbol, que se ven vacíos y refuerzan la silueta.
- **Orden de lectura:** 1.º el titular dorado, 2.º la silueta de árbol (por su cinta), 3.º los productos, 4.º el subtítulo y el pie.

## Tipografía
| Rol | Clasificación aparente | Peso | Caja | Tracking | Tamaño relativo |
|---|---|---|---|---|---|
| Titular | Serif didona **cursiva** de alto contraste, estrecha | Regular | Alta | Ajustado (≈ −0,01 em) | altura de mayúscula ≈ 5 % del alto |
| Subtítulo | Sans geométrica o humanista | Medium | Mixta | Normal | ≈ 2,3 % del alto |
| Pie | Sans humanista, nombre en Bold | Regular | Mixta | Normal | ≈ 1,8 % del alto |
| Logo | Serif didona con hoja en el centro (de marca) | — | Alta | — | ≈ 8 % del alto |

Pareja en Google Fonts: **Playfair Display Italic** (o *Bodoni Moda Italic*) para el titular y **Poppins** o **Plus Jakarta Sans** para el subtítulo.

## Color
| Rol | Hex | Medido o a ojo |
|---|---|---|
| Fondo bordó | #6C0E18 / #49070E | medido (`base`, ≈ 53 %) |
| Cinta roja (tono más claro que el fondo) | #923536 / #8D282E | medido |
| Sombras de cinta y piñas | #661E1F | medido |
| Luz cálida de la cinta | #AE7970 | medido |
| Titular dorado (degradado) | de ≈ #B8862B a ≈ #F0D58A | a ojo |
| Subtítulo y pie | ≈ #FFFFFF | a ojo |
| Pinos | ≈ #2F5233 | a ojo |
| Esferas doradas | ≈ #C9A24A | a ojo |

Luminancia media 0,24 (oscura). Contraste blanco sobre bordó ≈ 11:1; el dorado va de ≈ 4:1 (zona oscura del degradado) a ≈ 8:1 (zona clara) (calculados). Es una paleta tono sobre tono con un solo metal como acento.

## Imagen y elementos
- **Fotografía cenital de estudio (flat lay)**, luz difusa suave, sombras cortas y suaves bajo cada objeto.
- La cinta usa **brillo satinado** (zonas claras y oscuras) que da volumen y la separa del fondo, que es del mismo matiz.
- Objetos: ramas de pino reales, piñas, esferas rojas y doradas, cinta roja, productos blancos (que **contrastan por valor** contra el bordó).
- Sin textura de fondo, sin viñeta.
- **Cuánto se reemplaza con foto real:** todo es reemplazable por una foto real hecha por el equipo: un cartón o tela bordó, una cinta, ramas y los objetos de la campaña (víveres de una canasta, cajas, regalos). Es el método más sostenible de todos los 3D del tablero: **no necesita IA**.

## Qué la hace funcionar
1. **La silueta se dibuja con objetos:** la cinta crea el árbol y los objetos lo habitan; así el árbol se reconoce de lejos aunque cada objeto sea pequeño.
2. **Tono sobre tono con un único acento metálico:** bordó para todo, blanco para los productos, dorado solo en el titular y en pocas esferas. La mirada va al dorado.
3. **El texto vive en el aire de arriba** (≈ 25 % del alto) y el pie en una franja libre: nada se superpone a los objetos.
4. **Los productos blancos sobre el bordó** dan el máximo contraste de valor: son lo que el cuadro quiere vender, y son los que se ven primero después del titular.

## Adaptación a JER
- **Se conserva:** el flat lay cenital sobre un fondo plano bordó, la cinta que dibuja una silueta, el aire de 25 % arriba para el titular, el pie de una línea y el acento metálico solo en el titular.
- **Se cambia:**
  - Productos de belleza → **los objetos reales de la campaña**: los víveres de una canasta, cajas de la entrega, una vela, una Biblia.
  - Silueta de árbol → silueta de **estrella** o de **canasta**: el sentido de la campaña (familias que reciben) en lugar de un árbol anónimo.
  - Titular dorado cursivo (serif) → **sans extendida del logo** en crema o dorado liso (`var(--c-accent)`), con **inclinación de 9°**. Para mantener la elegancia serif sin romper la marca, la cursiva queda para una palabra de saludo.
  - «MERRY CHRISTMAS!» → «UNA NAVIDAD MÁS».
  - Logo de la marca → **logo de JER**, blanco, centrado arriba.
- **No hacer:** productos comerciales ni de belleza; esferas doradas en exceso (parece un anuncio de tienda); pino y piñas como decoración sola sin el objeto de la campaña (se pierde el mensaje); un árbol que opaque el sentido cristiano de la fecha.
- **Pieza del plan de JER donde encaja:** **post de feed 4:5 del avance semanal de la meta**, donde los objetos de la foto son los de las canastas ya entregadas. Copy: «UNA NAVIDAD MÁS» / «37 familias ya tienen su canasta» / pie «Meta: 100 familias · JER Iglesia».

## Receta de recreación (HTML)
- **Capas:** `.canvas` (`background: var(--c-primary)`) > foto del flat lay (`data-slot-bg="fondo"`, `background-size:cover`, banda de 26 % a 100 % con `mask-image: linear-gradient(transparent 0, #000 6%)`) > velo (opcional, `linear-gradient(rgba(0,0,0,.15), transparent 30%)`) > `.safe`.
- **Logo:** `<img data-slot-src="logo">`, `top: 3.5%; left:50%; width: 14%; transform:translateX(-50%)`.
- **Titular:** `font-size: calc(var(--u)*9.5)`, `line-height:1`, `text-align:center`, `font-style: italic` (solo si se conserva el serif); el degradado dorado se hace con `background: linear-gradient(95deg, #b8862b, #f0d58a 45%, #c79a3d); -webkit-background-clip:text; color:transparent`. Con la sans extendida: color plano `var(--c-accent)`.
- **Subtítulo:** `margin-top: calc(var(--u)*.8); font-size: calc(var(--u)*2.3); color: var(--c-paper)`.
- **Pie:** `position:absolute; bottom: 3.5%; font-size: calc(var(--u)*1.8)`; el nombre en `<strong>`.
- **Slots:** `logo`, `titulo`, `subtitulo`, `pie`, `fondo`.
- **Producción semanal:** una foto cenital en un fondo de cartulina o tela bordó (≈ 1 hora), con el objeto de la semana dentro de la silueta; la plantilla cambia solo el texto.

## Límites de esta observación
- El degradado dorado es una lectura a ojo: no se midió porque `analysis.json` solo toma la paleta de los píxeles dominantes (bordó).
- La fuente exacta del titular y del logo no se puede saber; el logo es de la marca y no aplica.
- No se pueden saber las luces y el diseño del estudio fotográfico; las proporciones son sobre el preview de 1024×1280 y la imagen es de 1080×1350.
