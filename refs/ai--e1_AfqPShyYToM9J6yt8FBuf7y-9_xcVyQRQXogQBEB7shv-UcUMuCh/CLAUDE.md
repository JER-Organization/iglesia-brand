# Bola de terciopelo rojo con 2026 en serif gigante — referencia gráfica

> Story navideña de un solo objeto: una bola de terciopelo recortada por el borde izquierdo y un año en serif blanco de tamaño extremo (≈ 41 % del alto) que se apoya en ella, sobre un degradado rojo liso. Primera lámina de un trío (bola roja, árbol verde, cascabeles) que repite el mismo esqueleto.

**Fuente:** pin sin URL pública · contenido de instagram.com/belaiakate (serie «Новогодние AI генерации»)  ·  **Formato:** 1080×1920 9:16  ·  **Ficha:** `ref.json` · **Medido:** `analysis.json`

## Composición
Medidas leídas sobre el preview de 720×1280 y pasadas a % del cuadro.
- **Objeto:** la bola ocupa de x = 0 a 65 % y de y = 21 a 70 %; el casquillo dorado con el asa llega hasta y = 10 %. Sale cortada por la izquierda: el objeto es más grande que el cuadro y eso lo vuelve «táctil».
- **Año «20 / 26»:** dos líneas apiladas en la mitad derecha, x = 46 a 93 %. «20» entre y = 52 y 72 %; «26» entre y = 73 y 93 %. Cada línea mide ≈ 20 % del alto; el bloque, ≈ 41 %. Interlínea apretadísima (≈ 0,8): los dígitos casi se tocan.
- **Superposición:** el «2» de «20» queda **delante** de la bola (el texto sobre el objeto). El año ocupa la diagonal que la bola deja libre: bola arriba-izquierda, número abajo-derecha.
- **Texto de deseo:** 3 líneas, alineado a la izquierda, x = 10 a 76 %, y = 38 a 43 %, **encima** de la bola (blanco sobre terciopelo). Va entre llaves `{ … }`.
- **Firma:** `20{——}26` abajo a la derecha, x = 76 a 93 %, y = 96 %.
- **Orden de lectura:** 1.º el «2026» blanco (contraste máximo), 2.º la bola, 3.º el deseo, 4.º la firma.
- **Aire:** la mitad superior derecha (x > 50 %, y < 40 %) es rojo liso. `analysis.json → zonas_calmas` (arriba-der, arriba-centro, abajo-izq) lo confirma; la zona «abajo-izq» queda vacía a propósito para equilibrar el número.
- **Zona segura de story (JER):** el «26» llega al 93 % del alto y la firma al 96 %: ambos caen en los 360 px inferiores (a partir del 81 %) que la interfaz de Instagram tapa. Hay que subir el bloque.

## Tipografía
| Rol | Clasificación aparente | Peso | Caja | Tracking | Tamaño relativo |
|---|---|---|---|---|---|
| Año / dato | Serif de transición con contraste alto, números lineales, base del «2» larga y plana | Regular | Cifras | Ajustado (los dígitos casi se tocan) | ≈ 20 % del alto por línea (cap ≈ 35 u) |
| Deseo | Grotesca **extendida**, ancha | Regular / Medium | Alta | Neutro a ligeramente abierto | ≈ 1,1 % del alto (cap), interlínea ≈ 1,7 % |
| Firma `20{——}26` | Misma extendida | Bold | Cifras | Normal | ≈ 1,2 % del alto |

Pareja en Google Fonts: **Playfair Display** (o *Bodoni Moda*, *DM Serif Display*) para el número + **Archivo** con eje de ancho al máximo (`font-stretch: 125%`) para el texto. La Archivo extendida es la más cercana al logo JER.

## Color
| Rol | Hex | Medido o a ojo |
|---|---|---|
| Fondo, extremo claro (arriba-izq / abajo-izq) | #A8141A / #A41319 | muestreado en la imagen; coincide con `#9E131A` de la paleta |
| Fondo, extremo oscuro (derecha) | #70090E / #6A080C | muestreado; coincide con `#760A0F` y `#5C050B` |
| Bola (sombra / zona media) | ≈ #4C0106 → #A81123 | muestreado en dos puntos; el pelo del terciopelo da la variación |
| Brillo del terciopelo | #D3908C (9,7 %) | medido (`analysis.json`) |
| Casquillo y asa | ≈ #C47116 → #D9A441 | muestreado la sombra; la luz, a ojo |
| Año y textos | #FFFFFF | a ojo |

Degradado lineal de ≈ 100° (de izquierda a derecha, un poco hacia abajo): claro a la izquierda, oscuro a la derecha. Contraste blanco/rojo: ≈ 7,6:1 en el lado claro y > 14:1 en el oscuro. Es un rojo **carmesí vivo**, más saturado que el bordó del cliente (`#6D1D1F`).

