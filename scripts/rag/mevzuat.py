# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx==0.29.0", "trafilatura==2.4.0"]
# ///
"""RAG v1 — mevzuat toplama (FSEK m.31: kanun, yönetmelik vb. resmî metinler serbestçe kullanılabilir).

mevzuat.gov.tr metni iframe'den gelir (`/anasayfa/MevzuatFihristDetayIframe?MevzuatTur=..&MevzuatNo=..&MevzuatTertip=..`).
Her madde ayrı belge: başlık = «<kanun kısa adı> — Madde N: <madde başlığı>». Dipnot işaretleri ([88]) atılır.
robots.txt yalnız Googlebot için noindex içeriyor; ≤ 1 istek/sn.

Çıktı (topla.py ile aynı biçim): `data/rag/v1/metin/mevzuat.jsonl` · `data/rag/v1/manifest/mevzuat.jsonl`

    uv run scripts/rag/mevzuat.py
"""
import hashlib
import html
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx
import trafilatura

KOK = Path(__file__).resolve().parents[2]
METIN = KOK / "data/rag/v1/metin/mevzuat.jsonl"
MANIFEST = KOK / "data/rag/v1/manifest/mevzuat.jsonl"
AJAN = "BiRAG-akademik-arastirma/0.1 (universite projesi; ticari degil)"

# (MevzuatNo, Tur, Tertip, kısa ad, alınacak maddeler — None: hepsi, tür)
KANUNLAR = [
    ("5237", 1, 5, "Türk Ceza Kanunu (5237)", {"191", "192"}, ["madde"]),   # 192: etkin pişmanlık — tedaviye başvuran
    ("4207", 1, 5, "Tütün Ürünlerinin Zararlarının Önlenmesi ve Kontrolü Hakkında Kanun (4207)", None, ["tutun"]),
    # Sağlık Bakanlığı yönetmeliği (RG 10.03.2019/30710): tanımlar, davranışsal bağımlılık hizmeti (27/3),
    # kayıtların gizliliği ve KVKK (28), sosyal uyum merkezleri (29)
    ("31311", 7, 5, "Bağımlılık Danışma, Arındırma ve Rehabilitasyon Merkezleri Hakkında Yönetmelik",
     {"1", "4", "27", "28", "29"}, ["madde", "kumar", "dijital"]),
]
# Başlık satırı bulunamayan / çok uzun maddeler için resmî madde başlığı (mevzuat.gov.tr metninden)
BASLIK_ELLE = {("5237", "191"): "Kullanmak için uyuşturucu veya uyarıcı madde satın almak, kabul etmek, bulundurmak ya da kullanmak",
               ("5237", "192"): "Etkin pişmanlık"}
MADDE = re.compile(r"^(Geçici\s+|Ek\s+)?(?:Madde|MADDE)\s+(\d+(?:/[A-Z])?)\s*[-–]", re.M | re.I)
BASLIK_GIBI = lambda s: 0 < len(s.strip()) <= 110 and not re.match(r"^\s*(\(|[a-zçğıöşü]\)|\d)", s) \
    and not s.rstrip().endswith((".", ";", ","))


def duz_metin(sayfa: str) -> str:
    """Metin; trafilatura tablo içindeki <p>'leri tek satıra katarsa (yönetmelikler) <p> başına satır."""
    metin = trafilatura.extract(sayfa, favor_recall=True) or ""
    if len(MADDE.findall(metin)) >= 2:
        return metin
    govde = re.sub(r"(?is)<(script|style)\b.*?</\1>", "", sayfa)
    satirlar = (re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", p))).strip()
                for p in re.split(r"(?i)</p\s*>", govde))
    return "\n".join(s for s in satirlar if s)


def maddeler(metin: str):
    """(numara, başlık, gövde) — başlık, «Madde N –» satırından önceki satırdır."""
    satirlar = metin.split("\n")
    idx = [i for i, s in enumerate(satirlar) if MADDE.match(s)]
    for k, i in enumerate(idx):
        son = len(satirlar)
        if k + 1 < len(idx):                                            # sonraki maddenin başlık satırı (varsa) hariç
            j = idx[k + 1]
            son = j - 1 if BASLIK_GIBI(satirlar[j - 1]) else j
        m = MADDE.match(satirlar[i])
        if m.group(1):                                                  # geçici / ek madde: alınmaz
            continue
        no = m.group(2)
        baslik = re.sub(r"\[\d+\]", "", satirlar[i - 1]).strip() if i > 0 and BASLIK_GIBI(satirlar[i - 1]) else ""
        govde = "\n".join(satirlar[i:son]).strip()
        govde = re.split(r"\n[A-ZÇĞİÖŞÜ]+ BÖLÜM\n", govde + "\n")[0].strip()   # sonraki bölüm başlığı
        govde = re.sub(r"\[\d+\]", "", govde)                           # dipnot işaretleri
        govde = re.sub(r"(?<=[a-zçğıöşü.])\d{2,3}(?=\s|$)", "", govde)   # «artırılır.87» gibi yapışık dipnot
        yield no, baslik, govde


def main() -> None:
    belgeler = []
    with httpx.Client(headers={"User-Agent": AJAN}, timeout=60) as c:
        for no, tur, tertip, ad, secim, turler in KANUNLAR:
            url = (f"https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatTur={tur}"
                   f"&MevzuatNo={no}&MevzuatTertip={tertip}")
            r = c.get(url)
            r.raise_for_status()
            time.sleep(1)
            metin = duz_metin(r.text)
            n = 0
            for mno, baslik, govde in maddeler(metin):
                if secim and mno not in secim:
                    continue
                baslik = BASLIK_ELLE.get((no, mno), baslik)
                ilk = govde.split("\n", 1)[0]
                if re.search(r"\((Mülga|Yürürlükten kaldırıl)", ilk, re.I) and len(govde) < 400:
                    continue
                if re.search(r"Bu Kanun (yayımı tarihinde|hükümlerini)", ilk) or baslik in ("Yürürlük", "Yürütme"):
                    continue
                if len(govde) < 80:
                    continue
                sha = hashlib.sha256(govde.encode()).hexdigest()
                belgeler.append({
                    "belge_id": f"mevzuat-{no}-m{mno.lower()}", "kaynak": "mevzuat", "kurum": f"Mevzuat — {ad}",
                    "url": f"https://www.mevzuat.gov.tr/mevzuat?MevzuatNo={no}&MevzuatTur={tur}&MevzuatTertip={tertip}#m{mno}",
                    "baslik": f"{ad} — Madde {mno}" + (f": {baslik}" if baslik else ""),
                    "lisans_durumu": "fsek-m31-serbest", "katman": "A", "tur": turler,
                    "alinma": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "http_last_modified": r.headers.get("last-modified"), "http_etag": r.headers.get("etag"),
                    "content_sha256": sha, "karakter": len(govde), "metin": govde})
                n += 1
            print(f"{ad}: {n} madde")
    METIN.write_text("".join(json.dumps(b, ensure_ascii=False) + "\n" for b in belgeler), encoding="utf-8")
    MANIFEST.write_text("".join(json.dumps({k: v for k, v in b.items() if k != "metin"}, ensure_ascii=False) + "\n"
                                for b in belgeler), encoding="utf-8")


if __name__ == "__main__":
    main()
