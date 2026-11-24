# Brief — Una Navidad más (2026-12-06-lanzamiento)

> Plan: `plan/navidad-2026.csv` · pieza: lanzamiento · formatos: feed, story, screen · publicación: 2026-12-06 (domingo)
> Estado del texto: ✅ completo

## Concepto
La campaña es «personas que este año tienen algo que no tenían». El primer arte no muestra un adorno,
muestra **una casa con la luz encendida**: alguien llegó a casa esta Navidad. Es el lema de JER
(«Mi casa, mi familia») convertido en objeto. Calma, calidez, una promesa.

## Texto en la imagen (tal cual del plan)
| Nivel | Texto | Fuente y estilo | Tamaño relativo |
|---|---|---|---|
| Título | UNA / NAVIDAD | Playfair 700, mayúsculas, dos líneas | «NAVIDAD» el elemento más grande del arte; «UNA» ≈ 55 % de su tamaño |
| Frase | más | Ballet | grande (≥ 18 u), cruzando por debajo de NAVIDAD hacia la casa |
| Subtítulo | Personas que este año tienen algo que no tenían | Archivo 450 | 2 líneas, medida corta |
| Dato | Del 6 al 27 de diciembre | Archivo 700 mayúsculas, tracking .1em | al pie, sobre el logo |

## Composición
- Lectura: título arriba-izquierda → «más» en Ballet lleva el ojo hacia la casa → subtítulo → fecha y logo.
- La **casita de madera** es la protagonista: abajo a la derecha, grande (~45 % del ancho), apoyada, saliendo
  por abajo. Su ventana iluminada es el punto cálido del arte.
- **Interacción:** la guirnalda de luces cruza **por detrás** de NAVIDAD (capa atrás) y baja hasta el techo
  de la casa, como si la casa estuviera conectada al título. La estrella de Belén de papel cuelga arriba a la
  derecha, sobre la casa (la dirección, el hogar al que se llega).
- Mucho aire en la mitad izquierda inferior: la calma es el mensaje.

## Objetos
| Rol | Asset | Posición y escala | Capa | Sombra | Notas |
|---|---|---|---|---|---|
| protagonista | `general/casita-madera` | abajo derecha, sale por abajo, ~45 % | frente | apoyo | no tapa ningún texto |
| línea | `navidad/guirnalda-luces` | cruza detrás de NAVIDAD hacia la casa | atras | ninguna | brillo cálido leve |
| colgante | `navidad/estrella-belen-papel` | arriba derecha, entra desde arriba, ~16 % | atras | colgante | |

## Fondo, luz y filtro
- Fondo: `texturas/papel-crema` (claro: es un anuncio, invita). Tono claro.
- Filtro: `vineta calido` — une la casa y el papel en la misma luz de hogar.

## Por formato
- **feed:** como arriba.
- **story:** título más abajo (zona segura de 260 px); la casa crece (~60 %) y sale por abajo, el texto
  de pie queda por encima de los 360 px inferiores.
- **screen:** texto en la mitad izquierda, la casa a la derecha, grande; la guirnalda une ambos lados.

## Assets nuevos (para /jer-asset)
Ninguno: la librería alcanza.

## Referencias
- BRAND.md §11 (objetos táctiles, texto entre capas).

## Criterios para dar el arte por bueno
- «NAVIDAD» se lee entero; ninguna letra pierde su forma por la guirnalda ni por la estrella.
- La ventana iluminada de la casa es lo segundo que se ve, después del título.
- La fecha se lee en el móvil sin zoom.
- El story no tiene texto en los 260 px de arriba ni en los 360 px de abajo.
