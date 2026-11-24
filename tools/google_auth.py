#!/usr/bin/env python3
"""Autoriza UNA vez la cuenta de Google donde vivirán los artes y la hoja del plan.

    tools/google_auth.sh          (lo corre el usuario: abre el navegador para dar permiso)

Necesita un cliente OAuth de tipo «Aplicación de escritorio» (Google Cloud Console → APIs y servicios →
Credenciales), con las APIs Drive y Sheets habilitadas en ese proyecto. Su client-id y client-secret se
guardan antes con `secret set iglesia/google/client-id` / `client-secret`.

Alcance: solo `drive.file` → la app ve únicamente lo que ella crea (carpeta «JER Artes» y la hoja del plan),
nunca el resto del Drive. El refresh token NO se imprime: va directo al llavero por tubería.
"""
from __future__ import annotations

import http.server
import json
import os
import secrets
import subprocess
import sys
import urllib.parse
import urllib.request
import webbrowser

SCOPE = "https://www.googleapis.com/auth/drive.file"


def main() -> int:
    cid, csec = os.environ["GOOGLE_CLIENT_ID"], os.environ["GOOGLE_CLIENT_SECRET"]
    state = secrets.token_urlsafe(16)
    got: dict = {}

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            got.update({k: v[0] for k, v in q.items()})
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write("Listo. Ya puedes cerrar esta pestaña y volver a la terminal.".encode())

        def log_message(self, *a):
            pass

    srv = http.server.HTTPServer(("127.0.0.1", 0), H)
    redirect = f"http://127.0.0.1:{srv.server_port}"
    url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": cid, "redirect_uri": redirect, "response_type": "code", "scope": SCOPE,
        "access_type": "offline", "prompt": "consent", "state": state})
    print("Abre este enlace, elige la cuenta donde vivirán los artes y acepta:\n\n" + url + "\n", flush=True)
    webbrowser.open(url)
    while "code" not in got and "error" not in got:
        srv.handle_request()
    if got.get("state") != state or "code" not in got:
        sys.exit(f"[google_auth] autorización cancelada o inválida: {got.get('error', 'state no coincide')}")
    body = urllib.parse.urlencode({"code": got["code"], "client_id": cid, "client_secret": csec,
                                   "redirect_uri": redirect, "grant_type": "authorization_code"}).encode()
    with urllib.request.urlopen("https://oauth2.googleapis.com/token", body) as r:
        tok = json.load(r)
    if "refresh_token" not in tok:
        sys.exit("[google_auth] Google no devolvió refresh token; revocar el acceso de la app y repetir.")
    subprocess.run(["secret", "set", "iglesia/google/refresh-token", "--stdin",
                    "--why", "Refresh token OAuth (drive.file) para subir artes de JER a Drive y la hoja del plan"],
                   input=tok["refresh_token"].encode(), check=True)
    print("[google_auth] listo: refresh token guardado en el llavero como iglesia/google/refresh-token")
    return 0


if __name__ == "__main__":
    sys.exit(main())