## Imagen y elementos
- Objeto 3D (render o IA) de terciopelo con pelo visible: la textura es lo que lo hace caro. Un solo objeto, sin escenario, sobre fondo liso: no hay sombra proyectada visible.
- El casquillo dorado es el único acento cálido; sin él la lámina sería monocroma.
- Sin grano, sin líneas, sin ornamento: las llaves `{ }` y la firma `20{——}26` son los únicos recursos gráficos. Dan un tono editorial/tecnológico, no tradicional.
- **Cuánto se puede reemplazar por foto real:** casi todo. Una bola real (de tela, de vidrio mate, de lana) fotografiada con luz lateral sobre papel liso, recortada, da el mismo resultado de «objeto grande y cortado». El terciopelo hiperrealista no se necesita; lo que cuenta es la escala y el recorte.

## Qué la hace funcionar
1. **Escala extrema de dos elementos contra mucho aire.** Un objeto y un número; todo lo demás es color liso. Se lee en un segundo en el móvil.
2. **Texto sobre objeto, objeto sobre fondo.** El año se apoya en la bola: crea profundidad con solo dos capas y sin sombras.
3. **Diagonal que equilibra.** Objeto arriba-izquierda, número abajo-derecha; el deseo cruza justo en el centro. El ojo recorre una Z.
4. **Tipografía en dos extremos:** serif enorme y elegante contra sans extendida minúscula (≈ 1 % del alto). No hay tamaños intermedios.
5. **Esqueleto repetible:** las tres láminas del trío cambian solo objeto + color de fondo + deseo. Es lo que el equipo puede reproducir cada semana.

## Adaptación a JER
- **Se conserva:** el esqueleto «objeto recortado por el borde + dato gigante en serif + sans extendida chica»; el degradado liso; la firma entre llaves como sello de serie; la mecánica de cambiar solo objeto/color/frase cada entrega.
- **Se cambia:**
  - Rojo carmesí → **vino `#6D1D1F`** de la paleta elegida (con un extremo más oscuro hacia `#4A1013`), por el degradado `var(--c-*)` que corresponda; nunca el rojo de la lámina.
  - «2026» → **la meta de la campaña**: «120» / «FAMILIAS» o el avance del domingo «48 / 120» en el serif gigante. El número es el protagonista.
  - Texto en inglés entre llaves → frase corta en español; las llaves pueden convertirse en la **inclinación de 9°** de JER (ver Receta).
  - Terciopelo 3D → **foto real de un objeto de la iglesia** (una canasta, una esfera, un moño) con fondo plano, recortado; o IA **solo del objeto** (regla del repo: la IA nunca pone texto).
  - Casquillo dorado → un solo toque crema `#E2D7C3`/`#DBCFBE`; el dorado no está en la paleta del cliente.
- **No hacer:** copiar el rojo vivo ni el dorado; usar la bola como único símbolo cristiano (es un objeto neutro: debe acompañarse de la estrella o de la frase de campaña); poner el «26»/la firma en la franja inferior de 360 px; justificar el deseo bajo el objeto con contraste insuficiente (aquí funciona por ser blanco sobre rojo oscuro, no sobre una foto clara).
- **Encaja en:** **portada de reel y story del avance semanal de la meta** (pieza `dato`). Copy de ejemplo: número «48 / 120», línea «{ FAMILIAS QUE YA TIENEN SU CANASTA }», firma «UNA NAVIDAD MÁS».

## Receta de recreación (HTML)
- **Capas:** `.canvas` (1080×1920) > fondo `linear-gradient(100deg, var(--c-vino) 0%, var(--c-vino-oscuro) 100%)` > objeto `<img data-slot-src="objeto">` > velo (no necesita) > `.safe` con número y textos.
- **Objeto:** PNG recortado, `position:absolute; left:calc(var(--u)*-18); top:calc(var(--u)*29); width:calc(var(--u)*72)` (de forma que salga ≈ 17 % del ancho por el borde izquierdo). Subir ≈ 8 % para quedar dentro de la zona segura.
- **Número:** `data-slot="dato"` con `font: 400 calc(var(--u)*50)/.8 var(--f-serif)`, `text-align:right`, `font-feature-settings:"lnum"`; ancho máximo ≈ 47 u × 10,8 px. Dos líneas con `<br>` o un `grid` de dos filas. Con números de 3 dígitos: `data-fit data-fit-min` y padre de alto acotado.
- **Texto sobre el objeto:** `z-index` del número > objeto; si el número cae sobre una zona clara, pastilla sólida (regla del repo).
- **Deseo:** `font: 500 calc(var(--u)*1.6)/1.55 var(--f-sans); font-stretch:125%; text-transform:uppercase; max-width:calc(var(--u)*43)`; las llaves en `::before { content:"{ " }` / `::after { content:" }" }`.
- **Firma:** `data-slot="firma"` `display:flex; gap:.4em; align-items:center` con una línea `::before` de 2 px; mantenerla dentro de `.safe` (arriba del 81 %).
- **Slots:** `dato`, `deseo`, `firma`, `objeto`, `fondo` (opcional, color de campaña).

## Límites de esta observación
- La fuente exacta no se puede saber (parece una serif de transición tipo Playfair o una «Gloock»; la sans es una extendida comercial).
- El objeto parece generado por IA o 3D; no se ve su proceso. Su coste real de producción es el punto débil.
- Las medidas en % salen de un preview de 720×1280 (escala 2:3 del original de 1080×1920): suficientes para proporciones, no para px exactos.
- El pin no trae título ni descripción en español; el sentido del texto («{ … }») se leyó de la imagen.
