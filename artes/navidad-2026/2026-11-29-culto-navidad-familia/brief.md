# Brief — Navidad en familia (2026-11-29-culto-navidad-familia)

> Plan: `plan/navidad-2026.csv` (arte aislado) · pieza: invitacion · formatos: feed, story, screen · publicación: antes del domingo 29 de noviembre
> Estado del texto: ✅ completo para la imagen — ⚠ falta la **hora** del culto: no va en esta versión; se agrega en una versión nueva cuando se confirme.

## Concepto
**La mesa ya está puesta.** Una invitación no se anuncia, se sirve: la vemos desde arriba como si
estuviéramos llegando a la mesa familiar de Navidad. Sobre el mantel de lino hay un cubierto listo, una
rama de pino y un **sobre lacrado**, que es la invitación: alguien te guardó un lugar. Es
«Mi casa, mi familia» dicho con objetos: en esta casa hay sitio para toda tu familia.

Distinto del lanzamiento (casa, frontal) y del agradecimiento (corazón, fieltro oscuro): este es el
primer arte **cenital** de la campaña. Toda la escena se ve desde arriba, así que ningún objeto frontal se mezcla.

## Texto en la imagen (tal cual del pedido)
| Nivel | Texto | Fuente y estilo | Tamaño relativo |
|---|---|---|---|
| Título | NAVIDAD / EN FAMILIA | Playfair 700, mayúsculas, dos líneas | «NAVIDAD» lo más grande; «EN FAMILIA» ≈ 60 % |
| Frase | Mi casa, mi familia | Ballet | grande (≥ 12 u), escrita sobre el mantel bajo el título, como una tarjeta de lugar a mano |
| Subtítulo | Una invitación para toda la familia | Archivo 450 | una o dos líneas |
| Dato | Este domingo 29 de noviembre | Archivo 700 mayúsculas, tracking .1em | al pie, sobre el logo |

Sugerencia de texto (NO aplicada): cuando haya hora, el dato queda «Domingo 29 de noviembre · <hora>».

## Composición
- Lectura: título arriba a la izquierda → la frase en Ballet → baja al cubierto (abajo a la derecha) →
  el sobre lacrado que asoma bajo el plato → dato y logo abajo a la izquierda.
- **Interacción:** el sobre está **debajo** del plato (el plato lo pisa en una esquina, como si alguien lo
  hubiera dejado ahí): la invitación es parte de la mesa, no un sticker. El plato roza el final de la
  frase en Ballet sin tapar ninguna letra.
- La rama de pino entra por la esquina superior derecha, cortada por el borde: estamos viendo un trozo de
  una mesa más grande.
- Mucho mantel vacío: la calma de una mesa antes de que llegue la familia.

## Objetos
| Rol | Asset | Posición y escala | Capa | Sombra | Notas |
|---|---|---|---|---|---|
| protagonista | `navidad/mesa-cena` (v2, cenital) | abajo derecha, sale por la derecha/abajo, ~62 % | frente | apoyo | el plato es el ancla visual |
| apoyo | `navidad/sobre-lacre` (cenital) | bajo el borde izquierdo del plato, girado ~-12°, ~30 % | atras (debajo del plato) | apoyo | el sello de lacre visible |
| esquina | `navidad/rama-pino-pinas` (v2, cenital) | esquina superior derecha, sale por arriba y por la derecha, ~38 % | atras | apoyo | |

## Fondo, luz y filtro
- Fondo: `texturas/lino-crema`: es el **mantel**. Tono claro (es una invitación).
- Filtro: `calido`, la luz de una tarde en casa.
- Sombras: todas de apoyo y cortas (todo está sobre la mesa); nada flota.

## Por formato
- **feed:** como arriba.
- **story:** título más abajo (zona segura de 260 px), el cubierto más grande abajo; el dato y el logo
  quedan por encima de los 360 px inferiores (sin texto encima del cubierto).
- **screen:** texto en la mitad izquierda; a la derecha el cubierto grande con el sobre; la rama arriba a
  la derecha. Se lee a 10 m: el dato grande.

## Assets nuevos (para /jer-asset)
Ninguno: `mesa-cena` v2, `sobre-lacre` y `rama-pino-pinas` v2 ya son cenitales. Si en la lupa el sello
del sobre se lee como letras (aviso de su ficha), se considera una v2 del sobre con un sello liso.

## Referencias
- BRAND §11 (objetos táctiles, texto entre capas) y el póster de suéter tejido de `refs/` (objeto central + dato).

## Criterios para dar el arte por bueno
- «NAVIDAD EN FAMILIA» se lee entero y ninguna letra queda tapada.
- Se entiende que es una mesa vista desde arriba (todo cenital, sombras cortas de apoyo).
- El sobre lacrado se reconoce como invitación y está debajo del plato, no flotando encima.
- La fecha se lee en el móvil sin zoom.
- El story no tiene texto en los 260 px de arriba ni en los 360 px de abajo.
