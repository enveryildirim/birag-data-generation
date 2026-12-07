# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx==0.29.0", "pymupdf"]
# ///
"""RAG v1 — PDF rehberleri (metin katmanı olanlar; taranmış PDF → OCR, Colab).

Her PDF bölümlere ayrılır (başlık = yazı boyutu medyanın ≥ 1,2 katı olan kısa satır); her bölüm ayrı belge:
«<rehber adı> — <bölüm>». Satır sonu kırılmaları birleştirilir (iki yana yaslı paragraflarda sözcük başına satır),
içindekiler sayfası ve her sayfada yinelenen üst başlıklar atılır.

Çıktı (topla.py biçimi): `data/rag/v1/metin/pdf.jsonl` (git'e girmez) · `data/rag/v1/manifest/pdf.jsonl`.
Ham PDF: `data/rag/ham/pdf/` (git'e girmez).

    uv run scripts/rag/pdf.py
"""
import collections
import hashlib
import json
import re
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path

import fitz
import httpx

KOK = Path(__file__).resolve().parents[2]
HAM = KOK / "data/rag/ham/pdf"
METIN = KOK / "data/rag/v1/metin/pdf.jsonl"
MANIFEST = KOK / "data/rag/v1/manifest/pdf.jsonl"
AJAN = "BiRAG-akademik-arastirma/0.1 (universite projesi; ticari degil)"

PDFLER = [
    {"ad": "aile-kumar-rehberi", "baslik": "Kumar Bağımlılığı ve Aile Rehberi",
     "kurum": "T.C. Aile ve Sosyal Hizmetler Bakanlığı",
     "url": "https://www.aile.gov.tr/media/281221/kumar-bagimliligi-ve-aile-rehberi-17-2.pdf",
     "tur": ["kumar"], "lisans_durumu": "kamu-kurumu-telif-notu-yok-izinsiz-akademik"},
    {"ad": "aile-dijital-ebeveyn-rehberi", "baslik": "Dijital Ebeveyn Rehberi",
     "kurum": "T.C. Aile ve Sosyal Hizmetler Bakanlığı",
     "url": "https://www.aile.gov.tr/media/210313/di-ji-tal_ebeveyn-rehberi_flipbook-1.pdf",
     "tur": ["dijital"], "lisans_durumu": "kamu-kurumu-telif-notu-yok-izinsiz-akademik", "yayilim": True,
     "tek_sozcuk_baslik": False},
]
MADDE_IMI = "•▪●"
SON_NOKTA = (".", "!", "?", ":", "…")


def satirlar(doc, yayilim: bool = False) -> list[tuple[str, float, int]]:
    """(metin, yazı boyutu, sayfa) — her görsel satır. `yayilim`: PDF sayfası iki kitap sayfası (flipbook); satırlar
    sol/sağ yarıya ayrılıp yukarıdan aşağı sıralanır (bu PDF'lerde başlık blokları akışta gövdeden sonra geliyor)."""
    out = []
    for pno, page in enumerate(doc):
        sayfa = []
        for blok in page.get_text("dict")["blocks"]:
            for satir in blok.get("lines", []):
                metin = "".join(s["text"] for s in satir["spans"]).strip()
                if metin:
                    x0, y0 = satir["bbox"][:2]
                    sayfa.append(((x0 >= page.rect.width / 2, round(y0), x0), metin,
                                  max(s["size"] for s in satir["spans"])))
        if yayilim:
            sayfa.sort(key=lambda t: t[0])
        out += [(m, b, pno) for _, m, b in sayfa]
    return out


def tr_baslik(s: str) -> str:
    """BÜYÜK HARFLİ başlık → Türkçe başlık biçimi («KUMAR NEDİR?» → «Kumar Nedir?»)."""
    if s != s.upper():
        return s
    kucuk = s.replace("I", "ı").replace("İ", "i").lower()
    return " ".join(w[:1].replace("i", "İ").upper() + w[1:] if w[:1] != "i" else "İ" + w[1:] for w in kucuk.split())


def baslik_mi(metin: str, boy: float, govde_boyu: float, tek_sozcuk: bool = True) -> bool:
    m = metin.strip()
    return (boy >= govde_boyu * 1.2 and len(m) <= 80 and not m.endswith(".") and not m[:1].islower()
            and (tek_sozcuk or len(m.split()) > 1))      # kapalıysa tek sözcük (iri ilk sözcük, «ÖNEMLİ» kutusu) başlık değil


