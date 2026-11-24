# Prédica en 60 s — identidad de serie

> Tipo: **1 · contenido** (plantilla `templates/serie-predica-60s/`)
> Estado: propuesta del 2026-11-23 (/jer-serie). El nombre «Prédica en 60 s» es una propuesta del plan
> de contenido que se cierra en la reunión con el equipo.
> Fuente: `plan/README.md` «Las 7 series»: *una idea práctica del mensaje del domingo, por los pastores — 2 por semana*.
> Lámina: `series/predica-60s/muestra.jpg` · Re-render: `series/predica-60s/render-muestra.sh`

## Concepto
Una idea del domingo que te llevas en un minuto. La portada promete eso: el reloj de 60 s y una sola
idea en grande, sin versículo suelto.

## La firma (lo que no cambia nunca)
1. **Chip** «PRÉDICA EN 60 s» arriba a la izquierda (fondo `claro`, inclinado 9°: el único motivo a 9°).
2. **Reloj** arriba a la derecha: anillo con el arco de 300° en `acento` y ▶ al centro (60 s de reel).
3. **Título con base fija**: el título crece hacia ARRIBA desde una línea que no se mueve; debajo,
   siempre en el mismo sitio, el filete de `acento`, el predicador y la fecha.
4. **Fondo oscuro de la capa** (`--c-fondo`) con la textura en relieve (gris + soft-light): el texto
   siempre es claro y el color lo decide la capa, no la textura.
5. **Objeto** opcional (`escena`) abajo a la derecha, saliendo por el borde, detrás del texto.
6. **Logo** abajo a la izquierda.

Se distingue de `templates/jer` (reel con banda inclinada al centro) y de `escena` (título gigante con
objetos entre capas, fondo claro) por: base del título fija a la izquierda, reloj, fondo siempre oscuro.
Las próximas series (Café con los pastores, La pregunta…) **no** deben repetir chip-izquierda +
reloj-derecha + título-izquierda: cambiar al menos dos rasgos.

## Atmósfera
La pone la capa vigente. Probada con `brand/tokens.json` (noche + ámbar, Archivo 900 itálica) y
`series/navidad-2026/tokens.json` (bordó + crema, Playfair 700), y con la capa de EJEMPLO
`series/ejemplo-serie-predicas/` (tipo 2). En Navidad el acento es crema, igual que el texto: la
palabra de `titulo2` no cambia de color (es lo que decide la capa).

## Slots y variables
| Slot | Qué va | Largo | Obligatorio |
|---|---|---|---|
| `titulo` | la idea de la prédica (de `titulo_arte` del plan, tal cual) | 2–6 palabras | sí |
| `titulo2` | una palabra de acento al final, en `--c-acento` (y en la fuente `acento` si la capa la define) | 1 palabra | no |
| `predicador` | nombre del pastor | ≤ 30 caracteres | sí (confirmado; si no, `[POR CONFIRMAR]` y no se renderiza) |
| `fecha` | «Domingo 6 de diciembre» | ≤ 26 caracteres | sí |
| `fondo` | textura `asset:texturas/…` (cualquiera: se pasa a gris) | — | sí |
| `escena` | un objeto `asset:…` con `puede_salir_por` abajo/derecha (biblia, casita, vela, cruz…) | — | no |
| `objetos[]` | objetos libres (runtime.js) — solo si el brief lo justifica | — | no |

Variables permitidas en `css` / `css_<formato>`: `--escena-x`, `--escena-y`, `--escena-w`,
`--escena-rot`, `--escena-brillo`, `--textura` (0–1, relieve del fondo), `--title-size` (solo para
bajarlo). Todo lo demás es la estructura de la serie y no se toca por arte.

## Qué cambia por formato
| Formato | Uso | Composición | Lectura |
|---|---|---|---|
| story 1080×1920 | portada de reel / historia | chip + reloj arriba (y > 340), base del título a ~1085 px (dentro del recorte 3:4 del perfil), logo a 1480, objeto abajo a la derecha | zona segura 260/360 libre; texto ≥ 9 px a 390 |
| feed 1080×1350 | post | igual, más compacto; el objeto sale por abajo | ≥ 9 px a 390 |
| screen 1920×1080 | **miniatura de YouTube** (+ `miniatura_1280x720.jpg`) y pantalla | texto en el 60 % izquierdo, objeto a la derecha; chip 5,2u, predicador 5,6u, fecha 5u, título 15u | todo ≥ 9 px a 320 px |
| square | no previsto por el plan; funciona pero no se revisó con lupa | — | — |

## Cómo se usa
- `/jer-plan`: `serie` = «Prédica en 60 s», `pieza` = `predica`, `formatos` = `story` (+ `screen` si va a YouTube, + `feed` si se publica como post).
- `/jer-brief`: decide el objeto de `escena` (por `significado` de la idea), si hay palabra de acento y la textura. No rediseña la estructura.
- `/jer-arte` (`artes/<campaña>/<id>/data.json`):
  ```json
  { "plantilla": "serie-predica-60s", "formatos": "story,screen",
    "titulo": "<idea, 2–5 palabras>", "titulo2": "<palabra de acento>",
    "predicador": "<nombre confirmado>", "fecha": "Domingo 6 de diciembre",
    "fondo": "asset:texturas/terciopelo-bordo", "escena": "asset:general/biblia-abierta" }
  ```
  Dentro de una serie de prédicas, agregar `"tokens": "<slug de la serie>"`.
- El segundo clip de la semana reusa la misma portada con otro `titulo`.

## Pendiente de aprobar
- Nombre de la serie (propuesta del plan).
- Paleta anual de la marca madre (noche + ámbar): POR APROBAR.
- Nombres de los pastores que la presentan y la idea de cada domingo (`[POR CONFIRMAR]` en el plan).
