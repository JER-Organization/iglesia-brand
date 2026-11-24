# «HO HO HO» escalonado con gorro recortado sobre papel crema — referencia gráfica

> Cartel vertical minimalista: un único objeto recortado (el gorro de Papá Noel) y un titular serif en tres líneas que bajan en escalera sobre papel crema; la decisión que lo define es **la escalera de texto con mucho aire arriba**.

**Fuente:** pin subido por el usuario (sin URL) · autor no identificado  ·  **Formato:** 675×1200 9:16  ·  **Ficha:** `ref.json` · **Medido:** `analysis.json`

> **ATENCIÓN JER:** el protagonista es el gorro de Papá Noel y el texto es «ho ho ho»: ambos están **prohibidos** en JER. De esta pieza se toma solo la estructura, la tipografía y el color; el contenido se descarta.

## Composición
- Formato story 9:16. Eje vertical con desplazamiento a la derecha del centro de masa: el gorro ocupa x 24–84 %, el texto x 24–76 %.
- **Tercio superior vacío** (0–28 % del alto): papel crema sin nada. `zonas_calmas` (arriba-izq, arriba-centro, arriba-der) lo confirma. Ese aire hace que la pieza respire y es donde en un story va la zona segura de 260 px.
- **Objeto** (gorro recortado) entre 28 % y 57 % del alto, ladeado ≈ 15° (la pompón sube a la derecha, el borde cae hacia la derecha), con sombra casi nula. Parece un collage de papel recortado, con un borde irregular.
- **Titular en 3 líneas, escalonadas** entre 57,5 % y 88 % del alto: «HO» (x 24–54 %), «HO» (x 47–76 %), «HO!» (x 30–64 %). Cada línea ≈ 9 % del alto; el interlineado es apretado (≈ 0,95), casi tocándose. El desplazamiento en zigzag hace que la mirada baje en diagonal.
- **Etiqueta** «IT'S CHRISTMAS» centrada en y ≈ 97 %, ≈ 1,8 % del alto, con tracking amplio.
- **Orden de lectura:** 1.º el gorro (color y forma), 2.º «HO HO HO!», 3.º la etiqueta.

## Tipografía
| Rol | Clasificación aparente | Peso | Caja | Tracking | Tamaño relativo |
|---|---|---|---|---|---|
| Titular | Serif didona de alto contraste, ancha y con remates finos; el signo «!» con punto redondo grande | Black | Alta | Ajustado (−0,02 em) | ≈ 9 % del alto por línea |
| Etiqueta | Serif de transición o romana | Regular | Alta | ≈ 0,3 em | ≈ 1,8 % del alto |

Pareja en Google Fonts: **Abril Fatface** (o *Gloock*, *Bodoni Moda* en peso 900) para el titular y **Cormorant Garamond** o *Playfair Display SC* para la etiqueta.

## Color
| Rol | Hex | Medido o a ojo |
|---|---|---|
| Fondo (papel crema) | #E9E4DC / #EBE7DE | medido (`base`, ≈ 90 %) |
| Texto y gorro (rojo) | #8D2C2D | medido (acento principal) |
| Rojo profundo del gorro | #782B2B | medido |
| Pompón y ribete | ≈ #F1ECE0 | a ojo |
| Forro verde del gorro (mínimo) | ≈ #6F8B4E | a ojo |

Luminancia media 0,84 (clara). Contraste rojo #8D2C2D sobre crema ≈ 6,5:1 (calculado). Casi no hay un tercer color: el rojo del texto es el mismo del objeto.

## Imagen y elementos
- Fondo de **papel con fibras visibles** (textura clara, ruido de baja frecuencia); sin viñeta ni degradado.
- Objeto: **imagen recortada tipo collage** (parece una ilustración o foto recortada con tijera, con el borde ligeramente irregular y un grano de pintura).
- Sin otros recursos gráficos: la ausencia de elementos extra es la decisión.
- Si se reemplaza el gorro por una foto real recortada (una vela, una estrella tejida, una canasta de la campaña), la pieza se sostiene con la misma estructura.

