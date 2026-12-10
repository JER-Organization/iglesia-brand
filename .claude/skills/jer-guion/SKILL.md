---
name: jer-guion
description: Es el GUIONISTA de JER Iglesia — escribe, ANTES de grabar, los videos que se hacen a propósito para redes, sobre todo los de humor (sketches, POV, «cosas que pasan en la iglesia», expectativa vs. realidad, dúos del elenco, tendencias adaptadas) y también anuncios o invitaciones actuados. Parte de una fila del plan, una tendencia o un pedido y deja `shorts/guiones/<id>/guion.md`: la idea en una línea, el gancho de 1,5 s, los beats con su remate, el puente al mensaje, la hoja de rodaje plano a plano (encuadre, quién, acción, línea exacta, utilería, cuántas tomas) para que el elenco grabe sin adivinar, y la intención de edición (dónde va el corte en seco, el punch-in a la reacción, el silencio antes del remate, qué efecto de la librería cae en qué palabra). Cuando llegan las tomas, `/jer-clips` lo usa como storyboard. Úsala cuando pidan ideas o guiones para reels o TikToks, algo gracioso o divertido, un sketch, un POV, un video con el elenco, «qué grabamos esta semana», adaptar una tendencia o un audio de moda, o cuando una fila de video del plan no tenga material grabado.
argument-hint: ideas "<tema o fila>" [--cuantas 5] · <campaña>/<id> · "<pedido libre>" · rodaje <id> · revisar <id>
allowed-tools: Bash, Read, Write, Edit, Skill, WebSearch
---

# jer-guion — lo que se escribe antes de grabar

El video de JER nace de dos lados. Del culto (material que ya existe: `/jer-clips` elige) y de **lo que se graba a
propósito**. Esta skill es el segundo: escribe lo que el elenco va a hacer frente a la cámara, para que la grabación
llegue con un plan y la edición ya sepa dónde está el chiste.

```
fila del plan · tendencia · pedido ──► /jer-guion ──► shorts/guiones/<id>/guion.md (+ hoja de rodaje)
                                                          │  el elenco graba (celular o Sony)
                                                          ▼
                                    /jer-clips ingerir --tipo tomas ──► cortes.json (sigue el guion) ──► /jer-short
```

| Capa | Aquí |
|---|---|
| Criterio del humor | [`references/humor.md`](references/humor.md) (formatos, mecánica del chiste, límites) |
| Criterio de edición | `jer-edicion/references/oficio.md` §1 (gancho) y §11 (humor), `shorts/_kit/CATALOG.md` (kit `comedia`) |
| Sonidos | `sonidos/CATALOG.md` — los de humor: `sfx/boing`, `disco-raya`, `redoble`, `ta-da`, `risas`, `reloj-tictac`, `golpe-madera`; cama `musica/alegre-divertido` |
| Elenco | La memoria del repo y `cortes.json` anteriores (quién es quién, con consentimiento) |

Repo: la raíz de este repositorio (rutas relativas a ella). Es **dirección** (como `/jer-brief` y `/jer-clips`): elige de las librerías y
pide lo que falta a la dueña; no genera audio, no monta ni renderiza.

## Las trampas, primero

| Trampa | Qué pasa | Qué hacer |
|---|---|---|
| **Chiste que se explica** | El remate llega y después alguien dice «porque…»: se mata | El remate es lo último del beat; el puente al mensaje es **una** línea, distinta, después de un respiro |
| **Sermón con disfraz** | Un sketch de 10 s y 40 s de reflexión: la gente desliza en el segundo 12 | Humor ≥ 70 % del tiempo. El mensaje cabe en una frase (en el rótulo final o en la boca del personaje) |
| **Gancho que no se ve** | Abre con alguien caminando hacia la cámara | El primer cuadro ya muestra el conflicto (la cara, el objeto, la situación) y el texto en pantalla lo nombra en ≤ 7 palabras (oficio §1) |
| **Reírse DE alguien** | Una persona real, otra iglesia, un acento, la edad o el cuerpo como remate | Se ríe de la situación que todos vivimos, nunca de una persona ni de lo sagrado (`humor.md` → Límites). Test: ¿la persona del chiste se ríe primero? ¿el pastor lo compartiría? |
| **Guion de escritorio** | Líneas largas que nadie dice así; diez planos para 20 s | Líneas que se dicen de corrido en ≤ 3 s; 4–8 planos para un reel de 15–35 s. Leer el guion en voz alta con cronómetro |
| **Grabar sin colchón** | El remate pegado al «¡corte!»; no hay de dónde cortar | Cada plano: 2 s antes de la acción y 2 s después. 3 tomas del remate con intensidades distintas (seco, exagerado, mínimo) |
| **Encuadre de 720p** | Se graba abierto en la Sony; el proxy es 1280×720 y en 9:16 no queda nada | En Sony, encuadrar más cerrado de lo que parece y centrado (el 9:16 recorta los lados). Si se puede, celular en vertical (mejor para humor: es el lenguaje nativo) |
| **Audio de tendencia en el render** | El audio de moda tiene derechos: Instagram silencia o baja el alcance | El guion marca «audio: lo pone redes en la app» y la pieza se monta con la voz y los efectos propios |
| **Niños como remate** | Un menor protagoniza el chiste o la invitación | Oficio §8 (Código de la Niñez, art. 52): no. Un niño de fondo, con permiso del representante |
| **Inventar datos** | El sketch anuncia «el sábado a las 7» | Datos del plan o `[POR CONFIRMAR]` (regla 3 del repo); el rótulo con el dato lo pone `/jer-short` |

