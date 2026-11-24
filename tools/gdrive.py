#!/usr/bin/env python3
"""Google Drive + Sheets para los artes de JER (solo stdlib).

Credenciales: GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REFRESH_TOKEN en el entorno — las inyecta
`secret run` (tools/arte.sh). Se crean una vez con tools/google_auth.sh. Alcance mínimo: `drive.file`
(la app solo ve y toca lo que ella misma creó: la carpeta «JER Artes» y la hoja del plan).

Los IDs de carpetas y de la hoja (no son secretos) se guardan en plan/google.json.
"""
from __future__ import annotations

import json
import mimetypes
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "plan" / "google.json"
_token: str | None = None


def _cache() -> dict:
    return json.loads(CACHE.read_text()) if CACHE.exists() else {"folders": {}, "sheets": {}}


def _save(c: dict) -> None:
    CACHE.write_text(json.dumps(c, ensure_ascii=False, indent=2) + "\n")


def token() -> str:
    global _token
    if _token:
        return _token
    try:
        body = urllib.parse.urlencode({
            "client_id": os.environ["GOOGLE_CLIENT_ID"], "client_secret": os.environ["GOOGLE_CLIENT_SECRET"],
            "refresh_token": os.environ["GOOGLE_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    except KeyError as e:
        sys.exit(f"[gdrive] falta {e} — correr tools/google_auth.sh una vez (ver CLAUDE.md del repo)")
    with urllib.request.urlopen("https://oauth2.googleapis.com/token", body) as r:
        _token = json.load(r)["access_token"]
    return _token


def _req(method: str, url: str, data: bytes | None = None, ctype: str = "application/json") -> dict:
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Authorization": f"Bearer {token()}", "Content-Type": ctype})
    try:
        with urllib.request.urlopen(req) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        sys.exit(f"[gdrive] {method} {url.split('?')[0]} → {e.code}: {e.read().decode()[:300]}")


def _json(method: str, url: str, obj: dict) -> dict:
    return _req(method, url, json.dumps(obj).encode())


def ensure_path(parts: list[str]) -> str:
    """Crea (si falta) la ruta de carpetas «JER Artes/<campaña>/<id>» y devuelve el ID de la última."""
    c = _cache()
    parent, key = None, ""
    for name in parts:
        key = f"{key}/{name}"
        if key not in c["folders"]:
            meta = {"name": name, "mimeType": "application/vnd.google-apps.folder"}
            if parent:
                meta["parents"] = [parent]
            c["folders"][key] = _json("POST", "https://www.googleapis.com/drive/v3/files?fields=id", meta)["id"]
            _save(c)
        parent = c["folders"][key]
    return parent


def folder_url(fid: str) -> str:
    return f"https://drive.google.com/drive/folders/{fid}"


def upload_public(path: Path, folder: str, name: str) -> str:
    """Sube un archivo a la carpeta, lo deja «cualquiera con el enlace puede ver» y devuelve el enlace."""
    boundary = uuid.uuid4().hex
    meta = json.dumps({"name": name, "parents": [folder]}).encode()
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    body = (f"--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n".encode() + meta +
            f"\r\n--{boundary}\r\nContent-Type: {mime}\r\n\r\n".encode() + path.read_bytes() +
            f"\r\n--{boundary}--".encode())
    f = _req("POST", "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&fields=id",
             body, f"multipart/related; boundary={boundary}")
    _json("POST", f"https://www.googleapis.com/drive/v3/files/{f['id']}/permissions",
          {"type": "anyone", "role": "reader"})
    return f"https://drive.google.com/file/d/{f['id']}/view"


def sync_sheet(camp: str, values: list[list[str]]) -> str:
    """Escribe el plan completo en la hoja de la campaña (la crea la primera vez). La hoja = espejo del CSV."""
    c = _cache()
    sid = c["sheets"].get(camp)
    if not sid:
        s = _json("POST", "https://sheets.googleapis.com/v4/spreadsheets",
                  {"properties": {"title": f"JER · Plan de artes · {camp}"},
                   "sheets": [{"properties": {"title": "plan", "gridProperties": {"frozenRowCount": 1}}}]})
        sid = c["sheets"][camp] = s["spreadsheetId"]
        _save(c)
        folder = ensure_path(["JER Artes", camp])
        _req("PATCH", f"https://www.googleapis.com/drive/v3/files/{sid}?addParents={folder}&fields=id", b"{}")
    base = f"https://sheets.googleapis.com/v4/spreadsheets/{sid}"
    _json("POST", f"{base}/values/plan!A:Z:clear", {})
    _json("PUT", f"{base}/values/plan!A1?valueInputOption=USER_ENTERED", {"values": values})
    return f"https://docs.google.com/spreadsheets/d/{sid}/edit"
