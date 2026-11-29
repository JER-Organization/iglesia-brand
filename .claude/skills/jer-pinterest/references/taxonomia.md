# Taxonomía de `ref.json` (referencias gráficas fijas)

Vocabulario **cerrado**: es lo que permite filtrar el catálogo sin leer cada `CLAUDE.md`. Si una
referencia necesita un término que no está, se agrega aquí con su definición **antes** de usarlo.
Todos en `kebab-case`, sin tildes.

## `pieza` — qué ES (1–2)

| Término | Es |
|---|---|
| `poster-evento` | Anuncio de un evento con fecha, hora y lugar |
| `poster-serie` | Arte principal de una serie de prédicas o de una campaña |
| `portada-reel` | Portada vertical de video con título |
| `story` | Pieza 9:16 pensada para stories (encuesta, cuenta regresiva, aviso) |
| `pantalla` | Slide 16:9 para la pantalla del culto (anuncio, prédica, letra) |
| `miniatura` | Miniatura de YouTube |
| `carrusel` | Una lámina de un carrusel |
| `cita` | Frase o testimonio como protagonista |
| `dato` | Un número o una meta como protagonista (avance, contador) |
| `lower-third` | Texto inferior con nombre sobre video |
| `identidad` | Muestra de un sistema: paleta, tipografía, aplicaciones |

## `composicion` (1–3)

| Término | Es |
|---|---|
| `centrada` | Eje vertical central, simétrica |
| `asimetrica` | Peso a un lado, aire al otro |
| `foto-completa` | Foto a sangre con el texto encima |
| `banda` | Foto en una franja y color sólido en otra |
| `split` | Dos mitades: imagen y texto |
| `marco` | La imagen dentro de un arco, un marco o una forma |
| `solo-tipografia` | Sin imagen: el texto es la pieza |
| `collage` | Varias fotos o recortes |
| `recorte` | Persona u objeto recortado sobre fondo |
| `grilla-modular` | Bloques en una retícula visible |
| `diagonal` | Ejes, cortes o franjas inclinadas |
| `espacio-negativo` | Más del 50 % del cuadro vacío a propósito |

## `tipografia` (1–3)

| Término | Es |
|---|---|
| `serif-display` | Serif de alto contraste para títulos |
| `sans-extendida` | Grotesca ancha (familia del logo JER) |
| `sans-condensada` | Grotesca angosta y alta |
| `sans-geometrica` | Formas circulares puras |
| `script` | Caligráfica o manuscrita |
| `mixta` | Combina dos familias contrastantes en el título |
| `caja-alta-espaciada` | Mayúsculas con tracking amplio (etiquetas, fechas) |
| `titular-gigante` | El título ocupa más del 40 % del cuadro |
| `texto-en-imagen` | El texto interactúa con la imagen (detrás de un objeto, recortado) |

## `imagen` — tratamiento de la imagen (0–3)

| Término | Es |
|---|---|
| `foto-real` | Fotografía de personas o lugares reales |
| `ilustracion` | Ilustración vectorial o pintada |
| `3d-render` | Objetos 3D o fotomontaje hiperrealista |
| `duotono` | Foto en dos colores |
| `blanco-negro` | Foto monocroma |
| `calida` | Gradación cálida (ámbar, dorado) |
| `fria` | Gradación fría (azules, verdes) |
| `textura` | Papel, grano, ruido, polvo visibles |
| `luz` | Destellos, bokeh, rayos, brillo como recurso |
| `sin-imagen` | Solo color y tipografía |

## `elementos` — recursos gráficos (0–5)

`grano`, `papel`, `formas-organicas`, `formas-geometricas`, `lineas-finas`, `franjas`, `arco`,
`estrella`, `pastilla`, `iconos`, `degradado`, `sombra-larga`, `brillo`, `sello`, `numeros-grandes`

## `mood` (1–3)

`calido`, `solemne`, `festivo`, `juvenil`, `familiar`, `minimal`, `editorial`, `energico`,
`intimo`, `elegante`, `urbano`, `esperanzador`

## `temporada` (0–2)

`navidad`, `adviento`, `ano-nuevo`, `semana-santa`, `madre`, `padre`, `aniversario`, `general`

## Campos libres (no se filtran)

- `titulo_es`: nombre corto en español que describa la pieza, no su texto.
- `usos_jer`: 1–3 frases. **Para qué pieza del plan de JER sirve** (p. ej. «Portada de la serie
  Prédica en 60 s», «Anuncio de pantalla de la cena navideña»).
- `toma`: lo transferible en una frase («título enorme en serif + etiqueta espaciada encima»).
- `evitar`: lo que NO se copia (clichés, recursos que chocan con JER).
- `afinidad_jer` 1–5: cuánto encaja con la marca madre JER (sans extendida, inclinación de 9°,
  juvenil, «Mi casa, mi familia», fotos reales). Una pieza linda y ajena a JER es un 2.
- `complejidad` 1–5: cuánto cuesta recrearla en HTML. 5 = exige 3D o fotomontaje a mano.
