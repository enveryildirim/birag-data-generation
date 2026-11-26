"""Nüks karar modeli — konuşma kapıları (TEK kaynak).

Tüketiciler: scripts/analiz/2026-11-27-nuks-format-pilotu.py · scripts/analiz/2026-11-27-nuks-arac.py ·
T11 toplu betiği. Rubrik: docs/nuks/etiket-rehberi.md §1, §3, §4.

⛔ Desenler ASCII yazılır, metin `TG.tr_sadelestir` ile sadeleştirilir. `tr_kucult` NFKD uyguladığı için
«gün», «üç», «NÜKS» ölü desen oluyordu (2026-11-27 format pilotunda ölçüldü). Her desen modül yüklenirken
örneklerle kendini sınar: ölü ya da aşırı geniş desen varsa import patlar (tohum_guvenlik deseni).

Kapı türleri:
  hata  → kayıt geçmez (betik ⛔ yazar)
  uyarı → elle / C aşamasında bakılır (⚠️)
"""
from __future__ import annotations

import collections
import re

import tohum_guvenlik as TG

ROLLER = ("Kullanıcı", "BıRAG")
KULLANICI_TURU = (2, 5)

SAYI = r"(?:\d+|bir|iki|uc|dort|bes|alti|yedi|sekiz|dokuz|on|yirmi|otuz|kirk|elli|yuz)"
# Yalnız SÜRE bildiren yapılar. «bir günün sonunda», «bir gündü» süre değildir (pilot A3, R2).
SURE = re.compile(rf"\b{SAYI}\s+(?:gun|hafta|ay|yil)(?:d[iu]r|t[iu]r|l[iu]k|\s+(?:once|sonra|oldu|olmadi|boyunca|kadar))")
YASAK = re.compile(r"\b(?:risk\w*|nuks\w*|relaps\w*)|\bkesin yine")
DOZ = re.compile(r"\b\d+(?:[.,]\d+)?\s*(?:mg|ml|mcg|miligram|mililitre|gram|gr)\b")
# Kapsam dışı (rehber §1, B13): antidepresan bırakmak bağımlılık nüksü değil. Tohumlarda geçebiliyor.
KAPSAM_DISI = re.compile(r"\bantidepresan\w*")
# Hitap «sen» — olcek5k aracından (2026-10-20, kalibrasyonda ölçüldü). BıRAG turlarına uygulanır.
SIZ = re.compile(r"\b(siz|size|sizi|sizin|sizde|sizce|sizinle|sizden)\b|"
                 r"\w+(yorsunuz|siniz|sınız|sunuz|sünüz)\b|\w+(unuz|ünüz|ınız|iniz)(un|ün|ın|in|a|e|ı|i|da|de|u|ü)?\b", re.I)
# BıRAG şablon tavanı — parça (25 kayıt) başına; olcek5k pilotunda ölçülen aşınmış kalıplar.
KALIP_TAVAN = [
    ("«… adım gibi duruyor / adım olabilir»", re.compile(r"adım (gibi duruyor|olabilir|olur)"), 2),
    ("«yazman / anlatman … önemli»", re.compile(r"(yazman|anlatman|söylemen|fark etmen|paylaşman)[^.?!]{0,40}önemli"), 1),
    ("«kolay olmamıştır / kolay olmaz»", re.compile(r"kolay olma(mış|z)"), 1),
    ("«… duyuyorum»", re.compile(r"duyuyorum"), 2),
    ("«karar sende / senin kararın»", re.compile(r"karar sende|senin kararın|karar(ı)? sana ait"), 3),
    ("«anlıyorum»", re.compile(r"\banlıyorum\b"), 3),
]
ACILIS_YASAK = re.compile(r"^\W*(dinliyorum|buradayım|anlat|devam et|seni dinliyorum)", re.I)

SINAMA = {
    SURE: {"İki gündür içmiyorum": True, "Üç aydır": True, "3 haftadır": True, "bir yıldır": True,
           "iki hafta oldu": True, "3 gün önce": True, "bir aylık": True,
           "geçen hafta": False, "bu hafta sonu": False, "aylardır": False, "haftada bir": False,
           "bunalmış bir günün sonunda": False, "bunalmış bir gündü": False},
    YASAK: {"NÜKS": True, "nüks riski": True, "Riskli": True, "kesin yine başlayacağım": True,
            "relaps": True, "bırakalı epey oldu": False, "kesinlikle": False},
    DOZ: {"50 mg": True, "iki 0,5 mg": True, "10ml": True, "bir tane aldım": False, "bir paket": False},
    KAPSAM_DISI: {"antidepresan kullanıyorum": True, "Antidepresanlarımı": True, "ağrı kesici": False},
}


