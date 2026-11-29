# Ficha de una foto real de JER — vocabulario controlado

La ficha vive en `fotos/<evento>/<slug>/meta.json` → `"ficha": {…}`. La escribe Claude **mirando la foto**
(`vN/foto.jpg`, y `recorte-control.jpg` si hay recorte), nunca copiándola del nombre del archivo ni del
mensaje del equipo. Se guarda SIEMPRE con `tools/foto.sh ficha <evento>/<slug> '<json>'`, que fusiona con
lo que ya hay y **valida** este vocabulario y las reglas duras: si algo no cumple, no se guarda.

El vocabulario vive también en `VOCAB` de `tools/foto.py`. Para agregar un término: aquí y allá, a la vez.

```json
"ficha": {
  "evento": "2026-12-06-culto-lanzamiento",
  "origen": "real",
  "momento": ["alabanza", "jovenes"],
  "personas": [],
  "consentimiento": "si",
  "consentimiento_por": "persona",
  "consentimiento_nota": "Autorización firmada del ministerio de jóvenes, 2026-12-06 (formulario de imagen). Lo confirmó Ana P.",
  "menores": false,
  "uso_permitido": ["redes", "pantalla"],
  "encuadre": "general",
  "sujeto": {"x": 20, "y": 10, "w": 60, "h": 55},
  "orientacion": "vertical",
  "luz": "escenario",
  "zona_libre": ["abajo"],
  "puede_salir_por": [],
  "calidad": 4,
  "notas_calidad": "Leve trepidación en las manos de atrás; las caras del frente nítidas.",
  "sirve_para": ["domingo", "invitacion", "pantalla"]
}
```

## Campos

| Campo | Valores | Nota |
|---|---|---|
| `evento` | `AAAA-MM-DD-<slug>` | Lo pone la herramienta (carpeta) |
| `origen` | `real` · `ia` | `ia` = prueba: nunca `consentimiento: si`, solo `uso_permitido: [interno]` |
| `momento` (1–3, lista) | `alabanza` · `predica` · `oracion` · `mesa` · `servicio` · `retrato` · `grupo` · `ninos` · `jovenes` · `familia` · `bautizo` · `santa-cena` · `bienvenida` · `celebracion` · `ensayo` · `detalle` | Qué está pasando, no quién sale |
| `personas` (lista) | nombres **solo si la iglesia los dio por escrito**; si no, `[]` | Nunca inventar ni deducir un nombre de la cara, del rol («el pastor») o del archivo |
| `consentimiento` | `si` · `pendiente` · `no` | `si` = alguien de la iglesia confirmó que las personas reconocibles aceptan que se publique |
| `consentimiento_por` | `persona` · `representante` · `ninguno` | `representante` = madre, padre o tutor (obligatorio si hay menores) |
| `consentimiento_nota` | texto | Quién lo confirmó, cuándo y cómo (formulario, mensaje). Obligatorio con `si` |
| `menores` | `true` · `false` | ¿Sale algún menor de edad **reconocible**? En la duda, `true` |
| `uso_permitido` (lista) | `redes` · `pantalla` · `interno` | Lo que autorizó la persona. Sin `si`, solo `[interno]` |
| `encuadre` | `retrato` (cara y hombros) · `medio` (cintura arriba) · `general` (escena, grupo, salón) · `detalle` (manos, objetos, sin caras) | |
| `sujeto` | `{x, y, w, h}` en % de la foto | Caja del sujeto principal (las caras, si las hay). Con ella `foto.sh encuadre` calcula el `--pos` de cada formato |
| `orientacion` | `vertical` · `horizontal` · `cuadrada` | La pone `elegir` |
| `luz` | `natural-calida` · `natural-fria` · `interior-calida` · `interior-mixta` · `escenario` · `contraluz` · `flash` · `baja` | |
| `zona_libre` (lista) | `arriba` · `abajo` · `izquierda` · `derecha` · `ninguna` | Dónde hay calma para texto (pared lisa, fondo oscuro) |
| `puede_salir_por` (lista) | `arriba` · `abajo` · `izquierda` · `derecha` | Solo con recorte: los bordes donde la persona queda cortada por el encuadre (`recortar` los detecta: `recorte_corta` en la versión). Esos bordes salen del lienzo en el arte |
| `calidad` | 1–5 | 5 = nítida, bien expuesta, momento claro · 3 = usable con cuidado (decir por qué) · 1 = no usar |
| `notas_calidad` | texto | Lo que mide la ingesta (borrosa, oscura), lo que se ve (ojos cerrados, alguien de espaldas tapando) y lo que hay que esconder |
| `sirve_para` (lista) | `lanzamiento` · `anuncio` · `meta` · `historia` · `agradecimiento` · `recordatorio` · `cuenta-regresiva` · `invitacion` · `cierre` · `predica` · `domingo` · `testimonio` · `pantalla` · `bienvenida` | Piezas del plan (`pieza` de `/jer-plan`) + `domingo` (recap), `testimonio`, `pantalla` |

## Reglas duras (las aplica `foto.sh ficha`; `render.py` se niega sin `consentimiento: si`)

1. **Sin `consentimiento: si` no se publica.** `pendiente` es el estado al elegir; pasa a `si` solo cuando
   alguien de la iglesia lo confirma y se anota en `consentimiento_nota`. No lo decide Claude.
2. **Menores ⇒ consentimiento del representante** (`consentimiento_por: representante`). Sin eso, la foto
   no se publica aunque «sea del culto de niños y todos lo saben».
3. **Fotos de IA (`origen: ia`) nunca se publican**: `consentimiento: no`, `uso_permitido: [interno]`,
   `consentimiento_nota: "generada con IA: solo prueba"`.
4. **`uso_permitido` manda sobre `sirve_para`**: una foto con `[pantalla]` no va a redes aunque sirva para un anuncio.
5. **No inventar nombres.** `personas: []` es la respuesta correcta casi siempre.

## Cómo escribirla

1. Mirar `vN/foto.jpg` (Read) y, si hay, `vN/recorte-control.jpg`. Para estimar `sujeto`, mirar la foto
   con una grilla: `uv run -q --no-project --with pillow python -c "…"` dibujando líneas cada 10 %, o
   partir de la caja que da `recorte_corta`/`size_recorte`.
2. `calidad` y `notas_calidad`: lo que ves, más las medidas de la ingesta (`versiones[].medidas`).
3. `consentimiento`, `menores`, `personas`, `uso_permitido`: **de lo que dijo la iglesia**, no de la foto.
   Si nadie lo dijo: `pendiente`, `[]`, y `menores` según lo que se ve (en la duda, `true`).
