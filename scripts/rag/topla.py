# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx==0.29.0", "trafilatura==2.4.0"]
# ///
"""RAG v1 — kaynak toplama (bu makinede; model yok, yalnız HTTP + metin çıkarma).

Kaynaklar `scripts/rag/kaynaklar.json`'da: başlangıç URL'leri, alan adı, izinli URL deseni, derinlik, lisans
durumu. Her kaynak için BFS (en çok `derinlik` seviye), saniyede ≤ 1 istek, robots.txt'ye uyulur.

Karar (2026-12-07, kullanıcı): akademik proje → kurum içerikleri şimdilik izinsiz kullanılır, iş ciddileşirse
izin istenir. Herkese açık repoya METİN GİRMEZ (.gitignore): ham HTML `data/rag/ham/<kaynak>/`, çıkarılmış metin
`data/rag/v1/metin/<kaynak>.jsonl`. Repoya giren: `data/rag/v1/manifest/<kaynak>.jsonl` (url, başlık, sha256,
tarih, lisans_durumu, karakter) — izin istenince ya da kurum geri çekme isterse ne nereden geldi hazır.

    uv run scripts/rag/topla.py alo191 alo171      # belirli kaynaklar
    uv run scripts/rag/topla.py --hepsi
"""
import collections
import hashlib
import html as htmllib
import json
import re
import sys
import time
import urllib.robotparser
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urldefrag, urlparse

import httpx
import trafilatura

KOK = Path(__file__).resolve().parents[2]
KAYNAKLAR = KOK / "scripts/rag/kaynaklar.json"
HAM = KOK / "data/rag/ham"
METIN = KOK / "data/rag/v1/metin"
MANIFEST = KOK / "data/rag/v1/manifest"
AJAN = "BiRAG-akademik-arastirma/0.1 (universite projesi; ticari degil)"
BEKLE = 1.0
EN_AZ_KR = 120


def robots(istemci: httpx.Client, kok: str) -> urllib.robotparser.RobotFileParser | None:
    rp = urllib.robotparser.RobotFileParser()
    try:
        r = istemci.get(kok + "/robots.txt")
    except httpx.HTTPError:
        return None
    if r.status_code != 200 or "text/plain" not in r.headers.get("content-type", ""):
        return None                                   # robots.txt yok (404 / HTML hata sayfası) → kısıt yok
    rp.parse(r.text.splitlines())
    return rp


def topla(ad: str, k: dict) -> None:
    desen = re.compile(k["desen"])
    haric = re.compile(k["haric"]) if k.get("haric") else None
    kok = f"https://{k['alan']}"
    (HAM / ad).mkdir(parents=True, exist_ok=True)
    METIN.mkdir(parents=True, exist_ok=True)
    MANIFEST.mkdir(parents=True, exist_ok=True)
    sayac = collections.Counter()
    gorulen_sha = set()
    belgeler, manifest = [], []
    with httpx.Client(headers={"User-Agent": AJAN}, timeout=30, follow_redirects=True) as c:
        rp = robots(c, kok)
        baslangic = list(k.get("baslangic", []))
        if k.get("sitemap"):                               # başlangıç URL'leri site haritasından (desen + haric süzgeci)
            sm = c.get(k["sitemap"]).text
            for u in re.findall(r"<loc>([^<]+)</loc>", sm):
                u = u.strip()
                if urlparse(u).netloc == k["alan"] and desen.search(u) and not (haric and haric.search(u)):
                    baslangic.append(u)
        kuyruk = [(u, 0) for u in dict.fromkeys(baslangic)]
        goruldu = set(baslangic)
        while kuyruk:
            url, d = kuyruk.pop(0)
            if rp and not rp.can_fetch(AJAN, url):
                sayac["robots_yasak"] += 1
                continue
            time.sleep(BEKLE)
            try:
                r = c.get(url)
            except httpx.HTTPError as e:
                sayac[f"hata:{type(e).__name__}"] += 1
                continue
            if r.status_code != 200 or "html" not in r.headers.get("content-type", ""):
                sayac[f"http_{r.status_code}"] += 1
                continue
            html = r.text
            if d < k["derinlik"]:
                for h in re.findall(r'href="([^"#]+)"', html):
                    u = urldefrag(urljoin(url, h))[0]
                    if urlparse(u).netloc == k["alan"] and desen.search(u) and not (haric and haric.search(u)) \
                            and u not in goruldu:
                        goruldu.add(u)
                        kuyruk.append((u, d + 1))
            if not desen.search(url) or (haric and haric.search(url)):
                continue                                    # başlangıç / gezinme sayfası: belge değil
            meta = trafilatura.extract_metadata(html)
            site_baslik = (meta.title if meta and meta.title else "").strip()
            if k.get("site_basligi") and k["site_basligi"] not in site_baslik:
                sayac["baska_site"] += 1                    # ortak CMS: başka sitenin sayfası bu alan adında da açılıyor
                continue
            metin = trafilatura.extract(html, include_comments=False, include_tables=True, favor_precision=True,
                                        output_format="txt", url=url) or ""
            metin = metin.strip()
            if len(metin) < EN_AZ_KR:
                sayac["kisa"] += 1
                continue
            if re.match(r"Referanslar?\b", metin):
                sayac["yalniz_kaynakca"] += 1               # asıl içerik görselde; HTML'de yalnız kaynakça (OCR adayı)
                continue
            sha = hashlib.sha256(metin.encode()).hexdigest()
            if sha in gorulen_sha:
                sayac["yinelenen"] += 1
                continue
            gorulen_sha.add(sha)
            belge_id = f"{ad}-" + hashlib.sha1(url.encode()).hexdigest()[:10]
            (HAM / ad / f"{belge_id}.html").write_text(html, encoding="utf-8")
            t = re.search(r"<title>(.*?)</title>", html, re.S | re.I)
            sayfa_baslik = htmllib.unescape(t.group(1)).strip() if t else ""
            ilk = metin.split("\n", 1)[0].strip()
            if sayfa_baslik and sayfa_baslik != site_baslik:
                baslik = sayfa_baslik
            else:
                baslik = ilk if 0 < len(ilk) <= 120 else site_baslik
            ortak = {"belge_id": belge_id, "kaynak": ad, "kurum": k["kurum"], "url": url, "baslik": baslik,
                     "lisans_durumu": k["lisans_durumu"], "katman": k["katman"], "tur": k.get("tur", []),
                     "alinma": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                     "http_last_modified": r.headers.get("last-modified"), "http_etag": r.headers.get("etag"),
                     "content_sha256": sha, "karakter": len(metin)}
            belgeler.append(ortak | {"metin": metin})
            manifest.append(ortak)
            sayac["belge"] += 1
    (METIN / f"{ad}.jsonl").write_text("".join(json.dumps(b, ensure_ascii=False) + "\n" for b in belgeler),
                                       encoding="utf-8")
    (MANIFEST / f"{ad}.jsonl").write_text("".join(json.dumps(m, ensure_ascii=False) + "\n" for m in manifest),
                                          encoding="utf-8")
    kr = sum(b["karakter"] for b in belgeler)
    print(f"{ad}: {dict(sayac)} · {kr:,} karakter · robots={'var' if rp else 'yok'}")


def main() -> None:
    kaynaklar = json.loads(KAYNAKLAR.read_text(encoding="utf-8"))
    adlar = list(kaynaklar) if "--hepsi" in sys.argv else [a for a in sys.argv[1:] if not a.startswith("--")]
    for ad in adlar:
        topla(ad, kaynaklar[ad])


if __name__ == "__main__":
    main()
