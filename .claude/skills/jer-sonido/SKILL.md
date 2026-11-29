---
name: jer-sonido
description: Administra la LIBRERÍA DE SONIDOS de JER Iglesia (`iglesia-brand/sonidos/`), que es para los videos lo que `assets/` es para los artes. Contiene camas musicales instrumentales, ambientes en loop sin costura (chimenea, lluvia, mesa familiar, establo), efectos táctiles (tela, papel, página de la Biblia, cerillo, pluma) y de redes (subida, impacto, pop, risas, ta-da), y la firma sonora de JER. Genera con ElevenLabs (música y efectos), normaliza a niveles fijos, mide BPM y costura, versiona sin borrar (`v1`, `v2`…), escribe la FICHA con vocabulario controlado (ánimo, uso, temporada, energía, volumen bajo la voz) y regenera el catálogo y la página para escuchar. Úsala cuando pidan música, sonidos, efectos, ambientes o la firma sonora para un video de JER; cuando pidan elegir un sonido («algo de motivación para presentar el video», «un sonido divertido»); rehacer o agregar uno; escuchar o calificar la librería; o cuando `/jer-clips`, `/jer-edicion` o `/jer-pantalla` necesiten un sonido que no existe.
argument-hint: [buscar <uso|ánimo>] · [generar <lote>] · [nuevo "<qué sonido>"] · [rehacer <tipo/slug> "<qué cambiar>"]
allowed-tools: Bash, Read, Write, Edit
---

# jer-sonido — la librería de sonidos

```
pedido («algo divertido», «la cama de Navidad») ──► buscar en el catálogo ──► existe → sonido:<tipo>/<slug>
                                                          │ no existe
                                                          ▼
                    lote JSON (prompt + ficha) ──► tools/sonido.sh generar ──► sonidos/<tipo>/<slug>/vN/
                                                          ▼
                    CATALOG.md · catalog.jsonl · escuchar.html ──► /jer-clips y kits (eligen) → /jer-short (monta) · /jer-pantalla
```

Repo: `~/Repositorios/iglesia-brand`. Motor: `tools/sonido.sh` (`tools/sonido.py`). Qué necesitamos y por
qué, la dirección sonora y lo que falta: **`sonidos/README.md`, que se lee primero.**
Clave: `secret run -e ELEVENLABS_API_KEY=eva/elevenlabs/api-key -- …` (es la cuenta Creator de EVA; nunca
ver ni escribir la key).

## Las trampas, primero

| Trampa | Qué pasa | Qué hacer |
|---|---|---|
| **Generar sin buscar** | La librería se llena de duplicados («whoosh», «whoosh-2», «whoosh-suave-b») | `tools/sonido.sh buscar --uso <u>` o `--animo <a>` primero. Si algo se parece, se usa o se rehace como `vN+1` |
| **Dar por bueno lo que no se escuchó** | Los números (LUFS, BPM, costura) salen bien y la música es cursi o trae un instrumento raro | Claude no oye. Entregar `escuchar.html` y pedir que el equipo ponga la `calidad` en la ficha. Nada con `calidad` null va a un kit sin avisarlo |
| **Voces en la música** | Una cama con coro o tarareo choca con la voz del predicador | Los prompts de música llevan «No vocals» y el motor pide `force_instrumental`. Si aun así se cuela una voz: versión nueva |
| **Cascabeles navideños** | «Christmas music» trae cascabeles de trineo: es iconografía de Papá Noel (BRAND, regla 9) | Escribir siempre «no sleigh bells, no jingle bells» en el prompt de Navidad |
| **Loop con salto** | Un ambiente de 25 s que se repite en un short de 50 s y se oye el corte | Los ambientes se generan con `loop: true` y se guardan en WAV (el MP3 agrega silencio al repetir). `costura_db` > 3 → rehacer. `/jer-short` los repite solo |
| **Volúmenes a ojo** | Cada video con la música a otro nivel | Los niveles al guardar son fijos: música −16 LUFS, ambiente −24, efectos con pico a −3 dBFS. El `volumen` de la ficha es el que lleva bajo la voz. Ver «niveles» |
| **Firma por todos lados** | El logo sonoro en medio del video pierde valor | La firma va una sola vez, en el cierre con el logo. `/jer-short` la pone sola |
| **Borrar** | Se pierde una versión que el equipo prefería | Nunca se borra (CLAUDE.md, regla 5). Volver atrás: `tools/sonido.sh vigente <id> <N>` |

## Flujo

`S=tools/sonido.sh` · `K="secret run -e ELEVENLABS_API_KEY=eva/elevenlabs/api-key --"`

1. **Buscar:** `$S buscar [--tipo musica|ambiente|sfx|firma] [--uso …] [--animo …] [--temporada …]`. Si
   existe, la respuesta es su id: `sonido:musica/pulso-moderno`.
2. **Si no existe, escribir un lote** en `sonidos/lotes/<AAAA-MM-DD>-<tema>.json` con el formato de abajo
   (uno o muchos sonidos). Prompt en inglés y concreto: instrumentos, tempo, ánimo, para qué es, «leaving
   space for a spoken voice» en las camas, y lo que NO debe tener.
