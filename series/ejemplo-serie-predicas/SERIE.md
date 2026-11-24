# [EJEMPLO] Casa sobre la roca — identidad de serie

> Tipo: **2 · prédicas** (capa `series/ejemplo-serie-predicas/tokens.json`)
> Estado: **EJEMPLO — no aprobada.** Existe solo para demostrar el tipo 2 de `/jer-serie`. El nombre,
> la paleta y los objetos son ilustrativos; no se publica nada con esta capa ni se usa en el plan.
> Lámina: `series/ejemplo-serie-predicas/muestra.jpg` · Re-render: `series/ejemplo-serie-predicas/render-muestra.sh`

## Concepto
Una serie de varios domingos sobre construir la vida (y la casa) sobre algo firme. Atmósfera de piedra
y madera: sobria, cálida, estable.

## La firma
Es la de la portada «Prédica en 60 s» (`series/predica-60s/SERIE.md`): esta capa no cambia la
estructura. Lo que la hace reconocible dentro de la serie de contenido es la atmósfera.

## Atmósfera (lo único que define la capa)
Hereda de `brand/tokens.json` (`$extends`). Fuera de campaña; si cayera en Navidad, heredaría de `../navidad-2026/tokens.json`.

| Token | Hex | Rol | ¿Aprobado? |
|---|---|---|---|
| piedra | `#2E2B27` | fondo | **no** (ejemplo) |
| musgo | `#4A4F3A` | fondo-alt | **no** (ejemplo) |
| arena | `#E4D6BC` | claro, sobre-fondo | **no** (ejemplo) |
| ámbar | `#E2A33C` | acento (de la marca madre, POR APROBAR) | propuesta anual |
| tinta | `#121417` | sombra (marca madre) | propuesta anual |

- **Fuente de acento:** Instrument Serif itálica (`font.acento`, ya en `brand/fonts/`), solo en la palabra
  de acento (`titulo2`), en minúscula y 1,35× (`type.acento_*`). Títulos, chip y datos siguen en Archivo.
- **Textura:** `asset:texturas/papel-kraft`.
- **Objetos:** `general/casita-madera` (protagonista), `general/biblia-abierta`, `general/llave-antigua`.
  Falta `general/roca-piedra` (no se generó: pedirlo con `/jer-asset` solo si una serie real lo necesita).

## Qué cambia por formato
Lo de la plantilla `serie-predica-60s`. En el ejemplo la casita va más chica (`--escena-w: 34%`, 26 % en screen).

## Cómo se usa (si fuera real)
- `/jer-plan`: `serie` = nombre de la serie de prédicas; `pieza` = `predica`.
- `/jer-arte`: `"plantilla": "serie-predica-60s", "tokens": "ejemplo-serie-predicas"`.
- `/jer-pantalla`: `deck.json → "tokens": "series/ejemplo-serie-predicas/tokens.json"`.

## Pendiente
Todo: es un ejemplo. Para una serie real se crea otra carpeta con su slug.
