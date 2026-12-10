# Brief — Dos cultos este domingo (2026-12-13-cultos-dos-horarios)

> Plan: `plan/navidad-2026.csv` (pedido directo 2026-12-07) · pieza: invitacion · formatos: feed, story · publicación: jueves 10 de diciembre
> Estado del texto: ✅ completo (horarios y dirección dados por el pedido)

## Concepto
**Dos luces encendidas.** Cada culto es una luz que ya está prendida esperándote: una vela grande y un
farol, uno por cada horario. Los horarios son el título: lo que la gente tiene que recordar a 1 m es
«9:00 y 11:00». Fondo de terciopelo bordó (es un culto: momento íntimo, cálido), la estrella de Belén
cuelga arriba como la luz que guía hasta la casa.

Distinto del lanzamiento (papel crema, casita) y de «Navidad en familia» (mesa cenital sobre lino):
primer arte **oscuro y nocturno** de la campaña.

## Texto en la imagen
| Nivel | Texto | Fuente y estilo | Tamaño relativo |
|---|---|---|---|
| Título | 9:00 / 11:00 | Playfair 700 | lo más grande; las dos líneas iguales |
| Frase | Te esperamos | Ballet, bajo las horas | 12 u |
| Subtítulo | Dos cultos en la mañana para toda la familia | Archivo 450 | una línea |
| Dirección | Av. Isidro Ayora y José Luis Tamayo | Archivo 450 (bloque bajo) | una línea |
| Dato | Domingo 13 de diciembre | Archivo 800 mayúsculas | al pie, sobre el logo |

> Ajustes en producción (v2–v4): la «y» en Ballet entre las horas no cabía en la plantilla → «Te esperamos»;
> la etiqueta en chip medía < 9 px en el móvil → se quitó (el «dos cultos» lo dice el subtítulo).

## Composición
- Texto a la izquierda; las dos luces a la derecha. Lectura: «DOS CULTOS» → 9:00 y 11:00 → subtítulo →
  fecha y dirección.
- **Interacción:** la vela (protagonista, capa frente) sale por abajo a la derecha y su base roza el final
  de «11:00» sin tocar ningún dígito. El farol, detrás y más chico, con blur leve: el segundo culto.
- La estrella de papel cuelga desde el borde superior derecho.

## Objetos
| Rol | Asset | Posición y escala | Capa | Sombra |
|---|---|---|---|---|
| protagonista | `navidad/vela-encendida` | abajo derecha, sale por abajo, ~40 % | frente | apoyo · `brillo` en la llama |
| apoyo | `navidad/farol-vela` | detrás de la vela, a su izquierda, ~26 % | atras, blur 0,2 | apoyo |
| esquina | `navidad/estrella-belen-papel` | arriba a la derecha, sale por arriba, ~18 % | atras | colgante |

## Fondo, luz y filtro
- Fondo: `texturas/terciopelo-bordo` (tono oscuro). El remolino central queda detrás de las luces, no del título.
- Filtro: `vineta calido`. La llama de la vela lleva resplandor cálido (`brillo`).

## Por formato
- **feed:** como arriba.
- **story:** título más abajo (zona segura 260 px); la vela crece en vertical; dato y logo sobre los 360 px inferiores.

## Assets nuevos
Ninguno.

## Criterios para dar el arte por bueno
- «9:00» y «11:00» se leen enteros a 1 m y en el móvil.
- La dirección y la fecha se leen en el móvil sin zoom.
- Ningún dígito tapado; la «y» en Ballet no choca con las horas.
- Sombras coherentes; la vela no flota.
