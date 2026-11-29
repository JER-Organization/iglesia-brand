---
name: jer-tendencias
description: Es el RADAR de JER Iglesia — busca en internet qué se está usando ESTA semana en Reels, TikTok y Shorts (formatos, audios en tendencia, memes, retos) y qué fechas vienen (calendario de Ecuador y de la iglesia), lo filtra por la marca y la fe (letra del audio revisada, sin política, sin burla, sin Papá Noel) y por lo que el elenco puede grabar, y deja el reporte de la semana en `tendencias/<AAAA>-S<WW>.md` con 3–5 ideas adaptadas a JER, cada una con su fuente, su fecha de caducidad y qué skill la hace. Lleva el registro de lo sugerido, usado y descartado (`tendencias/registro.jsonl`) para no repetir y para aprender qué funcionó. No crea filas en el plan: sugiere; lo elegido pasa a `/jer-guion` → `/jer-plan`. Úsala cuando pregunten qué está de moda, qué trends o audios hay, qué podemos grabar esta semana, ideas «de lo que se está viendo», qué se viene en el calendario para contenido, o al empezar la semana de contenido.
argument-hint: [semana] · fecha <AAAA-MM> · revisar <enlace> · usada <id> <guion|short> · descartar <id> "<por qué>"
allowed-tools: Bash, Read, Write, Edit, Skill, WebSearch, Agent
---

# jer-tendencias — qué se está viendo, pasado por el filtro de JER

```
WebSearch (rastreadores semanales, medios, plataformas) ─┐
tendencias/calendario.md (fechas de Ecuador y de JER) ────┼─► filtro (marca, fe, letra, elenco, derechos)
el plan de las próximas 3 semanas (plan/*.csv) ───────────┘        │
                                                                    ▼
                           tendencias/<AAAA>-S<WW>.md  (3–5 ideas, con fuente y caducidad)
                           tendencias/registro.jsonl   (sugerida · usada · descartada · caducó)
                                                                    │ el equipo elige en el chat
                                                                    ▼
                               /jer-guion (la escribe) ──► /jer-plan (la fila) ──► grabar ──► /jer-clips
```

Es **dirección temprana**: no escribe guiones (`/jer-guion`), no crea filas (`/jer-plan`, regla «solo lo
planificado») y no aprende estilos de edición (`/jer-edicion aprender`, si una tendencia trae una forma de editar).

## Las trampas, primero

| Trampa | Qué pasa | Qué hacer |
|---|---|---|
| **Creerle a un solo rastreador** | Los sitios de «trending audio this week» no coinciden entre sí; algunos parecen generados solos | Una tendencia entra si aparece en **≥ 2 fuentes independientes** o en la fuente oficial (Instagram → audios en tendencia del panel profesional; TikTok Creative Center → canciones/hashtags por país). Si no se pudo confirmar, se dice «a verificar en la app» |
| **El resumen de la búsqueda inventa** | El resumen de WebSearch nombra una tendencia («café que arranca Last Christmas») que después ninguna página confirma (visto en la primera corrida, 2026-11-29) | Toda tendencia del reporte lleva el enlace a una página que la describe. Si solo aparece en el resumen, va a «Verificar en la app» o fuera |
| **Lo global no es Ecuador** | La mayoría de las fuentes son de EE. UU. o España | Decir de dónde es cada dato. Preferir: TikTok Creative Center con región, medios ecuatorianos, lo que el equipo de redes ve en su feed. Pedirle al equipo 2–3 capturas de su «Para ti» vale más que diez artículos |
| **La letra del audio** | Un audio pegajoso con letra sexual, violenta o burlona: la pieza de la iglesia lo «canta» | Antes de sugerir un audio con letra: buscar la letra y resumirla en una línea en el reporte. Si es dudosa, fuera (o solo la parte instrumental, dicho explícitamente) |
| **Audio con derechos en el render** | Instagram silencia o baja el alcance | El audio de tendencia **lo agrega redes en la app al publicar**; la pieza se monta sin él (voz y efectos propios), con el tiempo marcado para que calce. Lo dice el reporte y la guía de `/jer-publicar` |
| **Llegar tarde** | Una tendencia de audio dura 1–3 semanas; grabada, editada y publicada en 10 días ya pasó | Cada idea lleva `caduca` (fecha estimada). Las de audio/meme solo si se pueden grabar en ≤ 4 días; si no, se prefiere un **formato** (dura meses) o una **fecha** (se planifica) |
| **Meme político o de tragedia** | Apagones, elecciones, desastres: viralísimos y divisivos o dolorosos | Fuera siempre. Una situación cotidiana compartida (la lluvia, el tráfico) solo si no hay víctimas ni culpables |
| **Copiar el video** | Se replica el video de otro creador | Se toma el **formato** (la mecánica), nunca su contenido, su imagen ni su texto. Las referencias no se suben a Drive ni se republican |
| **Rellenar el plan** | Cinco tendencias = cinco filas que nadie decidió | Se sugieren en el chat. Solo lo que el equipo elige pasa a `/jer-guion` |
| **Fechas inventadas** | «El Día de X es el 14» sin comprobar | `calendario.md` distingue fijas, variables (con cómo se calculan) y `[POR CONFIRMAR]` |

## `semana` (lo normal: el lunes, o al empezar la semana de contenido)

