# Brief — ¿Ya recibiste nuestro mensaje? (2026-12-18-mas-cerca-story-08-ya-recibiste)

> Plan: `plan/mas-cerca-2026.csv` · pieza: recordatorio · formatos: story · publicación: 2026-12-18 (viernes, fecha PROPUESTA)
> Estado del texto: ✅ completo

## Concepto
Un sobre con lacre acaba de llegar: «¿Ya recibiste nuestro mensaje?». La pregunta arriba, el sobre que
la sostiene, y debajo un espacio limpio esperando la respuesta (la encuesta de Instagram que pone el equipo:
«¡Sí, ya conversamos!» / «Todavía no»).

## Texto en la imagen (tal cual del plan)
| Nivel | Texto | Fuente y estilo | Tamaño relativo |
|---|---|---|---|
| Firma de campaña | MÁS CERCA | Archivo 800 itálica expandida, mayúsculas, vino | al pie, a la izquierda del logo (en chip quedaba < 9 px en el móvil) |
| Título | ¿YA RECIBISTE / NUESTRO MENSAJE? | Archivo 900 itálica expandida, «¿Ya recibiste» (línea chica) + «nuestro mensaje?» (línea grande) | «NUESTRO MENSAJE?» lo más grande |
| Firma | logo JER | — | al pie |

## Composición
- Lectura: pregunta → sobre → (encuesta) → MÁS CERCA + logo.
- Todo el texto en la mitad superior. **El tercio inferior-medio (≈ y 1000–1520 px) queda vacío** para el
  sticker de encuesta. El logo, solo, abajo a la derecha sobre los 360 px inferiores.
- **Interacción texto–objeto:** el sobre, inclinado, queda **detrás** de la base de «MENSAJE?» (capa `atras`): la
  pregunta se apoya en él; las letras vino se leen enteras sobre el papel crema y el «?» no se toca.

## Objetos
| Rol | Asset | Posición y escala | Capa | Sombra | Notas |
|---|---|---|---|---|---|
| protagonista | `navidad/sobre-lacre` | derecha, bajo «MENSAJE?», ~38 % del ancho, rot −9° | atras | apoyo (ficha) | el sello no se amplía (ficha); la ramita de pino es discreta, no es iconografía navideña obvia |

## Fondo, luz y filtro
- Fondo: `texturas/papel-kraft` (claro y cálido; su ficha combina con el sobre, y el sobre crema se separa del
  kraft — sobre papel crema se perdería). No terciopelo: la story 03 ya usa el sobre sobre terciopelo y no
  queremos repetirla. Tono: claro → texto en vino (contraste alto sobre kraft).
- Filtro: `calido`, sin viñeta fuerte: el sticker de la encuesta necesita fondo parejo.

## Por formato
- **story:** único formato. Zona segura 260/360 px; zona de encuesta vacía en el tercio inferior-medio.

## Assets nuevos (para /jer-asset)
Ninguno obligatorio. Habría servido un sobre abierto (o un teléfono/burbuja de chat táctil en fieltro) para
hablar de WhatsApp sin la ramita de pino.

## Referencias
- BRAND §11 (texto entre capas). Composición de story con espacio negativo inferior.

## Criterios para dar el arte por bueno
- La pregunta se lee entera en el móvil, con tildes y signos «¿ ?».
- Entre el sobre y el logo hay un bloque vacío de ≥ 450 px de alto para el sticker.
- Nada legible en los 260 px de arriba ni en los 360 px de abajo.
- El sobre se separa del terciopelo (sombra visible, sin halo).