## Qué la hace funcionar
1. **Un objeto + una frase.** Todo lo demás es papel vacío. Sin competencia, la lectura es inmediata en un móvil.
2. **Escalera de texto:** desplazar cada línea horizontalmente (en zigzag) crea movimiento sin ningún adorno, y es compatible con la inclinación de 9° del logo.
3. **Color del texto = color del objeto.** El rojo repetido une imagen y texto sin necesidad de bandas ni velos.
4. **Etiqueta espaciada al pie** como contrapunto de escala: ≈ 9 % del alto contra ≈ 1,8 %.

## Adaptación a JER
- **Se conserva:** el tercio superior vacío, la escalera de 3 líneas con desplazamiento, el color del texto tomado del objeto, el papel crema con fibra y la etiqueta espaciada al pie.
- **Se cambia:**
  - Gorro de Papá Noel → **un objeto neutro de la campaña**, fotografiado y recortado sobre fondo plano: una canasta con víveres, una vela, una estrella o un moño.
  - «HO HO HO!» → **«UNA NAVIDAD MÁS»** en 3 líneas («UNA / NAVIDAD / MÁS»), en **sans extendida del logo** (reemplaza a la serif), con la **inclinación de 9°** y el desplazamiento entre líneas en zigzag.
  - Rojo del texto → **bordó/vino** de la paleta; el crema del papel se mantiene (cercano al cliente).
  - Etiqueta en inglés → español, con la fecha: «6 → 27 DIC».
- **No hacer:** el gorro de Papá Noel, «ho ho ho», renos, trineo o cualquier iconografía suya (prohibido por ser iglesia). Tampoco una versión «en broma» del gorro. No pasar a serif display si el logo de JER va en la misma pieza (choca con la sans extendida).
- **Pieza del plan de JER donde encaja:** story o portada de reel del **anuncio semanal de la campaña** (cada domingo, el objeto cambia y el texto no). Copy: «UNA / NAVIDAD / MÁS» + etiqueta «SEMANA 2 · 37 FAMILIAS».

## Receta de recreación (HTML)
- **Capas:** `.canvas` (`background: var(--c-paper)`) > textura de papel (PNG de fibras, `mix-blend-mode: multiply`, opacidad .5) > `.safe` (260 px arriba y 360 px abajo en story).
- **Objeto:** `<img data-slot-src="objeto">` recortado en PNG, `position:absolute; left:24%; top:28%; width:60%; transform: rotate(14deg)`.
- **Titular en escalera:** un contenedor `display:flex; flex-direction:column; position:absolute; top:57%; left:24%`; tres spans con `align-self` fijo: `margin-left: 0`, `margin-left: calc(var(--u)*23)`, `margin-left: calc(var(--u)*6)`; `font-size: calc(var(--u)*13)`, `line-height:.95`, `color: var(--c-primary)`, `transform: skewX(-9deg)` (si se usa la sans extendida del logo).
- **Etiqueta:** `position:absolute; bottom: calc(var(--u)*5); left:0; right:0; text-align:center; font-size: calc(var(--u)*2.6); letter-spacing:.3em; text-transform:uppercase`.
- **Slots:** `linea1`, `linea2`, `linea3`, `etiqueta`, `objeto` (data-slot-src), `fondo` (data-slot-bg opcional).
- **Truco de escala:** en 9:16 `--u` = 1 % del lado corto (ancho); el titular de 13 `--u` ocupa 9 % del alto.

## Límites de esta observación
- No se puede saber la fuente exacta del titular (parece una didona tipo Abril Fatface, pero podría ser otra).
- Imagen de 675×1200: suficiente para las proporciones, no para el detalle del papel.
- No se sabe si el gorro es una foto, una ilustración o un collage digital.
