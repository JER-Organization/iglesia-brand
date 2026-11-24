# Muñeco de jengibre gigante con gorro de Papá Noel y cena festiva — referencia gráfica

> Story de anuncio de cena: un muñeco de jengibre hiperrealista en macro, **recortado por el borde izquierdo** y ocupando casi todo el cuadro, sobre fondo caramelo liso; el título serif y la llamada a la acción van en el espacio que sobra, abajo a la derecha. **Lleva gorro de Papá Noel: ese elemento está prohibido en JER.**

**Fuente:** rawpixel.com/image/16523404 · Busbus (plantilla de story de Instagram, «Christmas dinner»)  ·  **Formato:** 563×1000 9:16  ·  **Ficha:** `ref.json` · **Medido:** `analysis.json`

## Composición
Medidas leídas sobre el preview (563×1000), en % del cuadro.
- **Objeto:** el muñeco ocupa de x = 0 a 72 % y de y = 0 a 100 %: la cabeza queda cortada por arriba y el cuerpo por la izquierda y por abajo. Es un macro: el objeto es mayor que el cuadro.
- **Gorro:** cubre la mitad superior (y = 0 a 60 %); la bola del pompón sale hacia la derecha (x = 54 a 80 %, y = 48 a 60 %). Es lo que más pesa visualmente.
- **Moño rojo:** x = 0 a 43 %, y = 42 a 76 %, bajo la sonrisa.
- **Título «Festive Dinner»:** serif blanco en 2 líneas, alineado a la derecha, x = 55 a 93 %, y = 70 a 83 %; cada línea ≈ 6 % del alto.
- **Llamada «Come celebrate Christmas with us»:** negrita blanca en 2 líneas, x = 61 a 93 %, y = 85 a 89 %.
- **Dato «View our special menu & book a table: @example»:** light, 2 líneas, x = 50 a 93 %, y = 92 a 99 %.
- **Aire:** solo la franja derecha (x > 72 %) y el rincón abajo-der. `analysis.json → zonas_calmas`: medio-der, arriba-centro, medio-centro. Aquí **no coinciden del todo**: arriba-centro y medio-centro son las zonas claras del gorro y la cara (poco detalle, no espacio libre). El espacio de texto real es la columna derecha.
- **Orden de lectura:** 1.º el gorro rojo, 2.º la sonrisa del muñeco, 3.º el título, 4.º la llamada.
- **Zona segura de story (JER):** el título (70–83 %), la llamada (85–89 %) y el dato (92–99 %) caen en gran parte en los 360 px inferiores (desde el 81 %); habría que subir todo el bloque ≈ 15 %.

## Tipografía
| Rol | Clasificación aparente | Peso | Caja | Tracking | Tamaño relativo |
|---|---|---|---|---|---|
| Título | Serif de transición de buen peso, terminales suaves | Semibold | Mixta (inicial en mayúscula) | Normal | ≈ 6 % del alto por línea (cap ≈ 4 %) |
| Llamada | Sans geométrica | Bold | Mixta | Normal | ≈ 2 % del alto |
| Dato / CTA | Misma sans | Light | Mixta | Normal | ≈ 1,7 % del alto |

Pareja en Google Fonts: **DM Serif Display** (o *Playfair Display* Semibold) + **Jost** / **Poppins** (Bold y Light).

## Color
| Rol | Hex | Medido o a ojo |
|---|---|---|
| Fondo caramelo | #C58754 / #CB8852 | muestreado / medido (32,4 %) |
| Galleta (cuerpo) | #C46E3A / #B6790B → #A46545 | medido (14,4 %) / muestreado |
| Gorro, moño | #B71618 | medido (22 %) |
| Crema del glaseado y del borde del gorro | #F5F1E9 | medido (16,2 %) |
| Luz de la galleta | #E1AF81 | medido (9,7 %) |
| Texto | #FFFFFF | a ojo |

Paleta de **cuatro tonos cálidos** (caramelo, galleta, rojo, crema). El texto blanco sobre el caramelo `#C58754` tiene un contraste ≈ 2,9:1: sirve para el título grande, **no** para la línea chica de 1,7 % (se pierde). Es la razón por la que el título lleva peso semibold.