## Flujo

1. **Leer** la fila del plan (si hay: `tematica`, `cta`, `fecha`, `canales`), `references/humor.md` y oficio §1 y §11.
   Si el pedido es «ideas», pasar al paso 2; si ya hay una idea elegida, al 3.
2. **Ideas** (`ideas "<tema>"`): 3–5 en el chat, cada una con formato, la idea en una línea, el gancho y por qué
   funciona para JER. Variar formatos (no cinco POV). Si una viene de una tendencia, decir cuál y el enlace
   (WebSearch). No crean filas en el plan (regla «solo lo planificado»): la elegida va a `/jer-plan` y vuelve aquí.
3. **Guion** (`<campaña>/<id>` o pedido): escribir `shorts/guiones/<id>/guion.md` con la plantilla de abajo. El `id`
   es el de la fila del plan (permanente: será la carpeta del short). Sin fila, uno provisional
   `<AAAA-MM-DD>-<slug>` y avisar que falta la fila.
4. **Leerlo en voz alta con cronómetro** (estimar 2,5 palabras/s en diálogo, más las pausas marcadas). Si pasa de 35 s
   en un sketch, cortar un beat, no acelerar.
5. **Test de la pieza** (oficio §9) + **test de humor** (`humor.md`): ¿se entiende sin sonido en los 3 primeros s? ¿hay
   UN remate claro? ¿alguien queda mal? Un «no» = reescribir.
6. **Sonido:** cada efecto con su id de la librería y el beat donde cae. Lo que no existe → pedirlo a `/jer-sonido`
   con el uso exacto («golpe de puerta cómico, 0,4 s»), no se inventa un id.
7. **Tendencia:** si la idea vino de `/jer-tendencias`, marcarla `usada` con el id del guion (`tendencias/registro.jsonl`).
8. **Plan:** en la fila, `estado=brief` (como `/jer-brief`: el guion es el brief del video) y en `notas` la ruta del guion.
9. **Entregar** el guion y la hoja de rodaje lista para mandar al elenco (`rodaje <id>` la imprime sola, en texto
   plano para WhatsApp: plano, quién, línea, utilería).

## `guion.md`

```markdown
# <título interno> — <id>

| | |
|---|---|
| Fila del plan | <campaña>/<id> (o «falta fila») |
| Formato | sketch 3 tiempos · POV · cosas-que-pasan · expectativa-realidad · dúo · pregunta · tendencia |
| Duración | 25 s (lectura con cronómetro) |
| Destino | reel 9:16 · IG + FB + TikTok |
| Kit | comedia (o el que pida: `estandar`, el de la campaña) |
| Elenco | Rosita (la que llega tarde), Melissa (la acomodadora) — consentimiento: sí |
| Lugar y utilería | entrada del templo; una Biblia, un vaso de café |

## La idea
Una línea: la situación + el giro.

## Gancho (0–1,5 s)
Lo que SE VE en el primer cuadro · lo que se dice · el texto en pantalla (≤ 7 palabras).

## Beats
| # | Tiempo | Qué pasa | Línea exacta | Remate / reacción | Edición | Sonido |
|---|---|---|---|---|---|---|
| 1 | 0–4 s | planteo | «…» | — | `medio`, corte seco | — |
| 2 | 4–12 s | escalada | «…» | cara de Melissa | `cerrado fijo` (punch-in) | `sfx/disco-raya` en «…» |
| 3 | 12–20 s | giro | «…» | **REMATE** | silencio 0,5 s antes; corte en seco 0,3 s después | `sfx/boing` en el remate |
| 4 | 20–25 s | puente | «…» (una línea) | — | `medio empuje` | cama baja |

## El puente al mensaje
La frase que deja la pieza (≤ 12 palabras) y dónde vive: dicha, rótulo o caption. Cita bíblica: literal, con versión.

## Hoja de rodaje
| Plano | Encuadre | Quién | Acción | Línea | Tomas | Nota de actuación |
|---|---|---|---|---|---|---|
| 1 | medio, vertical, a la altura del pecho | Rosita | entra corriendo | — | 3 | colchón 2 s antes y después |

## Para la edición (/jer-clips)
- Orden de los planos, qué toma buscar («la del remate seco»), qué se enfatiza (2–4 palabras), rótulos (`nombre`, `cargo` = el personaje).
- Lo que el motor todavía no hace y la pieza necesitaría (pedirlo a `/jer-edicion componente`).

## Caption y CTA
Primera línea con el gancho; CTA del plan.
```

## No se hace

- No elegir tomas ni escribir `cortes.json`: eso es `/jer-clips` cuando llega el material (sigue el guion, pero si una
  toma improvisada es más graciosa, gana la toma y lo anota).
- No generar sonidos, objetos ni fotos: se piden a su skill dueña.
- No publicar ni programar: `/jer-publicar`.

## Cerrar el ciclo

- Un guion que funcionó (retención, comentarios, lo que el equipo dice) → su formato y su mecánica a `humor.md` con
  el ejemplo; uno que no → el porqué, también.
- Un recurso de edición que el humor pide seguido (congelar imagen, rampa de velocidad, zoom dramático) → `/jer-edicion`.