1. **Contexto.** Leer `tendencias/registro.jsonl` (qué ya se sugirió, usó o descartó — no repetir lo descartado ni
   lo caducado), `tendencias/calendario.md` (fechas de las próximas 6 semanas) y las filas del plan de las próximas
   3 semanas (`plan/*.csv`: qué campaña está activa y qué piezas de video no tienen material).
2. **Buscar** (WebSearch, en paralelo, `extended` para lo de esta semana):
   - formatos y audios de la semana en Reels/TikTok (rastreadores semanales: Later, DashSocial, Metricool,
     Creative Center; anotar la fecha de cada dato);
   - lo latinoamericano y ecuatoriano (medios de Ecuador, Metricool en español, «tendencias TikTok Ecuador»);
   - contenido de iglesias que esté funcionando (formatos de otras iglesias: se toma la mecánica);
   - la temporada (Navidad, Año Viejo, inicio de año…) si está a ≤ 6 semanas.
   Si el equipo mandó enlaces o capturas, esas primero (`revisar <enlace>`).
3. **Filtrar** cada candidata con la tabla de arriba y `jer-guion/references/humor.md` → Límites. Si el audio
   tiene letra: buscarla y resumirla.
4. **Adaptar** 3–5 ideas a JER (variando: no tres audios de baile). Cada una: qué es la tendencia (con fuente y
   fecha), la idea para JER en una línea, formato, quién del elenco, qué hace falta (lugar, utilería), dificultad
   (rápida ≤ 1 h de grabación · media · producción), `caduca`, y la skill que la sigue (`/jer-guion`, `/jer-clips`
   si sale de material que ya existe, `/jer-arte` si es un carrusel o imagen).
5. **Escribir** `tendencias/<AAAA>-S<WW>.md` (plantilla abajo) y agregar una línea por idea a `registro.jsonl`
   con `estado: "sugerida"`.
6. **Entregar** en el chat: las ideas en una tabla corta, cuál recomiendo y por qué, y qué verificar en la app.
   El equipo elige → `/jer-guion <idea>`.

## Otros comandos

- `fecha <AAAA-MM>` — solo el calendario de ese mes y qué contenido pide cada fecha (para planificar con tiempo).
- `revisar <enlace>` — un video o tendencia que mandó el equipo: qué es, si pasa el filtro, cómo se adapta.
- `usada <id> <guion|short>` · `descartar <id> "<por qué>"` — actualizan `registro.jsonl`. Cuando `/jer-guion` toma
  una idea, la marca `usada` con el id del guion. Las sugeridas que pasan su `caduca` quedan `caduco` en la
  siguiente `semana`.

## `tendencias/<AAAA>-S<WW>.md`

```markdown
# Tendencias — semana <WW> de <AAAA> (<lunes> al <domingo>)

Buscado el <fecha>. Campaña activa: <…>. Fechas que vienen: <…>.

## Recomendada
<idea> — por qué esta y no otra (una línea).

## Ideas
| id | Tendencia (fuente, fecha) | Idea para JER | Formato · elenco | Dificultad | Caduca | Sigue |
|---|---|---|---|---|---|---|
| 2026-S48-cafe | Café que «arranca» Last Christmas ([Later](…), 27 nov) | … | POV · Melissa | rápida | ~10 dic | /jer-guion |

## Audios (para que redes los agregue en la app)
| Audio | Letra en una línea | Uso |
|---|---|---|

## Descartadas esta semana
Lo viral que NO se toca, y por qué (política, letra, burla…).

## Verificar en la app
Lo que no se pudo confirmar con dos fuentes.

## Fuentes
- [título](url) — fecha del dato
```

## `registro.jsonl` (una línea por idea, nunca se borra)

```json
{"id": "2026-S48-cafe", "semana": "2026-S48", "tendencia": "café + Last Christmas", "tipo": "audio|formato|meme|fecha|reto",
 "plataformas": ["instagram", "tiktok"], "fuentes": ["https://…"], "idea": "…", "caduca": "2026-12-10",
 "estado": "sugerida|usada|descartada|caduco", "guion": null, "short": null, "nota": ""}
```

Lo `usada` con su `short` publicado se cruza con las métricas cuando existan (`/jer-metricas`, pendiente): así se
aprende qué tipo de tendencia funciona en JER.

## Cerrar el ciclo

- Una fuente que acertó varias semanas (o que siempre falla) → anotarla aquí, en «Fuentes que sirven».
- Una fecha que faltaba en el calendario → `calendario.md`.

### Fuentes que sirven (2026-11)

- **Virlo** (`virlo.ai/trends/<AAAA-MM>`): la mejor de la primera corrida — tabla de tendencias vivas con etapa
  (subiendo, en su punto, en baja), primera vista y cantidad de videos; se actualiza a diario. Leerla con el agente
  `web-fetch` (los resúmenes de búsqueda solo traen el título).
- Letras: buscar la letra y leerla con `web-fetch` pidiendo SOLO el resumen y si tiene contenido sexual, vulgar,
  drogas, alcohol o violencia (no se reproduce la letra).
- Semanales con fecha: Later (Reels, se actualiza cada semana), DashSocial (canciones del mes en Reels), Metricool
  (TikTok, en español), que.es (España: sirve para formatos, no para lo local).
- Oficiales (las más fiables, se miran en la app): Instagram → panel profesional → audios en tendencia; TikTok
  Creative Center (canciones, hashtags y creadores por país).
- Ecuador: medios locales (El Universo, Expreso, GK, Vistazo, El Telégrafo); salen sobre todo memes políticos o
  de crisis, que no se usan. Lo mejor para lo local: el feed del equipo de redes.
