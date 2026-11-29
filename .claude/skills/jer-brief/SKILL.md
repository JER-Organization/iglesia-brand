---
name: jer-brief
description: Escribe el BRIEF CREATIVO de un arte de JER Iglesia — el «sueño» en papel antes de producirlo — en `iglesia-brand/artes/<campaña>/<id>/brief.md`: concepto, la idea visual que lo hace memorable, composición y jerarquía, qué objetos van y cómo (protagonista, capa, si sale del borde, si tapa el título), fondo, tipografía exacta (qué palabra en Playfair, cuál en Ballet, qué va en Archivo y con qué peso), filtro y luz, y qué hace distinto cada formato. Tiene libertad para soñar más allá de la librería: lo que no existe lo pide como asset nuevo. Úsala cuando pidan el brief, la idea o la dirección creativa de un arte o de todo un plan, o cuando `/jer-arte` encuentre una fila sin brief.
argument-hint: <campaña>/<id> · <campaña> [--desde AAAA-MM-DD --hasta AAAA-MM-DD] · "<idea suelta>"
allowed-tools: Bash, Read, Write, Edit, Agent
---

# jer-brief — soñar el arte antes de hacerlo

El brief es el **director de arte**. `/jer-arte` es el **productor**: cumple el brief con lo que hay en
la librería y genera lo que falta. Separarlos evita lo que pasa cuando se diseña con la librería
abierta: se arma con lo que está a mano y todo sale parecido.

```
iglesia-brand/artes/<campaña>/<id>/brief.md      ← una fila del plan = un brief
```

Plantilla obligatoria: [`references/plantilla-brief.md`](references/plantilla-brief.md).

## Antes de soñar, leer (en este orden)

1. **La fila del plan** (`plan/<campaña>.csv`): `tematica` (qué se dice y para qué), `titulo_arte`, `texto_arte`,
   `formatos`, `notas`. El texto de la imagen sale de aquí **tal cual**: el brief decide cómo se ve,
   no qué dice. Si algo del texto no funciona visualmente, se propone en el brief («sugerencia de
   texto») y se avisa; no se cambia solo.
2. **`brand/BRAND.md`** — en especial §3 tipografía, §11 objetos táctiles y la sección de la campaña.
3. **`artes/<campaña>/*/brief.md` ya escritos** — para no repetir la idea de la semana pasada. Una
   campaña es una familia: mismo sistema, ideas distintas.
4. **`assets/CATALOG.md`** — solo para saber qué existe, **no para limitarse**.
5. **`series/<serie>/SERIE.md`** si la fila es de una serie con identidad propia (`/jer-serie`): manda
   la estructura de la serie; el brief sueña dentro de ella. **`fotos/CATALOG.md`** (`/jer-foto`) para
   historias y personas: solo fotos con consentimiento; si no hay, el brief dice qué foto pedir.
6. **`refs/CATALOG.md`** (`/jer-pinterest`) — buscar 1–2 referencias por `pieza` o `composicion` y
   citarlas por su carpeta.

## Cómo sueña un buen brief

- **Una idea, no un inventario.** «La canasta se está llenando: los panes llegan cayendo desde arriba y
  el número de la meta es la canasta» es una idea. «Canasta, árbol, estrella y texto» no lo es.
- **El objeto cuenta el mensaje.** Elegir por `significado` antes que por belleza: un culto pide vela o
  estrella de Belén; la meta pide canasta, pan, mesa; una historia de familia pide casa, mesa, llave.
- **Interacción entre texto y objeto.** Lo que separa esto de Canva: el objeto **tapa una parte** del
  título, el texto **se apoya** en el objeto, una cinta **pasa por detrás** de una palabra, la estrella
  **reemplaza** el punto de una i. Siempre sin volver ilegible una palabra (BRAND §11).
- **Jerarquía de 3 niveles como máximo:** lo que se ve a 1 m (título + protagonista), lo que se lee al
  detenerse (frase emocional en Ballet, subtítulo), el dato (fecha, hora, lugar en Archivo).
- **Pocos objetos (1–3) con escala creíble:** una galleta no es más grande que un árbol (`escala_real`
  de la ficha). Uno manda, los demás acompañan.
- **El fondo es una decisión:** claro (papel crema, lino) para anunciar e invitar; oscuro (terciopelo
  bordó, fieltro oliva) para cultos y momentos íntimos. Textura sí; liso nunca.
- **Luz y sombra con física:** una sola luz (arriba a la izquierda). Lo que se apoya lleva sombra de
  contacto; lo que cuelga, sombra lejana y suave; lo que brilla, ninguna. Si el brief pide algo
  distinto (contraluz, una vela que ilumina), dice cómo se logra.
- **Soñar en grande está permitido.** Si la idea necesita un objeto que no existe («un sobre de papel
  kraft abierto del que sale una estrella»), se describe en «Assets nuevos» con su descripción en
  inglés lista para `/jer-asset`. Límite práctico: **2 assets nuevos por arte** y siempre reutilizables
  en otros artes (no objetos de un solo uso).

## Tipografía (la del sistema, sin excepciones)

| Rol | Fuente | Uso |
|---|---|---|
| Título de campaña | Playfair Display 700, mayúsculas o versalitas | 1–3 palabras, grande, el ancla |
| Frase emocional | Ballet (script) | Una palabra o dos. **Nunca menos de 8 u** ni en texto chico |
| Dato y etiquetas | Archivo (450 texto, 700–900 etiqueta), tracking de mayúsculas `.1em` | Fecha, hora, lugar, chips |
| Marca madre fuera de campaña | Archivo 900 itálica extendida, 9° | Ver `brand/tokens.json` |

El brief dice **qué palabra** va en cada una («UNA / NAVIDAD» Playfair, «más» Ballet cruzando entre
las dos líneas), si va en negrita, mayúsculas o itálica, y su tamaño relativo (mucho más grande que…).

## Formatos

Cada formato del plan es una composición, no un recorte: el brief dice qué cambia en `story` (zona
segura: 260 px arriba, 360 px abajo; el protagonista puede crecer en vertical) y en `screen` (horizontal:
el texto a un lado y el objeto al otro, se lee a 10 m en la pantalla del culto).

## Pantalla en vivo (solo filas con canal `pantalla`)

El brief agrega la sección `## Pantalla en vivo` de la plantilla: escena de `/jer-pantalla`, fondo oscuro
si el arte es claro, qué se mueve y cómo (`mov` y `luz` de cada objeto), qué entra primero y `movimiento`
(1; 0,5 en oración y lectura). Las reglas de sala oscura son de `brand/BRAND.md` §12: no se repiten aquí.

## Lotes

Para un plan entero: leer **todas** las filas primero y escribir una línea de concepto por arte (para
que la campaña tenga variedad y ritmo), y después los briefs. Más de 6 briefs → subagentes de 4–6
filas, en paralelo, a cada uno con: sus filas, la lista de conceptos ya asignados, la plantilla y las
rutas de BRAND.md y los catálogos. Al final, `plan`: `estado=brief` en cada fila con brief.

## No se hace

- No escribir `data.json` ni tocar plantillas: eso es de `/jer-arte`.
- No briefear filas con `[POR CONFIRMAR]` en el texto de imagen sin avisarlo arriba del brief (el
  brief puede escribirse, pero `/jer-arte` no renderiza hasta que se confirme).
- No pedir fotos de personas generadas con IA para publicar. Las historias usan fotos reales que entrega
  la iglesia: el brief dice qué foto hace falta («retrato de la familia en su mesa, luz de ventana»).
