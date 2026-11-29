# Checklist de la identidad de una serie

Todo tiene que ser «sí» antes de entregar. Mirar la lámina (`muestra.jpg`), cada `story_*.png` y cada
`miniatura_320.png` con Read; `muestra.py` tiene que terminar sin ⚠.

## Marca madre intacta (BRAND §2)
- [ ] Logo JER: el de `brand/logo`, un color (`--c-sobre-fondo`), ≥ 13u, sin nada encima, con aire.
- [ ] Tipografía de estructura Archivo en chip, datos y etiquetas. Tipo 2: no redefine `font.display` ni `font.text`; su fuente nueva tiene clave propia (`acento`).
- [ ] Un solo motivo a 9° por pieza (el chip cuenta); `--t-angulo` no se cambia.
- [ ] Zonas seguras de `lib/base.css` sin tocar; todo lo legible dentro de `.safe`.
- [ ] La plantilla usa solo roles (`--c-fondo`, `--c-claro`, `--c-sobre-fondo`, `--c-acento`…) y `--u`; ningún hex ni nombre de color.
- [ ] Máximo 2 familias tipográficas por pieza (la script/serif de acento cuenta como una).

## Reconocible y distinta
- [ ] Tres portadas seguidas con títulos distintos se reconocen como la misma serie sin leerlas.
- [ ] Se distingue de las series existentes (`series/README.md`) en al menos dos rasgos de estructura.
- [ ] Funciona con todas las capas probadas (tipo 1: campaña vigente **y** marca madre).

## Lectura
- [ ] Ningún `DESBORDA` en ningún caso (normal y largo) ni capa.
- [ ] Móvil (390 px): todo texto ≥ 9 px; el título se entiende en 1 segundo.
- [ ] Miniatura (320 px): título legible, chip legible; todo lo legible ≥ 5u en `screen`.
- [ ] Story: `zonaSegura` vacío; título dentro del recorte 3:4 del perfil (240 px arriba y abajo).
- [ ] Contraste: texto claro sobre fondo oscuro de la capa (o al revés), nunca sobre una zona con detalle.
- [ ] `tapado` vacío o revisado: el objeto no toca logo, fecha ni predicador.

## Honestidad
- [ ] Texto de muestra marcado (`[Nombre del pastor]`, `Domingo [fecha]`, `$nota` en el JSON, rótulo en la lámina).
- [ ] Colores nuevos marcados como no aprobados en `$status` y en `SERIE.md` (la paleta anual está POR APROBAR).
- [ ] Objetos faltantes listados, no generados sin permiso.
- [ ] `SERIE.md` completo y fila en `series/README.md`.
