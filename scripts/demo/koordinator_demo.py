#!/usr/bin/env python3
"""BıRAG koordinatör demosu — yerel tek sayfa, yalnız standart kütüphane.

Model YÜKLEMEZ: tarayıcı → bu yerel sunucu → Modal'daki koordinatör (/v1/sohbet, /v1/oturum-kapat).
API anahtarı tarayıcıya hiç gitmez; yalnız bu süreçte ortam değişkeninden okunur.

Sayfa her mesaj için ajanların ne yaptığını gösterir: kriz seviyesi, duygu (olasılıklarla),
bilgi tabanından gelen kaynak ve süreler. «Oturumu kapat» nüks değerlendirmesini çağırır.
⚠️ Nüks sonucu gerçek uygulamada kullanıcıya GÖSTERİLMEZ; burada yalnız sunum için açılır.

Kullanım:
  BIRAG_KEY=… uv run python scripts/demo/koordinator_demo.py          # http://localhost:8770
  BIRAG_KEY=… uv run python scripts/demo/koordinator_demo.py --port 9000
"""
from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

TABAN = "https://yildirim-developer34--birag-koordinator-serve.us-east.modal.run"
SAYFA = Path(__file__).with_name("koordinator_demo.html")
ZAMAN_ASIMI = {"/api/sohbet": ("/v1/sohbet", 300), "/api/oturum-kapat": ("/v1/oturum-kapat", 600)}
ANAHTAR = ""


def ilet(yol: str, govde: bytes | None, sure: int) -> tuple[int, bytes]:
    istek = urllib.request.Request(
        TABAN + yol, data=govde, method="POST" if govde is not None else "GET",
        headers={"Authorization": f"Bearer {ANAHTAR}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(istek, timeout=sure) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read() or json.dumps({"hata": str(e)}).encode()
    except Exception as e:                      # ağ kopması, zaman aşımı
        return 502, json.dumps({"hata": f"{type(e).__name__}: {e}"}, ensure_ascii=False).encode()


class Istek(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def yaz(self, kod: int, govde: bytes, tur: str = "application/json; charset=utf-8"):
        self.send_response(kod)
        self.send_header("Content-Type", tur)
        self.send_header("Content-Length", str(len(govde)))
        self.end_headers()
        self.wfile.write(govde)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self.yaz(200, SAYFA.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/health":
            self.yaz(*ilet("/health", None, 30))
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path not in ZAMAN_ASIMI:
            self.send_error(404)
            return
        hedef, sure = ZAMAN_ASIMI[self.path]
        govde = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        self.yaz(*ilet(hedef, govde, sure))


def main() -> int:
    global ANAHTAR
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8770)
    a = ap.parse_args()
    ANAHTAR = os.environ.get("BIRAG_KEY") or os.environ.get("BIRAG_API_KEY") or ""
    if not ANAHTAR:
        raise SystemExit("⛔ BIRAG_KEY ortam değişkeni yok (anahtar dosyaya yazılmaz)")
    print(f"⭐ http://localhost:{a.port}  ·  koordinatör: {TABAN}")
    print("⛔ Araştırma prototipi — destek hizmeti değildir. Kapatmak için Ctrl+C.\n")
    ThreadingHTTPServer(("127.0.0.1", a.port), Istek).serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
