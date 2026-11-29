# Plantilla de `series/<slug>/SERIE.md`

Copiar, llenar y borrar las indicaciones entre `<…>`. Lo no confirmado va como `[POR CONFIRMAR]`.

```markdown
# <Nombre de la serie> — identidad de serie

> Tipo: **1 · contenido** (plantilla `templates/serie-<slug>/`) | **2 · prédicas** (capa `series/<slug>/tokens.json`)
> Estado: <propuesta / aprobada el AAAA-MM-DD por … / EJEMPLO — no aprobada>
> Fuente: <plan/README.md «Las 7 series» · pedido del usuario del AAAA-MM-DD>
> Lámina: `series/<slug>/muestra.jpg` · Re-render: `series/<slug>/render-muestra.sh`

## Concepto
Una frase: qué promete la serie a quien la ve. Qué es, frecuencia, quién la hace (del plan).

## La firma (lo que no cambia nunca)
1. <chip «…» en …>
2. <posición del título: …>
3. <motivo pequeño: …>
4. <objeto: dónde y cómo>
5. <logo: dónde>
Se distingue de <otra serie> por: <al menos dos diferencias de estructura>.

## Atmósfera
- Tipo 1: la pone la capa vigente (marca madre, campaña o serie de prédicas). Probada con: <capas>.
- Tipo 2: paleta por roles (tabla con hex y rol, y si está aprobada), fuente de acento y dónde se usa,
  textura, objetos de la librería (`asset:…`) y los que faltan. Hereda de: <brand | campaña>.

## Slots y variables (lo que llena `/jer-arte`)
| Slot | Qué va | Largo | Obligatorio |
| `titulo` | … | 2–6 palabras | sí |
Variables permitidas en `css`/`css_<formato>`: <…>. Lo demás NO se toca por arte.

## Qué cambia por formato
| Formato | Uso | Composición | Notas de lectura |
| story 1080×1920 | portada de reel | … | zona segura 260/360; recorte del perfil 3:4 |
| feed 1080×1350 | … | … | … |
| screen 1920×1080 | miniatura YouTube (+ 1280×720) | … | todo ≥ 5u: se ve a 320 px |

## Cómo se usa
- `/jer-plan`: `serie` = «<nombre>», `pieza` = <…>, `formatos` = <…>.
- `/jer-brief`: decide <objeto, acento, textura>; no rediseña la estructura.
- `/jer-arte`: `"plantilla": "serie-<slug>"` [+ `"tokens": "<slug>"`]. Ejemplo de `data.json`: …
- `/jer-pantalla` (tipo 2): `"tokens": "series/<slug>/tokens.json"`.

## Pendiente de aprobar
- <nombre de la serie, colores, objetos nuevos, …>
```
