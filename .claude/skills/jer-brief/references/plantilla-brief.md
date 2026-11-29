# Brief — <titulo_arte> (<id>)

> Plan: `plan/<campaña>.csv` · pieza: <pieza> · formatos: <formatos> · publicación: <fecha (día)>
> Estado del texto: ✅ completo | ⚠ tiene [POR CONFIRMAR: …] — no renderizar hasta confirmar

## Concepto
Una o dos frases: la idea que hace que alguien se detenga. Qué siente quien lo ve.

## Texto en la imagen (tal cual del plan)
| Nivel | Texto | Fuente y estilo | Tamaño relativo |
|---|---|---|---|
| Título | UNA / NAVIDAD | Playfair 700, mayúsculas, dos líneas | el más grande; «NAVIDAD» ≈ 1,7× «UNA» |
| Frase | más | Ballet | cruza entre las dos líneas, ≥ 15 u |
| Subtítulo | … | Archivo 450 | … |
| Dato | 6 — 27 dic · … | Archivo 700 mayúsculas, tracking .1em | chico, al pie |

Sugerencias de texto (opcional, NO se aplican sin aprobación): …

## Composición
- Lectura: dónde entra el ojo, por dónde sigue y dónde termina (logo/dato).
- Bloques: dónde va el texto (izquierda/arriba…), dónde el protagonista, qué espacio queda vacío.
- **Interacción texto–objeto:** qué objeto tapa/roza/sostiene qué palabra (sin volverla ilegible).

## Objetos
| Rol | Asset (existe) o NUEVO | Posición y escala | Capa | Sombra | Notas |
|---|---|---|---|---|---|
| protagonista | `navidad/canasta-mimbre` | abajo derecha, sale por abajo, ~45% del ancho | frente | apoyo | tapa la base del «8» sin taparlo |
| apoyo | NUEVO `navidad/pan-trenzado` | … | atras | apoyo | |

## Fondo, luz y filtro
- Fondo: `texturas/papel-crema` (claro: anuncia) | terciopelo (oscuro: íntimo) | …
- Tono: claro | oscuro
- Filtro: ninguno | `vineta` | `calido` | `vineta calido` — y por qué.
- Luz especial (si la hay): …

## Por formato
- **feed:** …
- **story:** qué crece o se reacomoda (zona segura 260/360 px).
- **screen:** …

## Pantalla en vivo (solo si la fila tiene canal `pantalla`; reglas en BRAND §12)
- Escena: reposo · bienvenida · titulo · versiculo · anuncio · nueva («…»)
- Fondo: <textura oscura / foto con velo> (obligatorio si el arte es claro)
- Movimiento por objeto: <slug> → `cuelga` · `base` · `flota` · `ninguno`; `luz` si es vela o farol
- Entrada: qué aparece primero y qué después
- Movimiento global: 1 (0,5 en oración o lectura)

## Assets nuevos (para /jer-asset)
| slug | vista | aspect | descripción en inglés (objeto físico, sin texto) | por qué es reutilizable |
|---|---|---|---|---|

## Referencias
- `refs/<carpeta>` — qué se toma de ella (composición/técnica, nunca su paleta ni su tipografía).

## Criterios para dar el arte por bueno
3–5 frases comprobables mirando el PNG («el número de la meta se lee a 30 cm en el móvil», «la canasta
no tapa ningún dígito», «el story no pone texto en los 360 px de abajo»).
