# Taxonomía de assets de JER — vocabulario controlado de la `ficha`

La ficha vive en `assets/<tema>/<slug>/meta.json` → `"ficha": {…}`. La escribe Claude **mirando el
recorte** (`vN/cutout.png`, o `original.jpg` si es textura). No se copia del prompt: el prompt dice cómo
se generó la imagen y la ficha dice **para qué sirve en una composición**.

Los campos con lista cerrada usan **solo** estos términos. Si de verdad falta uno, se agrega aquí primero.

```json
"ficha": {
  "nombre_es": "Canasta de mimbre con pan y fruta",
  "categoria": "comida",
  "significado": ["servicio", "provision", "familia"],
  "temporada": ["navidad"],
  "rol": ["protagonista"],
  "silueta": "horizontal",
  "anclaje": "base",
  "puede_salir_por": ["abajo", "derecha"],
  "tono_fondo": ["claro", "oscuro"],
  "sombra": "apoyo",
  "escala_real": "mediana",
  "color_dominante": ["mimbre", "naranja", "bordo"],
  "combina_con": ["navidad/rama-pino-pinas"],
  "usos": ["meta de canastas", "agradecimiento", "cena de familias"],
  "evitar": "No como adorno: es el símbolo de la campaña solidaria.",
  "calidad": 5,
  "notas_calidad": ""
}
```

## Campos cerrados

| Campo | Valores |
|---|---|
| `categoria` (uno) | `arbol` · `estrella` · `esfera` · `lazo-cinta` · `regalo` · `luz` · `comida` · `bebida` · `mesa` · `tejido` · `planta` · `naturaleza` · `simbolo-fe` · `hogar` · `papeleria` · `banda` · `textura` |
| `significado` (1–4) | `fe` · `adviento` · `nacimiento` · `luz` · `esperanza` · `paz` · `servicio` · `provision` · `familia` · `hogar` · `amor` · `comunidad` · `celebracion` · `gratitud` · `invitacion` · `palabra` · `santa-cena` · `crecimiento` · `generosidad` · `tradicion` · `calidez` |
| `temporada` | `navidad` · `adviento` · `todo-el-ano` · `pascua` · `aniversario` |
| `rol` (1–3) | `protagonista` (carga la pieza) · `apoyo` (acompaña al protagonista) · `colgante` (entra desde arriba) · `esquina` (asoma por un borde) · `linea` (cruza o subraya: cintas, guirnaldas) · `banda` (franja detrás del texto) · `fondo` (textura a sangre) |
| `silueta` | `vertical` · `horizontal` · `redonda` · `cuadrada` · `irregular` |
| `anclaje` | `base` (se apoya en una superficie) · `cuelga` (de un hilo que sale por arriba) · `flota` (sin apoyo: cintas, estrellas) · `plano` (vista cenital, «sobre la mesa») |
| `puede_salir_por` | `arriba` · `abajo` · `izquierda` · `derecha` — bordes por los que el objeto se puede cortar sin que se vea raro (un colgante sale por `arriba`; un árbol, por `abajo`). Vacío = va entero |
| `tono_fondo` | `claro` (papel crema, lino) · `oscuro` (terciopelo, fieltro) — dónde se lee bien |
| `sombra` | `apoyo` (contacto + sombra corta: está sobre algo) · `colgante` (sombra suave y lejana) · `flotante` (sombra difusa amplia) · `ninguna` (texturas, bandas, objetos que deben verse planos o luminosos, como luces) |
| `escala_real` | `chica` (galleta, llave, cascabel) · `mediana` (taza, canasta, esfera) · `grande` (árbol, corona). Sirve para que una galleta no aparezca más grande que un árbol en la misma escena |
| `color_dominante` | `bordo` · `oliva` · `crema` · `dorado` · `madera` · `mimbre` · `kraft` · `blanco` · `naranja` · `verde-natural` · `morado` · `laton` · `terracota` |
| `calidad` (1–5) | 5 = recorte limpio, material creíble · 3 = usable con cuidado (detalle en `notas_calidad`) · 1 = no usar (regenerar con `NUEVA=1`) |

## Campos libres

- `nombre_es`: corto y concreto, en español.
- `usos`: 2–4 piezas o temas donde funciona («meta de canastas», «culto de Nochebuena», «serie Familia»).
- `combina_con`: 1–3 slugs que forman buena pareja (mismo material o historia).
- `evitar`: el mal uso más probable, o un defecto a esconder («la base quedó cortada: que salga por abajo»).
- `notas_calidad`: halos, bordes duros, partes transparentes (vidrio), texto o marcas que se colaron.

## Reglas para escribirla

1. **Mirar el recorte**, no confiar en el slug ni en el prompt. Si el objeto salió distinto a lo pedido, la ficha describe lo que salió.
2. **`significado` es lo más importante.** Es lo que conecta el objeto con el mensaje: para un culto, una vela (`luz`, `fe`) le gana a un cascabel (`celebracion`).
3. **`sombra` según la física del objeto:** lo que cuelga no lleva sombra de apoyo, lo que brilla (luces, llama) no lleva sombra oscura y lo plano (cenital) lleva una sombra mínima.
4. **Una ficha por asset, no por versión.** Si una versión nueva cambia el objeto (otro color, otra forma), se anota en la versión (`versiones[].nota`). Si es otro objeto, es otro slug.
