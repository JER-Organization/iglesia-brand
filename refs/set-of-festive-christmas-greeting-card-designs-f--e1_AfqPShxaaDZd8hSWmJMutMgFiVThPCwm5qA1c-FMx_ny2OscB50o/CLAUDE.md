# Cuatro tarjetas navideñas con título serif partido y estrellas doradas — referencia gráfica

> Serie de cuatro tarjetas en vector geométrico, con la misma fórmula: «Merry» en dorado, «CHRISTMAS» partido en sílabas en serif de alto contraste, y una ilustración plana debajo. Cambia el fondo (crema, bordó, verde) y el tema; el título y las estrellas son fijos.

**Fuente:** https://stock.adobe.com/fr/stock-photo/id/2236625560 · Adobe Stock (autor no visible)  ·  **Formato:** 3044×4096 3:4  ·  **Ficha:** `ref.json` · **Medido:** `analysis.json`

## Composición
- **Rejilla 2×2** de tarjetas verticales (proporción ≈ 5:7) sobre fondo gris (#CFCAC5): cada tarjeta mide ≈ 45 % del ancho y 46 % del alto, con un canal de ≈ 2,5 % entre ellas. Lo que importa es la fórmula interna de cada tarjeta, que se repite.
- **Dentro de cada tarjeta:** «Merry» a ≈ 9 % del alto de la tarjeta; «CHRISTMAS» en dos o tres líneas entre ≈ 16 % y 38 %; ilustración en el 55–60 % inferior; estrellas doradas de 4 puntas (alargadas) y puntos pequeños como confeti, repartidos en el aire.
- **Dos variantes de título:** en las tarjetas 1 y 4, «CHRIS / TMAS» en dos líneas y centrado; en las 2 y 3, «CHR / IST / MAS» en tres líneas (en la 2 sobre una esfera roja grande; en la 3 alineado a la izquierda).
- Orden de lectura: 1.º «CHRIS TMAS», 2.º la ilustración (regalos, esferas, casa), 3.º las estrellas.
- Aire: la franja superior de cada tarjeta es calma. `zonas_calmas` (arriba-centro, arriba-der, medio-centro) acierta en la parte alta; los cuatro cuadros comparten el aire arriba.

## Tipografía
| Rol | Clasificación aparente | Peso | Caja | Tracking | Tamaño relativo (alto de tarjeta) |
|---|---|---|---|---|---|
| «CHRIS / TMAS» | Serif de alto contraste tipo Didot / Playfair | Bold | Alta | Normal a ligeramente ajustado | ≈ 9 % por línea |
| «Merry» | Misma serif, más pequeña | Bold | Altas y bajas | Normal | ≈ 5 % |

Dos tamaños de la misma familia, nada más. Google Fonts: **Playfair Display** (700) o **Bodoni Moda** (700). Para sílabas partidas el texto se divide a mano con `<br>`.

## Color
| Rol | Hex | Medido o a ojo |
|---|---|---|
| Verde bosque (tarjeta 4, ramas) | #153122 (28 %) | medido |
| Crema (tarjeta 1, nieve) | #F9EDDD (16 %) | medido |
| Bordó (tarjetas 2 y 3) | #91040C / #860710 | medido |
| Rojo vivo (regalos, esferas) | #A61519 / #BF1415 | medido |
| Oliva apagado | #676F49 / #8C8B71 | medido |
| Oro (estrellas, «Merry», moños) | ≈ #C9983F | a ojo |
| Gris de fondo de lámina | #CFCAC5 | medido |

Contraste bordó sobre crema ≈ 8:1; crema sobre bordó o verde > 10:1; el oro sobre crema (la «Merry» de la tarjeta 1) es débil, ≈ 2,4:1.

## Imagen y elementos
- **Ilustración vectorial plana con facetas geométricas** (esferas con rombos y triángulos, regalos con lazos facetados, ramas como polígonos): estilo retro moderno.
- **Estrellas de 4 puntas alargadas** en oro, de dos o tres tamaños, más puntos de confeti de colores.
- **Nieve** como colinas crema en la parte baja (tarjetas 1 y 4) y casa con chimenea y humo: temática de clima frío que no aplica en Ecuador.
- Sin foto. Las ilustraciones son laboriosas, pero el sistema (título + estrellas + color) funciona sin ellas.

## Qué la hace funcionar
1. **Una fórmula que se repite en cuatro fondos.** Mismo título, mismas estrellas, tres colores: se ve serie y es barato de producir cada semana.
2. **El título partido en sílabas** crea un bloque compacto y ocupa el ancho; permite que una palabra larga sea grande.
3. **Paleta cerrada:** bordó, verde bosque, crema y oro. Es la que el cliente eligió para JER: esta referencia la confirma.
4. **Estrellas doradas** como un único adorno sobre el aire: dan brillo sin saturar y se pueden dibujar con CSS.

## Adaptación a JER
- **Se conserva:** la fórmula serie (título fijo + 3 fondos de la paleta), el bloque de título partido, las estrellas de 4 puntas, la franja superior calma.
- **Se cambia:**
  - «Merry CHRISTMAS» → «UNA NAVIDAD / MÁS» o el nombre del culto navideño; la serif de alto contraste se mantiene (es la del tono navideño elegido) y el lema o la cifra van en la **sans extendida inclinada 9°** del logo.
  - Rejilla de cuatro tarjetas → una sola pieza por formato, con la misma fórmula; los cuatro fondos son las cuatro semanas de la campaña.
  - Ilustración plana inferior → **foto real** de la comunidad, con un fundido al color de fondo; o un recorte de canasta.
  - Estrellas de 4 puntas doradas → se mantienen (símbolo de la estrella de Belén).
- **No hacer:** casa nevada, pinos con nieve y humo de chimenea (clima ajeno); regalos y esferas que opaquen el mensaje; el «Merry Christmas» en inglés; el gris de la lámina.
- **Encaja en:** serie de posts de las cuatro semanas de la campaña (6, 13, 20 y 27 dic), cada una con un fondo distinto. Copy: «UNA NAVIDAD MÁS» / etiqueta dorada «SEMANA 2» / «68 FAMILIAS».

## Receta de recreación (HTML)
- **Capas:** `.canvas` (color de la semana: `var(--c-wine)`, `var(--c-olive)` o `var(--c-cream)`) > foto inferior (`data-slot-bg="foto"`, ocupa 55 % de abajo, `mask-image: linear-gradient(to bottom, transparent, #000 25%)`) > estrellas > `.safe`.
- **Título:** `<h1 data-slot="titulo" data-fit>` con `font-family: var(--f-display)`, `font-size: calc(var(--u)*13)`, `line-height: .9`, `text-align:center`, `text-transform:uppercase`; las sílabas separadas con `<br>`. «Merry»/etiqueta: `font-size: calc(var(--u)*5)`, color oro.
- **Estrella de 4 puntas:** `clip-path: polygon(50% 0, 58% 42%, 100% 50%, 58% 58%, 50% 100%, 42% 58%, 0 50%, 42% 42%)` con `background: var(--c-gold)`, tamaños 3, 5 y 8 `--u`. Puntos con `radial-gradient`.
- **Slots:** `etiqueta`, `titulo`, `apoyo`, `foto`.
- Contraste: en fondo crema el título en bordó y la etiqueta en bordó o verde, no en oro.

## Límites de esta observación
- La lámina es un conjunto; la proporción de las tarjetas y las posiciones son a ojo (±2 %).
- La fuente exacta no se puede identificar.
- Los hex de oro y del rojo vivo son a ojo; la medición de `analysis.json` es del conjunto, mezclando las cuatro tarjetas.
- No está claro si hay textura en el papel; el preview no la muestra.