## Imagen y elementos
- **Macro 3D/render hiperrealista** de una galleta con glaseado real: poros del azúcar, brillo especular, borde de sombra. Todo con luz suave desde arriba-izquierda.
- **El glaseado como dibujo:** sonrisa, ojos, línea ondulada del brazo en crema; el propio objeto aporta la tipografía gráfica del conjunto.
- Sin grano, sin líneas, sin marco: solo objeto y fondo.
- **Cuánto se puede reemplazar por foto real:** el 100 %. Una **galleta de jengibre horneada por la comunidad** (sin gorro), fotografiada en macro con luz lateral sobre papel caramelo/crema, da el mismo resultado y encaja con la regla de fotos reales.

## Qué la hace funcionar
1. **Objeto-héroe a escala imposible:** al ser mayor que el cuadro, parece que invade la pantalla; no necesita fondo ni decoración.
2. **El espacio del texto sale del recorte:** el objeto se corre a la izquierda y la columna derecha queda para título y llamada, con la misma alineación a la derecha.
3. **Jerarquía de tres niveles muy clara:** título serif (grande) → llamada en negrita (mediana) → dato en light (chica).
4. **Paleta cálida de 4 tonos con un solo rojo:** el rojo del gorro/moño es el foco.

## Adaptación a JER
- **Se conserva:** el objeto macro recortado por el borde; la columna de texto alineada a la derecha en el espacio que deja; la jerarquía de tres niveles (serif + sans bold + sans light); el fondo plano de un solo color.
- **Se cambia:**
  - Fondo caramelo → **vino `#67171A`** de la paleta elegida: la galleta marrón-anaranjada **resalta mucho más** sobre vino que sobre caramelo.
  - Texto blanco → **crema `#E2D7C3`** o blanco cálido, con contraste > 8:1.
  - Serif → par serif de alto contraste + script de la paleta elegida; llamada en la sans extendida del logo.
  - Muñeco 3D → **foto real** de una galleta de jengibre **sin gorro**, hecha por voluntarios, en macro.
  - Ubicación del texto → dentro de `.safe` (arriba del 81 % del alto).
- **No hacer:**
  - **Gorro rojo con pompón (Papá Noel).** Es la pieza que más pesa de la lámina y está prohibida: la galleta va **sin gorro** (o con moño crema/vino). Tampoco usar «Santa» ni el rojo del gorro como acento.
  - Caramelo/naranja como color de fondo (no está en la paleta).
  - Convertir la cena en solo comida: el mensaje es comunidad («Mi casa, mi familia»).
  - Texto `@example` ni CTA de «reservar mesa» comercial: en JER es «invita a tu familia».
- **Encaja en:** **pantalla 16:9 o story de la cena navideña de la comunidad**. Copy: «CENA DE NAVIDAD» (serif) / «Ven con tu familia» (sans bold) / «Sábado 20 de dic · 19:00 · Templo JER» (sans light).

## Receta de recreación (HTML)
- **Capas:** `.canvas` (1080×1920) fondo `var(--c-vino)` > objeto `<img data-slot-src="objeto">` > `.safe` (zona segura de story).
- **Objeto:** PNG recortado, `position:absolute; left:calc(var(--u)*-12); top:calc(var(--u)*-4); width:calc(var(--u)*80); filter:drop-shadow(0 calc(var(--u)*1.2) calc(var(--u)*2.5) rgba(0,0,0,.35))`.
- **Bloque de texto:** `position:absolute; right:calc(var(--u)*7); bottom:calc(var(--u)*21); width:calc(var(--u)*38); text-align:right` (el bloque termina en el 81 % del alto).
- **Título:** `data-slot="titulo"`, `font:600 calc(var(--u)*6.4)/1.05 var(--f-serif)`, `data-fit data-fit-min`; la altura del padre acotada.
- **Llamada y dato:** `font:700 calc(var(--u)*2.1)/1.3 var(--f-sans)` y `font:300 calc(var(--u)*1.8)/1.4 var(--f-sans)`.
- **Slots:** `titulo`, `llamada`, `dato`, `objeto`, `fondo`.

## Límites de esta observación
- Preview de 563×1000 (original pequeño): los poros del azúcar y el texto fino se ven suaves; no sirve para medir tracking.
- No se puede saber si la galleta es fotografía real o render; parece render.
- Plantilla comercial (rawpixel / Busbus), con textos de ejemplo (`@example`).
- Licencia: «tercero, solo referencia interna»: no redistribuir.
