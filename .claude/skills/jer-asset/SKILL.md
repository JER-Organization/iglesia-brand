---
name: jer-asset
description: Crea, versiona y ficha los ASSETS de la línea gráfica de JER Iglesia (`iglesia-brand/assets/`) — objetos táctiles recortados con alfa (terciopelo, lana tejida, papel, madera, fieltro) y texturas de fondo, generados con Nano Banana Pro con una receta fija y recortados en local con BiRefNet. Cada asset tiene versiones (`v1/`, `v2/`…, nunca se borra una) y una FICHA con vocabulario controlado (significado, rol, anclaje, sombra, tono de fondo, calidad) que es lo que usa `/jer-arte` para elegir objetos. Úsala cuando pidan un asset u objeto nuevo, una versión nueva de uno existente («la canasta sin la rama», «el árbol más oscuro»), un lote de assets, fichar assets sin ficha, revisar la calidad de la librería, o cuando `/jer-arte` necesite un objeto que no existe.
argument-hint: nuevo <tema>/<slug> "<descripción>" · version <tema>/<slug> "<cambio>" · lote <archivo.tsv> · fichar [<tema>/<slug>…] · revisar
allowed-tools: Bash, Read, Write, Edit, Agent
---

# jer-asset — la librería de objetos de JER

```
~/Repositorios/iglesia-brand/assets/
├── catalog.jsonl · CATALOG.md · catalogo.jpg     # GENERADOS por tools/asset_catalog.py
├── lotes/<AAAA-MM-DD>-<nombre>.tsv               # lotes generados (registro de qué se pidió)
└── <tema>/<slug>/                                # tema: navidad · general · texturas · <campaña>
    ├── meta.json                                 # versiones[], actual, tags, FICHA
    ├── v1/ original.jpg · original.prompt.txt · cutout.png   (los .jpg/.png en Drive; IDs en meta.json)
    └── v2/ …                                     # una versión nueva NO borra la anterior
```

En un `data.json` se usa como `"asset:navidad/canasta-mimbre"` (versión `actual`) o
`"asset:navidad/canasta-mimbre@1"` (una versión concreta). `render.py` lo resuelve y, si el objeto no
declara `sombra`, toma la de la ficha.

## Las trampas, primero

| Trampa | Qué pasa | Qué hacer |
|---|---|---|
| **Dos recortes a la vez** | BiRefNet llega a ~9,6 GB de RAM por proceso con imágenes grandes; 4 en paralelo mataron la sesión (exit 137) y corrompieron git | Generar en paralelo con `CUT=0` y recortar **un solo proceso** al final (`asset_batch.sh` ya lo hace). Antes de recortar: `pgrep -f cutout.py` vacío |
| **Cambiar la receta por asset** | Los objetos dejan de convivir (otra luz, otra cámara, otra paleta) | La receta vive en `tools/asset.sh` y no se toca por asset. Solo cambia la descripción del objeto |
| **Descripción en español o con texto** | El modelo pinta letras, logos o etiquetas | Descripción **en inglés**, de un objeto físico, sin palabras escritas sobre él |
| **Partes finas** (agujas de pino, pelusa, hilos, vidrio) | Quedan manchas grises o huecos en el recorte | Evitarlas en objetos protagonistas, o pedir la forma «compacta». El vidrio transparente casi siempre sale mal: preferir vidrio esmerilado u opaco |
| **Ficha copiada del prompt** | La ficha dice «tres cascabeles» y salieron dos | La ficha se escribe **mirando el recorte** |
| **Regenerar encima** | Se pierde un asset que ya funcionaba en artes publicados | Siempre `NUEVA=1` (crea `vN+1`). `ACTUAL=1` solo si la nueva es mejor; los artes viejos guardan su `@N` en el snapshot |
| **Commitear sin subir** | Otra máquina hace `drive.sh pull` y el asset no existe | Subir a Drive y registrar el ID antes del commit (`tools/drive.sh estado`) |
| **Paleta fuera de marca** | Un objeto azul o plateado rompe la línea | Colores de la receta: bordó, oliva, crema, dorado, madera, kraft. Otro color solo si la campaña lo pide |

## Generar