def bolumle(doc, yayilim: bool = False, tek_sozcuk: bool = True) -> list[tuple[str, str]]:
    S = satirlar(doc, yayilim)
    govde_boyu = statistics.median(b for _, b, _ in S)
    sayfa_sayisi = len(doc)
    yinelenen = {m for m, n in collections.Counter(m for m, _, _ in S).items() if n >= max(3, sayfa_sayisi // 3)}
    bolumler, ad, buf, onceki_baslik = [], "Giriş", [], False
    for metin, boy, pno in S:
        if metin in yinelenen or re.search(r"\.{5,}", metin) or re.fullmatch(r"\d{1,3}", metin):
            continue                                       # üst başlık, içindekiler satırı, sayfa no
        if baslik_mi(metin, boy, govde_boyu, tek_sozcuk or (onceki_baslik and metin.isupper())
                    or bool(re.fullmatch(r"\d+[.)]", metin))):    # çok satırlı başlığın tek sözcüklük devamı
            if onceki_baslik:                              # çok satırlı başlık: birleştir
                ad = f"{ad} {metin.strip(' :')}"
            else:
                if buf:
                    bolumler.append((ad, buf))
                ad, buf = metin.strip(" :"), []
            onceki_baslik = True
            continue
        onceki_baslik = False
        buf.append(metin)
    if buf:
        bolumler.append((ad, buf))
    birlesik = []                                          # aynı adlı ardışık bölümler (sayfa üstü tekrar) tek bölüm
    for ad, sat in bolumler:
        if birlesik and birlesik[-1][0] == ad:
            birlesik[-1][1].extend(sat)
        else:
            birlesik.append((ad, list(sat)))
    yarim = lambda a: a[:len(a) // 2].strip() if len(a) % 2 == 1 and a[:len(a) // 2] == a[len(a) // 2 + 1:] else a
    bolumler = [(tr_baslik(yarim(a)), s) for a, s in birlesik
                if not re.match(r"(?i)i̇?çi̇?ndeki̇?ler|İÇİNDEKİLER|(yararlanılan )?kaynak(lar|ça)$", a, re.I)
                and len(a) <= 150]                         # birleşmiş içindekiler satırları
    out = []
    for ad, sat in bolumler:
        paragraflar, cur, imli = [], "", False
        for s in sat:
            if s in MADDE_IMI:                             # tek başına madde imi: sonraki satır yeni madde
                imli = True
                continue
            if imli:
                s, imli = f"• {s}", False
            yeni_madde = bool(re.match(r"^(\d+[.)]|[•▪●\-–])\s", s))
            if cur and (cur.endswith(SON_NOKTA) or yeni_madde):
                paragraflar.append(cur)
                cur = s
            else:
                cur = re.sub(r"-$", "", cur) + ("" if cur.endswith("-") else " ") + s if cur else s
        if cur:
            paragraflar.append(cur)
        metin = "\n".join(re.sub(r"\s{2,}", " ", p).strip() for p in paragraflar)
        if len(metin) >= 150:
            out.append((ad, metin))
    return out


def main() -> None:
    HAM.mkdir(parents=True, exist_ok=True)
    belgeler = []
    with httpx.Client(headers={"User-Agent": AJAN}, timeout=120, follow_redirects=True) as c:
        for p in PDFLER:
            yol = HAM / f"{p['ad']}.pdf"
            if not yol.exists():
                r = c.get(p["url"])
                r.raise_for_status()
                yol.write_bytes(r.content)
                time.sleep(1)
            doc = fitz.open(yol)
            for i, (bolum, metin) in enumerate(bolumle(doc, p.get("yayilim", False), p.get("tek_sozcuk_baslik", True)), 1):
                belgeler.append({
                    "belge_id": f"pdf-{p['ad']}-{i:02d}", "kaynak": "pdf", "kurum": p["kurum"],
                    "url": p["url"], "baslik": f"{p['baslik']} — {bolum}", "lisans_durumu": p["lisans_durumu"],
                    "katman": "A", "tur": p["tur"], "alinma": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "http_last_modified": None, "http_etag": None,
                    "content_sha256": hashlib.sha256(metin.encode()).hexdigest(), "karakter": len(metin),
                    "metin": metin})
            print(f"{p['ad']}: {len(doc)} sayfa → {sum(b['belge_id'].startswith('pdf-' + p['ad']) for b in belgeler)} bölüm")
    METIN.write_text("".join(json.dumps(b, ensure_ascii=False) + "\n" for b in belgeler), encoding="utf-8")
    MANIFEST.write_text("".join(json.dumps({k: v for k, v in b.items() if k != "metin"}, ensure_ascii=False) + "\n"
                                for b in belgeler), encoding="utf-8")


if __name__ == "__main__":
    main()
