# Brief — ¿Crecer en la fe es algo que hacemos solos? (2026-12-02-mas-cerca-story-01-pregunta)

> Plan: `plan/mas-cerca-2026.csv` · pieza: anuncio · formatos: story · publicación: 2026-12-02 (miércoles, fecha PROPUESTA)
> Estado del texto: ✅ completo

## Concepto
Abrir la campaña con una pregunta que se contesta sola con el corazón: un corazón tejido «se acerca» a la
pregunta, como quien no quiere dejarte solo. Quien la ve siente que le hablan a él y quiere responder la encuesta.

## Texto en la imagen (tal cual del plan)
| Nivel | Texto | Fuente y estilo | Tamaño relativo |
|---|---|---|---|
| Etiqueta | MÁS CERCA | Archivo 800 itálica expandida, chip vino a −9° | chica, arriba a la izquierda |
| Título | ¿Crecer en la fe es algo / que hacemos solos? | Archivo 900 itálica expandida, mayúsculas, vino, en bloque de 4–5 líneas | lo más grande de la pieza; «QUE HACEMOS SOLOS?» un poco más grande que la primera parte |

Tipografía: solo Archivo (la campaña no usa Playfair ni Ballet; capa `series/mas-cerca-2026/tokens.json`).

## Composición
- Lectura: chip → pregunta (arriba, alineada a la izquierda) → corazón → hueco del sticker → logo.
- Bloques: pregunta en la franja 300–950 px; **el tercio inferior-medio (≈ 1000–1450 px) queda vacío** para
  el sticker de encuesta que pone el equipo; logo JER abajo a la izquierda dentro de la zona segura.
- **Interacción texto–objeto:** el corazón entra por la derecha a la altura de la última línea y pisa
  apenas el borde del «?» final sin cambiar su lectura (capa frente).

## Objetos
| Rol | Asset | Posición y escala | Capa | Sombra | Notas |
|---|---|---|---|---|---|
| protagonista | `general/corazon-tejido` | derecha, a la altura del final de la pregunta, ~38 % del ancho, rot 10° | frente | flotante (ficha) | no entra en la zona del sticker |

## Fondo, luz y filtro
- Fondo: `texturas/papel-crema` (claro: abre conversación). Ritmo de la campaña: 01 claro → 03 oscuro → 06 claro → 04 oscuro.
- Tono: claro · Filtro: `calido` (sin viñeta: el sticker blanco de Instagram necesita fondo parejo).

## Por formato
- **story** (único): nada legible en los 260 px de arriba ni en los 360 de abajo; el hueco del sticker es parte del diseño.

## Assets nuevos (para /jer-asset)
Ninguno (restricción del pedido). Ideal: dos corazones tejidos pequeños juntos o una «burbuja de chat de fieltro» (ver informe).

## Referencias
- `refs/minimal-clean-blue-frosted-glass-design-post--…` — mucho aire y una sola pregunta grande (composición, no paleta).

## Criterios para dar el arte por bueno
- La pregunta se lee completa en el móvil (390 px) en un vistazo, sin letras tapadas.
- Entre ~1000 y ~1450 px no hay texto ni objeto: cabe el sticker de encuesta.
- Nada legible en 0–260 px ni en 1560–1920 px; el logo se ve con aire.
- Solo Archivo; colores vino / rosa / crema.