```bash
B=~/Repositorios/iglesia-brand
$B/tools/asset.sh navidad/<slug> "<objeto, en inglés>" [3:4|1:1|4:3|9:16] [frontal|cenital|textura] "tag1,tag2"
NUEVA=1 NOTA="sin la rama de pino" $B/tools/asset.sh navidad/canasta-mimbre "<descripción completa nueva>"
NUEVA=1 REF=1 ACTUAL=1 NOTA="más oscuro" $B/tools/asset.sh navidad/arbol-… "<desc>"   # parte de la versión actual
$B/tools/asset_batch.sh $B/assets/lotes/<AAAA-MM-DD>-<nombre>.tsv     # slug<TAB>desc<TAB>aspect<TAB>vista<TAB>tags
```

- `vista`: `frontal` (lo normal: objeto de frente, 3/4 a la altura del ojo) · `cenital` (sobre la mesa,
  visto desde arriba; no se mezcla con frontales en una escena) · `textura` (fondo a sangre, sin recorte).
- Cuesta ≈ US$ 0,13 por imagen. Un lote de 30 ≈ US$ 4. Decir el costo antes de lanzar un lote grande.
- `NUEVA=1` sobre un slug que no existe = asset nuevo; sin `NUEVA=1` un slug existente se salta.

## Fichar (siempre, al terminar cualquier generación)

**Un asset sin ficha no existe para `/jer-arte`.** Por cada asset nuevo o versión que cambia el objeto:

1. Mirar `vN/cutout.png` (texturas: `original.jpg`) con Read. Para revisar bordes, componerlo sobre
   fondo oscuro y ampliado:
   `uv run -q --no-project --with pillow python -c "from PIL import Image; …"` (o la hoja de candidatos:
   `tools/asset_catalog.py --sheet <ids> --out <scratchpad>/x.jpg`).
2. Escribir `meta.json → "ficha"` con [`references/taxonomia.md`](references/taxonomia.md), editando el
   JSON con Python (no tocar `versiones`, `actual`, `tags`).
3. `calidad ≤ 3` → anotar el defecto en `notas_calidad` y proponer la versión nueva que lo arregla.
4. Regenerar el catálogo: `uv run -q --no-project --with pillow python tools/asset_catalog.py`
   (lo dice `CATALOG.md` al final: «Sin ficha (N)» tiene que quedar en 0).

5. **Subir a Drive** (los binarios no van a git): `tools/drive.sh pendientes` → por cada entrada,
   `create_file` del conector Google Drive con `title`=nombre, `parentId`=carpeta_id,
   `contentMimeType`=mime, `disableConversionToGoogleType: true`, `base64Content`=ref → `tools/drive.sh
   registrar <ruta> <id>`. Muchos archivos → subagentes en paralelo, agrupados por asset. Al final
   `tools/drive.sh estado` (todos con ID) y commit de los `meta.json`.

**Lotes de más de 12:** repartir el fichado en subagentes de ~12 assets, en paralelo. A cada uno: la
lista de slugs, la ruta de la taxonomía y el contexto de JER (abajo). El catálogo lo regenera el agente
principal al final.

## Diseñar un lote nuevo

Partir de lo que **falta**, no de lo que es lindo:

1. `CATALOG.md` → qué `significado` y qué `rol` están flojos (p. ej. pocos `colgante`, nada de `comunidad`).
2. Referencias: `iglesia-brand/refs/CATALOG.md` (`/jer-pinterest`), sobre todo las de objetos táctiles.
3. Variedad de **forma** (vertical, redonda, línea, plano cenital) y de **material** (terciopelo, lana,
   fieltro, papel rasgado, madera, mimbre, latón), no 10 árboles.
4. **Pantalla del culto** (`/jer-pantalla`): pide objetos que funcionen sobre fondo oscuro (`tono_fondo`
   incluye `oscuro`) y texturas oscuras **16:9 en 4K** (hoy `terciopelo-bordo` es vertical y se amplía).
5. Escribir el TSV en `assets/lotes/` (queda como registro) y lanzarlo en segundo plano.

**Contexto de JER** (para descripciones y fichas): iglesia cristiana en Ecuador (Navidad sin nieve),
lema «Mi casa, mi familia», público jóvenes y familias. Nada de Papá Noel ni su iconografía (renos,
trineo, gorro rojo). Prioridad a objetos con sentido: pesebre, estrella de Belén, vela, pan, canasta,
mesa compartida, casa, llave, Biblia, cruz de madera.
