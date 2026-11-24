#!/usr/bin/env python3
"""Motor de PUBLICACIÓN de JER: del arte aprobado al post publicado. Lo usa la skill jer-publicar.

Aquí NO se publica nada: no hay API de Meta. El script prepara (revisión, paquete, guía) y registra
(estado, fecha y enlace del post) lo que el equipo de redes publicó a mano.

    tools/publicar.sh pendientes [<campaña>] [--hoy | --semana [S2] | --desde AAAA-MM-DD --hasta AAAA-MM-DD]
    tools/publicar.sh revisar    <campaña>/<id>
    tools/publicar.sh fijar      <campaña>/<id> [--caption "…"] [--alt "…"] [--cta "…"]
    tools/publicar.sh paquete    <campaña> [--semana [S2] | --desde … --hasta … | --ids a,b] [--solo-listos]
    tools/publicar.sh marcar     <campaña>/<id> publicado [--canal instagram --url <url>] [--fecha "AAAA-MM-DD HH:MM"]
    tools/publicar.sh marcar     <campaña>/<id> aprobado | cambios --nota "…"
    tools/publicar.sh sincronizar <campaña> --desde-hoja <archivo> [--aplicar]
    tools/publicar.sh hoja       <campaña> [--contra <archivo>]

Opciones comunes: --plan <ruta.csv> (o JER_PLAN=<ruta>) trabaja sobre otra copia del plan; JER_HOY=AAAA-MM-DD
fija «hoy» (pruebas).

<archivo> de la hoja = lo que devuelve `get_values` del conector Google Sheets (rango «<campaña>!A1:Z»),
o `read_file_content` del conector Google Drive (formato viejo, solo una muestra), guardado tal cual
(el JSON {fileContent, title, viewUrl} o solo el texto de fileContent). Formato en parse_hoja().

Salidas (gitignored, se regeneran): publicar/<campaña>/<fecha>/<id>/ · publicar/<campaña>/guia-<desde>.md ·
publicar/<campaña>/hoja.csv
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arte  # noqa: E402  (no se modifica: se importan sus funciones)
from arte import COLS, ROOT, drive_cache, manifest, now  # noqa: E402

OUT = ROOT / "publicar"

# Quién es dueño de cada columna en la hoja central (ver SKILL.md, «Hoja de cálculo central»).
EQUIPO = ["estado", "publicado_el", "url_post", "notas"]
ESTADOS_EQUIPO = {"aprobado", "publicado", "cambios"}     # el equipo solo puede LLEVAR el estado a estos
IGNORAR = {"actualizado"}                                  # marca de tiempo: la hoja la reformatea
# Orden de la hoja exportada: primero lo que el equipo mira y marca; luego el resto, en el orden de COLS.
ORDEN_HOJA = ["id", "fecha", "dia", "estado", "publicado_el", "url_post", "notas", "canales", "titulo_arte",
              "url_arte", "caption", "cta", "alt"]
ORDEN_HOJA += [c for c in COLS if c not in ORDEN_HOJA]

# Horas SUGERIDAS (no son datos de la iglesia): ajustar con las estadísticas de Instagram cuando haya.
HORAS = {"lunes": "19:00", "martes": "19:00", "miércoles": "19:00", "jueves": "19:00", "viernes": "18:00",
         "sábado": "10:00", "domingo": "07:30"}
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]

IG_CAPTION_MAX = 2200
PRIMERA_LINEA = 125          # lo que Instagram muestra antes del «… más»
HASHTAGS_REC, HASHTAGS_MAX = 5, 30
ALT_REC = 250
WA_MAX_BYTES = 1_000_000

PROHIBIDO = re.compile(r"pap[aá]\s*noel|santa\s*claus|san\s*nicol[aá]s|ho[\s,.!-]*ho[\s,.!-]*ho|trineo|\brenos?\b",
                       re.IGNORECASE)
LIBROS = ("Génesis|Éxodo|Levítico|Números|Deuteronomio|Josué|Jueces|Rut|Samuel|Reyes|Crónicas|Nehemías|Ester|Job|"
          "Salmos?|Proverbios|Eclesiastés|Cantares|Isaías|Jeremías|Lamentaciones|Ezequiel|Daniel|Oseas|Joel|Amós|"
          "Miqueas|Sofonías|Malaquías|Mateo|Marcos|Lucas|Juan|Hechos|Romanos|Corintios|Gálatas|Efesios|Filipenses|"
          "Colosenses|Tesalonicenses|Timoteo|Tito|Filemón|Hebreos|Santiago|Pedro|Judas|Apocalipsis")
CITA = re.compile(rf"\b(?:[1-3]\s?)?(?:{LIBROS})\s+\d{{1,3}}\s*:\s*\d{{1,3}}", re.IGNORECASE)
POR_CONFIRMAR = "[POR CONFIRMAR"


# ── Utilidades ───────────────────────────────────────────────────────────────────────────────────
def hoy() -> dt.date:
    return dt.date.fromisoformat(os.environ["JER_HOY"]) if os.environ.get("JER_HOY") else dt.date.today()


def usar_plan(ruta: str | None) -> None:
    """--plan / JER_PLAN: todas las lecturas y escrituras del plan van a esa copia (arte.plan_path)."""
    ruta = ruta or os.environ.get("JER_PLAN")
    if not ruta:
        return
    p = Path(ruta).expanduser().resolve()
    if not p.exists():
        sys.exit(f"[publicar] no existe el plan {p}")
    arte.plan_path = lambda camp: p
    print(f"[publicar] plan: {p}", file=sys.stderr)


def leer(camp: str) -> list[dict]:
    rows = arte.plan_read(camp)
    if not rows:
        sys.exit(f"[publicar] no hay plan para «{camp}» ({arte.plan_path(camp)})")
    return rows


def campanas() -> list[str]:
    return sorted(p.stem for p in (ROOT / "plan").glob("*.csv"))


def ref_split(ref: str) -> tuple[str, str]:
    camp, _, ident = ref.partition("/")
    if not ident:
        sys.exit("[publicar] uso: <campaña>/<id>")
    return camp, ident


def fila(rows: list[dict], ident: str) -> dict:
    r = next((r for r in rows if r["id"] == ident), None)
    if not r:
        sys.exit(f"[publicar] «{ident}» no está en el plan")
    return r


def lista(s: str) -> list[str]:
    return [x.strip() for x in (s or "").split(",") if x.strip()]


def por_canal(s: str) -> dict[str, str]:
    """«instagram: url · facebook: url» → {canal: url} (mismo formato que url_arte)."""
    out = {}
    for part in (s or "").split(" · "):
        k, sep, v = part.partition(":")
        if sep and k.strip() and " " not in k.strip():
            out[k.strip()] = v.strip()
    return out


def de_canal(d: dict[str, str]) -> str:
    return " · ".join(f"{k}: {v}" for k, v in d.items())


def norm_hora(s: str) -> str:
    """La hoja convierte «2026-11-23 00:00» en «2026-11-23 0:00»: se normaliza antes de comparar."""
    s = (s or "").strip()
    m = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})(?:[ T](\d{1,2}):(\d{2})(?::\d{2})?)?$", s)
    if m:
        y, mo, d, h, mi = m.groups()
        base = f"{y}-{int(mo):02d}-{int(d):02d}"
        return f"{base} {int(h):02d}:{mi}" if h is not None else base
    m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})(?: (\d{1,2}):(\d{2})(?::\d{2})?)?$", s)   # 6/12/2026 9:30 (día/mes)
    if m:
        d, mo, y, h, mi = m.groups()
        base = f"{y}-{int(mo):02d}-{int(d):02d}"
        return f"{base} {int(h):02d}:{mi}" if h is not None else base
    return s


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").replace("<br>", " ").replace("<br/>", " ")).strip()


def norm_txt(s: str) -> str:
    """Para comparar el texto de la imagen con el plan: minúsculas y espacios; las tildes SÍ cuentan."""
    return norm(s).lower()


def sin_tildes(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def fecha_larga(f: str) -> str:
    d = dt.date.fromisoformat(f)
    return f"{DIAS[d.weekday()]} {d.day} de {MESES[d.month - 1]}"


def vigente(camp: str, ident: str) -> dict | None:
    m = manifest(ROOT / "artes" / camp / ident)
    return next((v for v in m.get("versiones", []) if v["v"] == m.get("vigente")), None)


# ── Revisión de una fila ─────────────────────────────────────────────────────────────────────────
def revisar_fila(camp: str, r: dict) -> list[tuple[str, str]]:
    """[(nivel, mensaje)] con nivel ✓ / ⚠ / ✗. Un ✗ = no se publica."""
    res: list[tuple[str, str]] = []
    ok = lambda m: res.append(("✓", m))        # noqa: E731
    av = lambda m: res.append(("⚠", m))        # noqa: E731
    mal = lambda m: res.append(("✗", m))       # noqa: E731

    est = r["estado"]
    if est == "aprobado":
        ok("estado: aprobado")
    elif est == "publicado":
        av(f"ya está publicado ({r['publicado_el'] or 'sin fecha'})")
    elif est == "generado":
        av("estado: generado — falta que el equipo lo apruebe (en la hoja o `marcar … aprobado`)")
    elif est == "cambios":
        mal(f"estado: cambios — hay un pedido pendiente para /jer-arte: {r['notas'] or '(sin nota)'}")
    else:
        mal(f"estado: {est or 'vacío'} — todavía no hay arte")
    if r["fecha"] and r["fecha"] < hoy().isoformat() and est != "publicado":
        av(f"atrasado: tocaba el {fecha_larga(r['fecha'])}")

    # Datos sin confirmar
    pc = [c for c in ("titulo_arte", "texto_arte", "caption", "cta", "alt") if POR_CONFIRMAR in r[c]]
    if pc:
        mal(f"[POR CONFIRMAR] en: {', '.join(pc)} — no se publica con datos sin confirmar")

    # Caption
    cap = r["caption"].strip()
    if not cap:
        mal("caption vacío — redactarlo (voz de BRAND.md §1) y guardarlo con `fijar --caption`")
    else:
        if len(cap) > IG_CAPTION_MAX:
            mal(f"caption de {len(cap)} caracteres (Instagram corta en {IG_CAPTION_MAX})")
        else:
            ok(f"caption: {len(cap)} caracteres")
        l1 = cap.splitlines()[0]
        if len(l1) > PRIMERA_LINEA:
            av(f"primera línea de {len(l1)} caracteres: Instagram muestra ~{PRIMERA_LINEA} antes de «más». "
               "Que lo fuerte vaya primero (o un salto de línea antes)")
        else:
            ok(f"primera línea: {len(l1)} caracteres")
        tags = re.findall(r"#\w+", cap)
        if len(tags) > HASHTAGS_MAX:
            mal(f"{len(tags)} hashtags (Instagram admite {HASHTAGS_MAX})")
        elif len(tags) > HASHTAGS_REC:
            av(f"{len(tags)} hashtags (recomendado: hasta {HASHTAGS_REC})")
        else:
            ok(f"hashtags: {len(tags)}")
    texto_total = " ".join(r[c] for c in ("titulo_arte", "texto_arte", "caption", "alt"))
    if PROHIBIDO.search(texto_total):
        mal(f"iconografía prohibida (BRAND.md §9): «{PROHIBIDO.search(texto_total).group(0)}»")
    cita = CITA.search(texto_total)
    if cita:
        resto = norm(CITA.sub("", cap))
        if cap and len(resto) < 60:
            mal(f"versículo suelto ({cita.group(0)}): el caption es casi solo la cita (BRAND.md §1 y §9)")
        else:
            av(f"cita bíblica ({cita.group(0)}): confirmar que va dentro de una pieza con propósito")

    # CTA
    cta = r["cta"].strip()
    if not cta:
        mal("sin CTA")
    elif cap and sin_tildes(cta.lower()).rstrip(".!") not in sin_tildes(cap.lower()):
        av(f"el CTA «{cta}» no aparece en el caption")
    else:
        ok(f"CTA: {cta}")

    # Alt (solo cuando hay arte que describir)
    alt = r["alt"].strip()
    if est in ("idea", "brief", "") and not alt:
        pass
    elif not alt:
        mal("sin alt — mirar el PNG vigente y redactarlo (qué se ve + el texto de la imagen), `fijar --alt`")
    elif len(alt) > ALT_REC:
        av(f"alt de {len(alt)} caracteres (mejor ≤ {ALT_REC}: 1–2 frases)")
    else:
        ok(f"alt: {len(alt)} caracteres")

    # Invitación a «este domingo» publicada el mismo domingo
    if r["dia"] == "domingo" and r["pieza"] in ("invitacion", "anuncio") and "este domingo" in r["texto_arte"].lower():
        av("invita a «este domingo» y se publica el mismo domingo: considerar adelantarla (con /jer-plan; el id no cambia)")

    if r["pieza"] == "short":
        revisar_short(r, ok, av, mal)
        return res

    # Arte vigente, formatos, Drive y texto de la imagen
    v = vigente(camp, r["id"])
    fmts = lista(r["formatos"])
    if not v:
        if est not in ("idea", "brief", ""):
            mal("sin versión vigente en artes/ (manifest)")
        return res
    if r["version"] and r["version"] != f"v{v['v']}":
        av(f"el plan dice {r['version']} y la vigente es v{v['v']}")
    for f in fmts:
        if f not in v["archivos"]:
            mal(f"{f}: la v{v['v']} no tiene este formato")
            continue
        q = v.get("qa", {}).get(f, "")
        if q and not (q == "OK" or q.startswith("AVISO")):
            mal(f"{f}: QA del render = {q}")
        url = v.get("drive", {}).get(f)
        if not url:
            mal(f"{f}: sin enlace de Drive (subirlo con /jer-arte)")
        elif not (ROOT / v["archivos"][f]).exists():
            av(f"{f}: en Drive pero no en esta máquina (`tools/drive.sh pull` antes de `paquete`)")
        else:
            ok(f"{f}: v{v['v']} en Drive")
    canales = lista(r["canales"])
    if "pantalla" in canales and "screen" not in fmts:
        av("va a pantalla sin formato screen")
    if {"instagram", "facebook"} & set(canales) and not {"feed", "square", "story"} & set(fmts):
        av("va a Instagram/Facebook sin feed, square ni story")

    plan_frag = [norm_txt(x) for x in [r["titulo_arte"], *r["texto_arte"].split(" · ")] if norm(x)]
    plan_todo = norm_txt(" ".join([r["titulo_arte"], r["texto_arte"]]))
    vdir = ROOT / "artes" / camp / r["id"] / f"v{v['v']}"
    qa = json.loads((vdir / "qa.json").read_text()) if (vdir / "qa.json").exists() else {}
    for f in fmts:
        textos = qa.get(f, {}).get("textos", [])
        if not textos or "texto" not in textos[0]:
            av(f"{f}: el qa.json no trae los textos; no se puede comparar con el plan")
            continue
        img = norm_txt(" ".join(t["texto"] for t in textos))
        falta = [x for x in plan_frag if x not in img]
        sobra = [t["texto"] for t in textos if norm_txt(t["texto"]) not in plan_todo]
        if falta or sobra:
            mal(f"{f}: el texto de la imagen no coincide con el plan"
                + (f" — falta en la imagen: {falta}" if falta else "")
                + (f" — en la imagen y no en el plan: {sobra}" if sobra else ""))
        else:
            ok(f"{f}: el texto de la imagen coincide con titulo_arte/texto_arte")
    return res


SIN_RIESGO = {"predicador", "pastor", "pastores", "alabanza"}   # equipo en el escenario: consentimiento institucional


def duracion(mp4):
    """Segundos del video con ffprobe (None si no se puede medir)."""
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                              str(mp4)], capture_output=True, text=True, timeout=30).stdout.strip()
        return float(out)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


def canal_fuera_short(c):
    """La pantalla del culto no proyecta shorts (va por /jer-pantalla)."""
    return c == "pantalla"


def revisar_short(r: dict, ok, av, mal) -> None:
    """Fila pieza=short: MP4 de /jer-short, portada de /jer-arte y consentimiento de cortes.json (/jer-clips)."""
    sid = r["id"]
    mp4 = ROOT / "shorts" / sid / "renders" / f"{sid}.mp4"
    ok(f"video: {mp4.relative_to(ROOT)}") if mp4.exists() else mal(f"falta el video {mp4.relative_to(ROOT)} (/jer-short)")
    fuentes = [ROOT / "shorts" / "fuentes" / r["fuente"] / "cortes.json"] if r.get("fuente") else \
        sorted((ROOT / "shorts" / "fuentes").glob("*/cortes.json"))
    corte = None
    for f in fuentes:
        if f.exists():
            corte = next((x for x in json.loads(f.read_text()).get("shorts", []) if x.get("id") == sid), None)
            if corte:
                break
    if not corte:
        mal(f"no encuentro «{sid}» en ningún cortes.json (columna `fuente`: {r.get('fuente') or 'vacía'})")
        return
    personas = [p.lower() for p in corte.get("personas", [])]
    cons = corte.get("consentimiento") or {}   # sin objeto = todos «pendiente»
    if not isinstance(cons, dict):
        mal(f"consentimiento en formato viejo (texto) en cortes.json: tiene que ser un objeto "
            f"{{persona: si|no|pendiente|de_espaldas}} — el short no se publica")
    else:
        cons = {k.lower(): v for k, v in cons.items()}
        sin = [f"{p} ({cons.get(p, 'pendiente')})" for p in personas
               if p not in SIN_RIESGO and cons.get(p, "pendiente") not in ("si", "de_espaldas")]
        if sin:
            mal(f"personas sin consentimiento en cortes.json: {', '.join(sin)} — el short no se publica")
        else:
            ok("consentimiento: " + (", ".join(f"{p} {cons.get(p, 'equipo')}" for p in personas) or "nadie reconocible"))
    portada = list((ROOT / "artes").glob(f"*/{sid}/manifest.json"))
    if portada and json.loads(portada[0].read_text()).get("vigente"):
        ok("portada: vigente en /jer-arte")
    else:
        av("sin portada de /jer-arte (frame de shorts/<id>/portada/ → /jer-foto → /jer-arte)")


def imprimir(ref: str, res: list[tuple[str, str]]) -> None:
    print(f"\n{ref}")
    for nivel, m in res:
        print(f"  {nivel} {m}")
    n = {k: sum(1 for x, _ in res if x == k) for k in "✓⚠✗"}
    veredicto = "NO SE PUBLICA" if n["✗"] else ("listo, con avisos" if n["⚠"] else "LISTO")
    print(f"  → {veredicto}  ({n['✓']} ✓ · {n['⚠']} ⚠ · {n['✗']} ✗)")


def cmd_revisar(a) -> int:
    camp, ident = ref_split(a.ref)
    r = fila(leer(camp), ident)
    res = revisar_fila(camp, r)
    imprimir(a.ref, res)
    return 1 if any(x == "✗" for x, _ in res) else 0


def cmd_fijar(a) -> int:
    """Escribe el copy de publicación (caption / alt / cta) de una fila. Columnas de Claude."""
    camp, ident = ref_split(a.ref)
    rows = leer(camp)
    r = fila(rows, ident)
    kv = {k: v for k, v in (("caption", a.caption), ("alt", a.alt), ("cta", a.cta)) if v is not None}
    if not kv:
        sys.exit("[publicar] nada que fijar (--caption / --alt / --cta)")
    r.update(kv)
    r["actualizado"] = now()
    with arte.plan_lock(camp):
        arte.plan_write(camp, rows)
    print(f"[publicar] {a.ref}: {', '.join(kv)} guardado")
    return 0


# ── Selección por fechas ─────────────────────────────────────────────────────────────────────────
def rango(a) -> tuple[str | None, str | None, str | None]:
    """→ (desde, hasta, semana_del_plan). --semana sin valor = lunes a domingo de esta semana."""
    if getattr(a, "hoy", False):
        h = hoy().isoformat()
        return h, h, None
    if a.semana == "actual":
        lun = hoy() - dt.timedelta(days=hoy().weekday())
        return lun.isoformat(), (lun + dt.timedelta(days=6)).isoformat(), None
    if a.semana:
        return None, None, a.semana
    return a.desde, a.hasta, None


def en_rango(r: dict, desde, hasta, semana) -> bool:
    if semana and r["semana"] != semana:
        return False
    return (not desde or r["fecha"] >= desde) and (not hasta or r["fecha"] <= hasta)


def cmd_pendientes(a) -> int:
    desde, hasta, semana = rango(a)
    h = hoy().isoformat()
    for camp in ([a.camp] if a.camp else campanas()):
        rows = sorted(leer(camp), key=lambda r: (r["fecha"], r["id"]))
        atras = [r for r in rows if r["fecha"] < h and r["estado"] != "publicado"]
        sel = [r for r in rows if r["estado"] != "publicado" and r not in atras and en_rango(r, desde, hasta, semana)]
        parciales = [r for r in rows if r["estado"] == "publicado" and en_rango(r, desde, hasta, semana)
                     and set(lista(r["canales"])) - {"pantalla"} - set(por_canal(r["url_post"]))]
        etiqueta = f"semana {semana}" if semana else (f"{desde or '…'} → {hasta or '…'}" if desde or hasta else "todo")
        print(f"\n═══ {camp} · {etiqueta} · hoy {h} ═══")
        for titulo, grupo in (("ATRASADOS (la fecha ya pasó y no está publicado)", atras), ("POR PUBLICAR", sel)):
            if not grupo:
                continue
            print(f"\n{titulo}")
            for r in grupo:
                res = revisar_fila(camp, r)
                malos = [m for x, m in res if x == "✗"]
                listo = not malos and r["estado"] == "aprobado"
                sin_arte = r["estado"] in ("idea", "brief", "")
                marca = ("✓ listo" if listo else "✗ sin arte" if sin_arte else "✗ no listo" if malos
                         else "⚠ falta aprobar")
                print(f"  {r['fecha']} {r['dia'][:3]}  {r['id']:36s} {r['estado']:9s} {marca:16s} → {r['canales']}")
                if sin_arte:                       # el detalle es de /jer-plan y /jer-arte, no de publicar
                    pc = [m.split(":", 1)[1].split("—")[0].strip() for m in malos if m.startswith("[POR CONFIRMAR]")]
                    if pc:
                        print(f"        ✗ [POR CONFIRMAR] en {pc[0]}")
                    continue
                for m in malos[:4]:
                    print(f"        ✗ {m}")
                if len(malos) > 4:
                    print(f"        … y {len(malos) - 4} más (`revisar {camp}/{r['id']}`)")
        if parciales:
            print("\nPUBLICADOS CON CANALES SIN REGISTRAR (url_post)")
            for r in parciales:
                faltan = set(lista(r["canales"])) - {"pantalla"} - set(por_canal(r["url_post"]))
                print(f"  {r['fecha']}  {r['id']:36s} faltan: {', '.join(sorted(faltan))}")
        if not (atras or sel or parciales):
            print("  nada pendiente")
    return 0


# ── Paquete y guía ───────────────────────────────────────────────────────────────────────────────
def piezas(r: dict, v: dict) -> list[tuple[str, str, str]]:
    """[(nombre en el paquete, formato de origen, canal)] en el orden en que se suben."""
    canales, arch = lista(r["canales"]), v["archivos"]
    fmts = [f for f in lista(r["formatos"]) if f in arch]
    out, n = [], 1
    red = next((c for c in ("instagram", "facebook") if c in canales), None)
    if red:
        for f in ("feed", "square", "story"):
            if f in fmts:
                out.append((f"{n:02d}_{red}_{f}.png", f, red))
                n += 1
    if "whatsapp" in canales:
        src = next((f for f in ("story", "feed", "square") if f in fmts), None)
        if src:
            out.append(("whatsapp_estado.jpg", src, "whatsapp"))
    if "pantalla" in canales and "screen" in fmts:
        out.append(("pantalla.png", "screen", "pantalla"))
    return out


def jpg_liviano(src: Path, dst: Path) -> int:
    from PIL import Image
    im = Image.open(src).convert("RGB")
    for q in (90, 85, 80, 75, 70, 65, 60):
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=q, optimize=True, progressive=True)
        if buf.tell() <= WA_MAX_BYTES:
            break
    else:
        while buf.tell() > WA_MAX_BYTES:
            im = im.resize((int(im.width * .85), int(im.height * .85)), Image.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, "JPEG", quality=70, optimize=True)
    dst.write_bytes(buf.getvalue())
    return buf.tell()


NOMBRE_CANAL = {"instagram": "Instagram", "facebook": "Facebook", "whatsapp": "WhatsApp (estado)", "pantalla": "Pantalla del culto"}


def cmd_paquete(a) -> int:
    camp = a.camp
    rows = sorted(leer(camp), key=lambda r: (r["fecha"], r["id"]))
    if a.ids:
        want = lista(a.ids)
        sel = [r for r in rows if r["id"] in want]
        desde = min((r["fecha"] for r in sel), default=None)
    else:
        desde, hasta, semana = rango(a)
        if not (desde or hasta or semana):
            sys.exit("[publicar] paquete necesita --semana [S2], --desde/--hasta o --ids")
        sel = [r for r in rows if r["estado"] != "publicado" and en_rango(r, desde, hasta, semana)]
        desde = desde or min((r["fecha"] for r in sel), default=None)
    if not sel:
        sys.exit("[publicar] nada que empaquetar en ese rango")
    base = OUT / camp
    items = []
    for r in sel:
        v = vigente(camp, r["id"])
        res = revisar_fila(camp, r)
        malos = [m for x, m in res if x == "✗"]
        mp4 = ROOT / "shorts" / r["id"] / "renders" / f"{r['id']}.mp4"
        if r["pieza"] == "short" and mp4.exists() and not (a.solo_listos and (malos or r["estado"] != "aprobado")):
            d = base / r["fecha"] / r["id"]
            if d.exists():
                shutil.rmtree(d)
            d.mkdir(parents=True)
            shutil.copy(mp4, d / "01_reel.mp4")
            tam = (d / "01_reel.mp4").stat().st_size
            hechos = [("01_reel.mp4", "reel", "instagram", tam)]
            if "whatsapp" in lista(r["canales"]) and (duracion(mp4) or 99) <= 60:   # estado de WhatsApp: ≤ 60 s
                hechos.append(("01_reel.mp4", "reel", "whatsapp", tam))
            if v:                                  # portada de /jer-arte
                for f in ("story", "screen"):
                    if f in v["archivos"] and (ROOT / v["archivos"][f]).exists():
                        n = "02_portada_reel.png" if f == "story" else "03_miniatura_youtube.png"
                        shutil.copy(ROOT / v["archivos"][f], d / n)
                        hechos.append((n, f, "instagram" if f == "story" else "youtube", (d / n).stat().st_size))
            for campo, nombre in (("caption", "caption.txt"), ("alt", "alt.txt")):
                if r[campo].strip():
                    (d / nombre).write_text(r[campo].strip() + "\n")
            (d / "revision.txt").write_text("\n".join(f"{x} {m}" for x, m in res) + "\n")
            print(f"[publicar] {r['id']}: short → {d.relative_to(ROOT)}")
            items.append((r, v, hechos, res))
            continue
        if not v:
            print(f"[publicar] {r['id']}: sin arte vigente, queda fuera del paquete")
            items.append((r, None, [], res))
            continue
        if a.solo_listos and (malos or r["estado"] != "aprobado"):
            print(f"[publicar] {r['id']}: no está listo, queda fuera (--solo-listos)")
            continue
        d = base / r["fecha"] / r["id"]
        if d.exists():
            shutil.rmtree(d)                      # salida generada: se rehace entera
        d.mkdir(parents=True)
        hechos = []
        for nombre, f, canal in piezas(r, v):
            src = ROOT / v["archivos"][f]
            if not src.exists():
                print(f"[publicar] {r['id']}: falta {src.relative_to(ROOT)} en esta máquina (tools/drive.sh pull)")
                continue
            if nombre.endswith(".jpg"):
                size = jpg_liviano(src, d / nombre)
            else:
                shutil.copy(src, d / nombre)
                size = (d / nombre).stat().st_size
            hechos.append((nombre, f, canal, size))
        if r["caption"].strip():
            (d / "caption.txt").write_text(r["caption"].strip() + "\n")
        if r["alt"].strip():
            (d / "alt.txt").write_text(r["alt"].strip() + "\n")
        (d / "revision.txt").write_text("\n".join(f"{x} {m}" for x, m in res) + "\n")
        print(f"[publicar] {d.relative_to(ROOT)}/")
        for nombre, f, canal, size in hechos:
            print(f"        {nombre:28s} ← {f:6s} {size / 1024:7.0f} KB")
        if malos:
            print(f"        ✗ NO LISTO: {len(malos)} problema(s) — ver revision.txt")
        items.append((r, v, hechos, res))
    guia = base / f"guia-{desde}.md"
    guia.write_text(guia_md(camp, desde, items))
    sha = hashlib.sha256(guia.read_bytes()).hexdigest()
    carpeta = "JER/Plan/Guías de publicación"
    print(f"[publicar] guía → {guia.relative_to(ROOT)}")
    print(json.dumps({"guia": str(guia), "sha256": sha, "base64Content": f"sha256:{sha}:{guia}",
                      "titulo": f"JER · Guía de publicación · {camp} · semana del {desde}",
                      "contentMimeType": "text/markdown", "carpeta": carpeta,
                      "carpeta_id": drive_cache()["carpetas"].get(carpeta)}, ensure_ascii=False, indent=2))
    return 0


def guia_md(camp: str, desde: str, items: list) -> str:
    L = [f"# Guía de publicación · {camp} · semana del {fecha_larga(desde)}", "",
         f"Generada el {now()} por `/jer-publicar paquete`. **Documento interno** (estados, notas, datos por confirmar):",
         "no se comparte fuera del equipo de redes.", "",
         "**Cómo se usa:** cada día, sube las imágenes en el orden indicado, pega el caption tal cual y pon el texto",
         "alternativo (en Instagram, en *Accesibilidad* / *Texto alternativo* antes de compartir). Después,",
         "en la hoja «JER · Plan de contenido» (pestaña de la campaña) marca la fila: `estado` = `publicado`, `publicado_el` = fecha y hora",
         "(`AAAA-MM-DD HH:MM`) y en `url_post` el enlace de cada post (`instagram: … · facebook: …`).", "",
         "Las horas son **sugeridas**; si la iglesia ya sabe a qué hora responde mejor su comunidad, manda eso.", "",
         "## Resumen", "", "| Fecha | Hora | Pieza | Canales | ¿Listo? |", "|---|---|---|---|---|"]
    for r, v, hechos, res in items:
        malos = [m for x, m in res if x == "✗"]
        listo = "sin arte" if not v else ("✗ NO" if malos else ("⚠ falta aprobar" if r["estado"] != "aprobado" else "✓ sí"))
        L.append(f"| {fecha_larga(r['fecha'])} | {HORAS.get(r['dia'], '19:00')} | {r['titulo_arte']} | "
                 f"{r['canales'].replace(',', ', ')} | {listo} |")
    dia_actual = None
    for r, v, hechos, res in items:
        if r["fecha"] != dia_actual:
            dia_actual = r["fecha"]
            L += ["", f"## {fecha_larga(r['fecha']).capitalize()}"]
        L += ["", f"### {r['titulo_arte']} — {HORAS.get(r['dia'], '19:00')} (sugerida)", "",
              f"- **id:** `{r['id']}` · **versión:** {'v' + str(v['v']) if v else '—'} · **estado:** {r['estado']}",
              f"- **Qué es:** {r['tematica']}"]
        malos = [m for x, m in res if x == "✗"]
        avisos = [m for x, m in res if x == "⚠"]
        if malos:
            L += ["", "> **✗ NO PUBLICAR TODAVÍA.** Falta resolver:"] + [f"> - {m}" for m in malos]
        if avisos:
            L += ["", "Avisos:"] + [f"- ⚠ {m}" for m in avisos]
        if not v and not hechos:
            continue
        L += ["", f"Archivos en `publicar/{camp}/{r['fecha']}/{r['id']}/`:", ""]
        drive = (v or {}).get("drive", {})
        for canal in [c for c in ("instagram", "facebook", "whatsapp", "pantalla") if c in lista(r["canales"])
                      and not (r["pieza"] == "short" and canal_fuera_short(c))]:
            pas = [(n, f) for n, f, c, _ in hechos if c == canal]
            if canal == "facebook" and "instagram" in lista(r["canales"]):
                pas = [(n, f) for n, f, c, _ in hechos if c == "instagram"]
                L.append(f"- [ ] **{NOMBRE_CANAL[canal]}** — las mismas imágenes que Instagram (o compartir desde Instagram):")
            else:
                L.append(f"- [ ] **{NOMBRE_CANAL[canal]}**" + (" — la proyecta el equipo de pantalla el día del culto:" if canal == "pantalla" else ":"))
            for n, f in pas:
                L.append(f"    - `{n}` ({f})" + (f" · [Drive]({drive[f]})" if drive.get(f) else ""))
            if not pas:
                L.append("    - (no hay formato para este canal)")
        L += ["", "**Caption** (copiar tal cual):", "", "```text", r["caption"].strip() or "[FALTA EL CAPTION]", "```",
              "", "**Texto alternativo:**", "", "```text", r["alt"].strip() or "[FALTA EL TEXTO ALTERNATIVO]", "```"]
        if r["url_carpeta"]:
            L += ["", f"Carpeta del arte en Drive (todas las versiones): {r['url_carpeta']}"]
    return "\n".join(L) + "\n"


# ── Marcar ───────────────────────────────────────────────────────────────────────────────────────
RED_URL = {"instagram": r"instagram\.com/", "facebook": r"(facebook\.com|fb\.watch|fb\.me)/"}


def cmd_marcar(a) -> int:
    camp, ident = ref_split(a.ref)
    rows = leer(camp)
    r = fila(rows, ident)
    antes = dict(r)
    if a.estado == "publicado":
        if a.url and not a.canal:
            sys.exit("[publicar] --url necesita --canal")
        if a.canal:
            if a.canal not in lista(r["canales"]):
                print(f"[publicar] ⚠ «{a.canal}» no está en los canales de la fila ({r['canales']})")
            if a.url:
                if not re.match(r"^https?://", a.url):
                    sys.exit("[publicar] --url debe ser el enlace real del post (https://…)")
                pat = RED_URL.get(a.canal)
                if pat and not re.search(pat, a.url):
                    sys.exit(f"[publicar] ese enlace no es de {a.canal}: {a.url}")
            posts = por_canal(r["url_post"])
            if posts.get(a.canal) and a.url and posts[a.canal] != a.url and not a.forzar:
                sys.exit(f"[publicar] {a.canal} ya tiene {posts[a.canal]} (--forzar para reemplazar)")
            posts[a.canal] = a.url or posts.get(a.canal) or "publicado (sin enlace)"
            r["url_post"] = de_canal(posts)
        r["estado"] = "publicado"
        if a.fecha:
            f = norm_hora(a.fecha)
            if not re.match(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$", f):
                sys.exit("[publicar] --fecha: AAAA-MM-DD HH:MM")
            r["publicado_el"] = f
        elif not r["publicado_el"]:          # la hora no se inventa: la pone el equipo en la hoja o --fecha
            print(f"[publicar] ⚠ {ident}: publicado sin hora (--fecha \"AAAA-MM-DD HH:MM\" o el equipo la pone en la hoja)")
    else:
        if r["estado"] == "publicado" and not a.forzar:
            sys.exit(f"[publicar] {ident} ya está publicado; volver a «{a.estado}» necesita --forzar")
        if a.estado == "cambios":
            if not a.nota:
                sys.exit("[publicar] cambios necesita --nota \"qué cambiar\"")
            r["notas"] = f"CAMBIOS {now()[:10]}: {a.nota}" + (f" · {r['notas']}" if r["notas"] else "")
        elif a.nota:
            r["notas"] = f"{a.nota} · {r['notas']}" if r["notas"] else a.nota
        r["estado"] = a.estado
    r["actualizado"] = now()
    with arte.plan_lock(camp):
        arte.plan_write(camp, rows)
    for c in COLS:
        if antes[c] != r[c]:
            print(f"[publicar] {ident}.{c}: «{antes[c]}» → «{r[c]}»")
    return 0


# ── Hoja central: leer, sincronizar, exportar ────────────────────────────────────────────────────
def parse_hoja(path: Path) -> dict:
    """Parsea lo que devuelve read_file_content de una hoja de Google (formato observado el 2026-11-23):

        {"fileContent": "Context Type: corpus_document\\n## Table Context\\n### File Name: …\\n### Sheet Name: …
         ### Table Range: A1:V19\\n### Table Sample Data:\\n| … |\\n| :--: | … |\\n| id | fecha | … |\\n| … |
         ### Table Columns:\\n- range: A1:A19 …", "title": "…", "viewUrl": "…"}

    La tabla viene en Markdown: una fila de cabeceras VACÍA, la de alineación, y la fila 1 de la hoja
    (nuestros nombres de columna) como primera fila de datos. Escapa `\\_ \\[ \\] \\|`. Reformatea fechas
    con hora («2026-11-23 0:00»). Si «Table Range» tiene más filas de las que trae la muestra, la
    lectura está INCOMPLETA y no se sincroniza.
    """
    raw = path.read_text(encoding="utf-8")
    try:
        j = json.loads(raw)
        v = (j.get("content", j) if isinstance(j, dict) else {}).get("values") if isinstance(j, dict) else None
        if isinstance(v, list):                    # conector Google Sheets: get_values → {"range", "values"}
            return hoja_de_valores(v, (j.get("content", j)).get("range", ""))
        txt = j.get("fileContent", "") if isinstance(j, dict) else raw
        meta = {"titulo": j.get("title"), "url": j.get("viewUrl")} if isinstance(j, dict) else {}
    except json.JSONDecodeError:
        txt, meta = raw, {}
    rng = re.search(r"Table Range:\s*([A-Z]+)(\d+):([A-Z]+)(\d+)", txt)
    bloque = txt.split("Table Sample Data:", 1)[-1].split("### Table Columns", 1)[0]
    tabla = []
    for line in bloque.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = re.split(r"(?<!\\)\|", line)[1:-1]
        cells = [re.sub(r"\\([\\`*_{}\[\]()#+\-.!|<>~])", r"\1", c.strip()).replace("<br>", "\n") for c in cells]
        if all(re.fullmatch(r":?-+:?", c) for c in cells if c):
            continue
        tabla.append(cells)
    hi = next((i for i, c in enumerate(tabla) if "id" in c and "estado" in c), None)
    if hi is None:
        sys.exit(f"[publicar] no encuentro la fila de cabeceras (id, estado…) en {path}")
    head = tabla[hi]
    filas = [dict(zip(head, c)) for c in tabla[hi + 1:] if any(c)]
    filas_hoja = int(rng.group(4)) - int(rng.group(2)) if rng else None    # sin la fila de cabeceras
    return {"cabecera": head, "filas": filas, "filas_hoja": filas_hoja, "fila_cabecera": int(rng.group(2)) if rng else 1,
            "rango": rng.group(0).split(":", 1)[1].strip() if rng else None, **meta}


def hoja_de_valores(values: list[list], rango: str) -> dict:
    """Lectura del conector Google Sheets (`get_values` con rango «<pestaña>!A1:Z»): completa y sin escapes.
    Las filas vacías al final no vienen; las celdas vacías al final de una fila tampoco."""
    hi = next((i for i, c in enumerate(values) if "id" in c and "estado" in c), None)
    if hi is None:
        sys.exit("[publicar] no encuentro la fila de cabeceras (id, estado…) en la lectura de la hoja")
    head = [str(c) for c in values[hi]]
    filas = [dict(zip(head, [str(x) for x in c] + [""] * (len(head) - len(c)))) for c in values[hi + 1:] if any(c)]
    return {"cabecera": head, "filas": filas, "filas_hoja": len(filas), "fila_cabecera": hi + 1,
            "rango": rango, "titulo": rango.split("!", 1)[0].strip("'")}


def diferencias(rows: list[dict], hoja: dict) -> dict:
    """Compara la hoja con el CSV según los dueños de cada columna. No escribe nada."""
    por_id = {r["id"]: r for r in rows}
    cambios, conflictos, ignorados, avisos = [], [], [], []
    vistos = set()
    for h in hoja["filas"]:
        ident = h.get("id", "").strip()
        if not ident:
            continue
        vistos.add(ident)
        r = por_id.get(ident)
        if not r:
            avisos.append(f"{ident}: está en la hoja y no en el CSV (¿fila agregada a mano?) — no se importa")
            continue
        nuevo = {}
        # estado
        he, ce = h.get("estado", "").strip(), r["estado"]
        if "estado" in h and he != ce:
            if he in ESTADOS_EQUIPO:
                hv = h.get("version", "").strip()
                if ce == "publicado":
                    conflictos.append(f"{ident}.estado: la hoja dice «{he}» y el CSV ya está «publicado» — no se retrocede")
                elif not r["version"]:
                    conflictos.append(f"{ident}.estado: la hoja dice «{he}» pero la fila no tiene arte (estado «{ce}»)")
                elif he in ("aprobado", "cambios") and hv and r["version"] and hv != r["version"]:
                    conflictos.append(f"{ident}.estado: el equipo puso «{he}» sobre {hv}, pero la vigente es "
                                      f"{r['version']} — confirmar con el equipo antes de aplicarlo")
                else:
                    nuevo["estado"] = he
            else:
                ignorados.append(f"{ident}.estado: hoja «{he}» / CSV «{ce}» — la hoja está atrasada (lo avanza Claude)")
        # publicado_el
        if "publicado_el" in h:
            hp, cp = norm_hora(h["publicado_el"]), r["publicado_el"]
            if hp and hp != cp:
                if not cp:
                    nuevo["publicado_el"] = hp
                else:
                    conflictos.append(f"{ident}.publicado_el: hoja «{hp}» / CSV «{cp}»")
        # url_post: se fusiona por canal
        if "url_post" in h and norm(h["url_post"]) != norm(r["url_post"]):
            hc, cc = por_canal(h["url_post"]), por_canal(r["url_post"])
            if norm(h["url_post"]) and not hc:
                conflictos.append(f"{ident}.url_post: «{h['url_post']}» no tiene el formato «canal: url · canal: url»")
            fusion = dict(cc)
            for k, u in hc.items():
                if k in cc and cc[k] != u:
                    conflictos.append(f"{ident}.url_post[{k}]: hoja «{u}» / CSV «{cc[k]}»")
                elif u.startswith("http") or u == "publicado (sin enlace)":
                    fusion[k] = u
                else:
                    conflictos.append(f"{ident}.url_post[{k}]: «{u}» no es un enlace")
            if fusion != cc:
                nuevo["url_post"] = de_canal(fusion)
        # notas
        if "notas" in h and norm(h["notas"]) != norm(r["notas"]):
            hn, cn = norm(h["notas"]), norm(r["notas"])
            if not cn or cn in hn:
                nuevo["notas"] = h["notas"].strip()
            elif not hn or hn in cn:
                ignorados.append(f"{ident}.notas: la hoja tiene una versión anterior de las notas del CSV")
            else:
                conflictos.append(f"{ident}.notas: hoja «{hn}» / CSV «{cn}» — fusionar a mano")
        # columnas de Claude editadas en la hoja: no se aplican
        for c in COLS:
            if c in EQUIPO or c in IGNORAR or c == "id" or c not in h:
                continue
            hv, cv = norm(h[c]), norm(r[c])
            if c == "fecha":
                hv = norm_hora(hv)
            if hv != cv:
                ignorados.append(f"{ident}.{c}: hoja «{hv[:70]}» / CSV «{cv[:70]}» — columna de Claude: no se aplica")
        est_final = nuevo.get("estado", r["estado"])
        if est_final == "publicado" and not nuevo.get("publicado_el", r["publicado_el"]):
            avisos.append(f"{ident}: marcado publicado sin publicado_el — pedir la fecha y hora al equipo (no se inventa)")
        if nuevo:
            cambios.append((ident, {k: (r[k], v) for k, v in nuevo.items()}))
    faltan = [r["id"] for r in rows if r["id"] not in vistos]
    if faltan:
        avisos.append(f"filas del CSV que la hoja no tiene (hoja desactualizada): {', '.join(faltan)}")
    cols_faltan = [c for c in COLS if c not in hoja["cabecera"]]
    if cols_faltan:
        avisos.append(f"columnas que la hoja no tiene: {', '.join(cols_faltan)}")
    return {"cambios": cambios, "conflictos": conflictos, "ignorados": ignorados, "avisos": avisos}


def completa(hoja: dict, parcial: bool) -> None:
    if hoja["filas_hoja"] is not None and len(hoja["filas"]) < hoja["filas_hoja"]:
        msg = (f"la lectura trae {len(hoja['filas'])} filas y la hoja tiene {hoja['filas_hoja']} (rango {hoja['rango']}): "
               "el conector devolvió una MUESTRA incompleta")
        if not parcial:
            sys.exit(f"[publicar] ✗ {msg}. No se sincroniza (--parcial para aplicar solo lo leído)")
        print(f"[publicar] ⚠ {msg}")


def cmd_sincronizar(a) -> int:
    rows = leer(a.camp)
    hoja = parse_hoja(Path(a.desde_hoja))
    completa(hoja, a.parcial)
    d = diferencias(rows, hoja)
    print(f"[publicar] hoja «{hoja.get('titulo') or a.desde_hoja}»: {len(hoja['filas'])} filas, {len(hoja['cabecera'])} columnas")
    print(f"\nCAMBIOS DEL EQUIPO ({len(d['cambios'])})")
    for ident, kv in d["cambios"]:
        for c, (antes, despues) in kv.items():
            print(f"  + {ident}.{c}: «{antes}» → «{despues}»")
    for titulo, k in (("CONFLICTOS (no se aplican: decidir con el equipo)", "conflictos"),
                      ("IGNORADOS (columnas de Claude o la hoja atrasada)", "ignorados"), ("AVISOS", "avisos")):
        if d[k]:
            print(f"\n{titulo} ({len(d[k])})")
            for m in d[k]:
                print(f"  · {m}")
    if not a.aplicar:
        print("\n[publicar] simulación: nada escrito (--aplicar para escribir los CAMBIOS en el CSV)")
        return 0
    if d["cambios"]:
        idx = {r["id"]: r for r in rows}
        for ident, kv in d["cambios"]:
            idx[ident].update({c: v for c, (_, v) in kv.items()})
            idx[ident]["actualizado"] = now()
        with arte.plan_lock(a.camp):
            arte.plan_write(a.camp, rows)
    print(f"\n[publicar] aplicado: {sum(len(kv) for _, kv in d['cambios'])} celda(s) en {arte.plan_path(a.camp)}")
    return 0


def col_letra(i: int) -> str:
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def cmd_hoja(a) -> int:
    rows = sorted(leer(a.camp), key=lambda r: (r["fecha"], r["id"]))
    d = OUT / a.camp
    d.mkdir(parents=True, exist_ok=True)
    out = d / "hoja.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=ORDEN_HOJA)
        w.writeheader()
        w.writerows(rows)
    sha = hashlib.sha256(out.read_bytes()).hexdigest()
    hoja_id = drive_cache()["hojas"].get(a.camp)
    info = {"csv": str(out), "sha256": sha, "base64Content": f"sha256:{sha}:{out}", "hoja_id": hoja_id,
            "titulo": "JER · Plan de contenido", "pestaña": a.camp, "rango": f"{a.camp}!A1:Z", "columnas": ORDEN_HOJA}
    if a.contra:
        hoja = parse_hoja(Path(a.contra))
        completa(hoja, False)
        dif = diferencias(rows, hoja)
        if dif["cambios"]:
            print("[publicar] ✗ la hoja tiene cambios del equipo que el CSV no tiene. Primero:\n"
                  f"    tools/publicar.sh sincronizar {a.camp} --desde-hoja {a.contra} --aplicar", file=sys.stderr)
            for ident, kv in dif["cambios"]:
                print(f"      {ident}: {', '.join(kv)}", file=sys.stderr)
            return 2
        # Celdas a escribir con el conector de Google Sheets (mismo enlace), según la disposición REAL de la hoja.
        head = list(hoja["cabecera"])
        celdas = []
        h0 = hoja["fila_cabecera"]
        for c in COLS:
            if c not in head:
                head.append(c)
                celdas.append({"celda": f"{col_letra(len(head) - 1)}{h0}", "valor": c})
        fila_de = {h.get("id"): h0 + 1 + i for i, h in enumerate(hoja["filas"])}
        hoja_por_id = {h.get("id"): h for h in hoja["filas"]}
        siguiente = h0 + 1 + len(hoja["filas"])
        for r in rows:
            h = hoja_por_id.get(r["id"])
            if h is None:
                fila_de[r["id"]] = siguiente
                siguiente += 1
                h = {}
            for c in COLS:
                if c in IGNORAR and h:
                    continue
                hv = norm_hora(h.get(c, "")) if c in ("fecha", "publicado_el", "actualizado") else norm(h.get(c, ""))
                if hv != norm(r[c]):
                    celdas.append({"celda": f"{col_letra(head.index(c))}{fila_de[r['id']]}", "valor": r[c]})
        info["celdas_sheets"] = celdas
        info["resumen"] = f"{len(celdas)} celdas a escribir en la hoja {hoja_id}"
    print(json.dumps(info, ensure_ascii=False, indent=2))
    if not a.contra:
        print("[publicar] ⚠ sin --contra: antes de escribir la hoja, léela con get_values (<campaña>!A1:Z) y corre "
              "`sincronizar --aplicar`; recrearla CAMBIA EL ENLACE que tiene el equipo", file=sys.stderr)
    return 0


# ── CLI ──────────────────────────────────────────────────────────────────────────────────────────
def main() -> int:
    comun = argparse.ArgumentParser(add_help=False)
    comun.add_argument("--plan", help="trabajar sobre otra copia del CSV (pruebas)")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def rangos(p, hoy_=True):
        g = p.add_mutually_exclusive_group()
        if hoy_:
            g.add_argument("--hoy", action="store_true")
        g.add_argument("--semana", nargs="?", const="actual", help="sin valor: esta semana; con valor: S1, S2… del plan")
        p.add_argument("--desde")
        p.add_argument("--hasta")

    p = sub.add_parser("pendientes", parents=[comun]); p.add_argument("camp", nargs="?"); rangos(p)
    p = sub.add_parser("revisar", parents=[comun]); p.add_argument("ref")
    p = sub.add_parser("fijar", parents=[comun]); p.add_argument("ref"); p.add_argument("--caption")
    p.add_argument("--alt"); p.add_argument("--cta")
    p = sub.add_parser("paquete", parents=[comun]); p.add_argument("camp"); rangos(p, hoy_=False)
    p.add_argument("--ids"); p.add_argument("--solo-listos", action="store_true")
    p = sub.add_parser("marcar", parents=[comun]); p.add_argument("ref")
    p.add_argument("estado", choices=["publicado", "aprobado", "cambios"]); p.add_argument("--canal")
    p.add_argument("--url"); p.add_argument("--fecha"); p.add_argument("--nota"); p.add_argument("--forzar", action="store_true")
    p = sub.add_parser("sincronizar", parents=[comun]); p.add_argument("camp"); p.add_argument("--desde-hoja", required=True)
    p.add_argument("--aplicar", action="store_true"); p.add_argument("--parcial", action="store_true")
    p = sub.add_parser("hoja", parents=[comun]); p.add_argument("camp"); p.add_argument("--contra")
    a = ap.parse_args()
    usar_plan(a.plan)
    return {"pendientes": cmd_pendientes, "revisar": cmd_revisar, "fijar": cmd_fijar, "paquete": cmd_paquete,
            "marcar": cmd_marcar, "sincronizar": cmd_sincronizar, "hoja": cmd_hoja}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
