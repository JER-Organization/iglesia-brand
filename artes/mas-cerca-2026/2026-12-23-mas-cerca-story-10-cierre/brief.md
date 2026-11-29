# Brief — MÁS CERCA (2026-12-23-mas-cerca-story-10-cierre)

> Plan: `plan/mas-cerca-2026.csv` · pieza: cierre · formatos: story, feed · publicación: 2026-12-23 (miércoles, fecha PROPUESTA)
> Estado del texto: ✅ completo

## Concepto
El cierre visual: el nombre de la campaña, enorme, en crema sobre terciopelo vino, y el corazón tejido metido
entre «MÁS» y «CERCA», juntándolas. Las palabras literalmente más cerca. Es la firma con la que la campaña se despide.

## Texto en la imagen (tal cual del plan)
| Nivel | Texto | Fuente y estilo | Tamaño relativo |
|---|---|---|---|
| Título | MÁS / CERCA | Archivo 900 itálica expandida, «Más» (línea 1) + «Cerca» (línea gigante) | «CERCA» ocupa el ancho; «MÁS» ≈ 60–70 % |
| Subtítulo | Porque crecer juntos y en familia siempre será mejor | Archivo 500 | 2–3 líneas, en crema |
| Firma | logo JER | — | al pie |

## Composición
- Lectura: MÁS CERCA (a 1 m) → corazón → subtítulo → logo.
- Título protagonista en el centro óptico; interlineado apretado para que las dos palabras se toquen.
- **Interacción texto–objeto:** el corazón ocupa el hueco a la derecha de «MÁS» (más corta que «CERCA») y baja
  por **detrás** de «CA» (capa `atras`): las letras crema pasan por encima del tejido y se leen enteras (en `frente`
  le tapaba el vértice a la A). Se aclara con `ajuste` para que no se empaste con el terciopelo.

## Objetos
| Rol | Asset | Posición y escala | Capa | Sombra | Notas |
|---|---|---|---|---|---|
| protagonista | `general/corazon-tejido` | a la derecha de «MÁS», detrás de «CA», ~40 % del ancho (feed), 42 % en story | atras | flotante | ficha: bordó sobre bordó se pierde → `ajuste` brillo ~1,1–1,2 y montarlo mayormente sobre las letras crema |

## Fondo, luz y filtro
- Fondo: `texturas/terciopelo-bordo` (oscuro: cierre íntimo). Tono: oscuro.
- Filtro: `vineta calido`.

## Por formato
- **feed (1080×1350):** título en el centro, subtítulo y logo abajo.
- **story:** el título baja al centro óptico (≈ 35–55 % del alto), corazón algo más grande; nada en 260/360 px.

## Assets nuevos (para /jer-asset)
Ninguno obligatorio. Habría servido un corazón tejido en crema o rosa claro (versión de `general/corazon-tejido`)
para fondos vino, o dos corazones/manos entrelazadas tejidas.

## Referencias
- `refs/ai--e1_AfqPShyYToM9J6yt8FBuf7y-9_xcVyQRQXogQBEB7shv-UcUMuCh` — titular gigante con un objeto de terciopelo que lo pisa (composición).

## Criterios para dar el arte por bueno
- «MÁS CERCA» se lee entero (la tilde de MÁS incluida) a 1 m; ninguna letra pierde su forma.
- El corazón se distingue del fondo (no se empasta con el terciopelo).
- El subtítulo se lee en el móvil sin zoom.
- Story: nada legible en los 260 px de arriba ni en los 360 px de abajo.