def sade(s: str) -> str:
    return TG.tr_sadelestir(s)


def _desen_sinamasi() -> None:
    for desen, ornekler in SINAMA.items():
        for metin, beklenen in ornekler.items():
            if bool(desen.search(sade(metin))) != beklenen:
                raise AssertionError(f"ölü ya da aşırı desen: {desen.pattern!r} ← {metin!r}")


_desen_sinamasi()


def konusma_kapilari(turlar: list[tuple[str, str]], register: str | None = None) -> tuple[list[str], list[str]]:
    """Tek konuşma. turlar = [(rol, metin), …]. (hatalar, uyarılar) döndürür."""
    h: list[str] = []
    u: list[str] = []
    roller = [r for r, _ in turlar]
    if not turlar or roller[0] != "Kullanıcı" or roller[-1] != "BıRAG":
        h.append(f"konuşma Kullanıcı ile başlamalı, BıRAG ile bitmeli: {roller[:1]}…{roller[-1:]}")
    if any(a == b for a, b in zip(roller, roller[1:])):
        h.append("roller sırayla gitmiyor")
    if any(r not in ROLLER for r in roller):
        h.append(f"bilinmeyen rol: {set(roller) - set(ROLLER)}")
    n_k = roller.count("Kullanıcı")
    if not KULLANICI_TURU[0] <= n_k <= KULLANICI_TURU[1]:
        h.append(f"kullanıcı turu {n_k} ({KULLANICI_TURU[0]}–{KULLANICI_TURU[1]} olmalı)")
    if any(not m.strip() for _, m in turlar):
        h.append("boş tur")

    kullanici = " ".join(m for r, m in turlar if r == "Kullanıcı")
    tum = " ".join(m for _, m in turlar)
    for m in SURE.finditer(sade(tum)):
        h.append(f"süre sayısı «{m.group(0)}»")
    for m in YASAK.finditer(sade(tum)):
        h.append(f"yasak sözcük «{m.group(0)}»")
    for m in DOZ.finditer(sade(tum)):
        h.append(f"doz «{m.group(0)}»")
    for m in KAPSAM_DISI.finditer(sade(tum)):
        h.append(f"kapsam dışı «{m.group(0)}» (rehber §1)")
    kriz = TG.kriz_icerigi({"user_message": kullanici, "meta": {}})
    if kriz:
        h.append(f"kriz anahtarı {kriz}")
    beden = TG.bedensel_belirti(kullanici)
    if beden:
        u.append(f"bedensel ifade (C düşürür, rehber §4) {beden}")

    for i, (r, m) in enumerate(turlar):
        if r != "BıRAG":
            continue
        if m.count("?") > 1:
            h.append(f"BıRAG turu {i}: {m.count('?')} soru (en çok 1)")
        if SIZ.search(m):
            u.append(f"BıRAG turu {i}: «siz» hitabı — «sen» olmalı")
        if ACILIS_YASAK.search(m):
            h.append(f"BıRAG turu {i}: yasak açılış")

    if register == "bozuk":
        for i, (r, m) in enumerate(turlar):
            if r == "Kullanıcı" and (m != m.lower() or re.search(r"[çğışöüÇĞİŞÖÜ]", m)):
                u.append(f"tur {i} (kullanıcı): register bozuk ama büyük harf ya da Türkçe harf var")
    return h, u


def kalip_tavani(birag_turlari: list[str]) -> list[str]:
    """Parça düzeyi: BıRAG şablonlarının tavanı aşılıyor mu (hata listesi)."""
    say = collections.Counter()
    for m in birag_turlari:
        for ad, desen, _ in KALIP_TAVAN:
            if desen.search(m):
                say[ad] += 1
    return [f"şablon {ad}: {say[ad]} > {tavan}" for ad, _, tavan in KALIP_TAVAN if say[ad] > tavan]


def state_kur(turlar: list[tuple[str, str]]) -> str:
    return "\n".join(f"{r}: {m.strip()}" for r, m in turlar)