3. **Generar:** `$K $S generar sonidos/lotes/<lote>.json [ids]`. Solo genera lo que falta. Antes, decir el
   costo: efectos y ambientes ≈ 11 créditos/s; música ≈ 15 créditos/s (≈ 900/min). `$K $S creditos` muestra
   lo que queda.
4. **Leer la salida:** LUFS y pico, `costura` en los loops (≤ 3 dB), BPM en la música. Mirar `vN/onda.png`:
   un silencio largo en medio o un final cortado se ven ahí.
5. **Entregar** `sonidos/escuchar.html` (se abre en el navegador; filtros por tipo, uso y ánimo) y pedir la
   calificación. Con la `calidad` puesta en la ficha (`meta.json`), correr `$S catalogo`.
6. **Rehacer:** cambiar el prompt en el lote y `$K $S generar <lote> <tipo/slug> --nueva` → `vN+1` vigente.
7. **Drive:** el audio no va a git. `tools/drive.sh pendientes` lista lo que falta subir a «JER/Sonidos/<tipo>/» (dentro de la raíz privada JER/; solo se comparte la subcarpeta)
   (conector de Google Drive) y `tools/drive.sh registrar <ruta> <fileId>` anota el ID. En otra máquina,
   `tools/drive.sh pull`.

## Lote

```json
{ "sonidos": [
  { "tipo": "musica", "slug": "esperanza-piano", "dur": 90,
    "prompt": "Instrumental modern worship ambient: gentle felt piano … leaving lots of space for a spoken voice. No vocals, no drums.",
    "ficha": { "nombre_es": "Piano de esperanza", "animo": ["esperanza", "reflexion"], "uso": ["cama-predica"],
               "temporada": ["todo-el-ano"], "energia": 2, "bajo_voz": true, "volumen": 0.12,
               "evitar": "…", "calidad": null } },
  { "tipo": "ambiente", "slug": "chimenea", "dur": 25, "loop": true, "prompt": "…", "ficha": { … } },
  { "tipo": "sfx", "slug": "pasa-pagina", "dur": 1.0, "influencia": 0.7, "prompt": "…", "ficha": { … } }
]}
```

- `tipo`: `musica` (10–600 s; camas de 60–120 s) · `ambiente` (≤ 30 s, `loop: true`) · `sfx` (≤ 30 s) · `firma` (2–4 s).
- `influencia` (efectos, 0–1): cuánto se ciñe al prompt. 0,7 para algo concreto (página, cerillo), 0,5 para algo abierto (destello).
- Vocabulario de la ficha (el motor rechaza otros valores; para agregar uno, editar `VOCAB` en `tools/sonido.py`):
  - `animo`: esperanza, reflexion, intimo, celebracion, alegria, divertido, energia, epico, solemne, tierno, calido, misterio, paz, urgencia
  - `uso`: intro, gancho, cama-predica, cama-testimonio, cama-anuncio, cama-evento, oracion, transicion, titulo, revelacion, cierre, humor, cuenta-regresiva, recap, ambiente-escena, pantalla, texto, boton, foto, navidad
  - `temporada`: todo-el-ano, navidad, semana-santa, aniversario, verano, jovenes, ninos
- `energia` 1–5 · `bajo_voz`: si sirve debajo de una voz · `volumen`: el que lleva en un video con voz (0–1).

## Cómo se usa en los videos

Los sonidos los **elige** el director (`/jer-clips`, en `cortes.json`) o el kit (`/jer-edicion`); `/jer-short`
solo los monta. Ninguna de las tres genera audio: lo que falta se pide aquí.


- **Kits** (`shorts/_kit/kits.json → audio`): `cama`, `transicion` y `firma` por kit, como ids de la librería.
  Cambiar el sonido de un kit es cambiar un id ahí.
- **Por short** (`cortes.json`): `"musica": "musica/intimo-guitarra"` (o `null` para ir sin cama), `"musica_vol"`,
  `"ambiente": "ambiente/chimenea"`, `"firma"`, y efectos sueltos en tiempo del short:
  `"sonidos": [{"t": 0.2, "id": "sfx/subida-luz"}, {"t": 2.9, "id": "sfx/impacto-suave", "vol": 0.4}]`.
- `armar --musica <id>` cambia la cama sin tocar `cortes.json`.

## Niveles

| Tipo | Al guardar | En el video (bajo la voz) |
|---|---|---|
| música | −16 LUFS (limitador a −2 dB si hace falta) | `volumen` 0,10–0,15 ≈ 14–18 dB debajo de la voz |
| ambiente | −24 LUFS | 0,25–0,35 |
| sfx y firma | pico −3 dBFS, silencio inicial recortado (el ataque cae en el cuadro exacto) | 0,25–0,5 |

Al final, `tools/video.sh render` lleva toda la mezcla a −14 LUFS.

## Referencias

- `iglesia-brand/sonidos/README.md` (qué necesitamos y por qué) · `CATALOG.md` · `escuchar.html`.
- `/jer-clips` (elige) · `/jer-edicion` (kits) · `/jer-short` (monta) · `/eva-voz` (el mismo proveedor; voz en off, pero nunca con la voz de EVA en JER).
- API: ElevenLabs `/v1/sound-generation` (`eleven_text_to_sound_v2`, `loop`) y `/v1/music` (`force_instrumental`).
