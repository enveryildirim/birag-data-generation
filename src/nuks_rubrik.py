"""Nüks riski karar modeli — gizli profil → `gold` (deterministik).

Rubrik: docs/nuks/etiket-rehberi.md (v2) · Parametreler: configs/nuks-taxonomy.yaml (v2)
Sorular: configs/nuks-questions.json (v2) · Testler: tests/test_nuks_rubrik.py

Profil düz bir sözlüktür:

    {"bagimlilik_turu": "alkol", "evre": "erken",
     "yakin_kayma": True, "hedeften_vazgecme": False,
     "istek": "belirgin", "oz_yeterlik": "orta",
     "olumsuz_duygu": True, "izolasyon": False, "rutin_bozulmasi": False,
     "ipucu_erisim": False, "surdurme_konusmasi": False, "izin_verici_dusunce": False,
     "bas_etme": "kismi", "ayiklik_destegi": True, "yardim_bagi": False,
     "tetikleyici": "sosyal"}          # tetikleyici puana girmez

`gold(profil)` Unsloth FastDecisionModel'in beklediği biçimi döndürür: `relapse_risk` soft
({"label", "probabilities"}; score anahtarları "0".."2"), diğer üç soru hard.

Komutlar:
    uv run python src/nuks_rubrik.py kontrol   # tüm profil uzayında tutarlılık özeti
    uv run python src/nuks_rubrik.py ornek     # örnek profil ve gold
    uv run python src/nuks_rubrik.py kilit     # rubriği dondurur: configs/nuks-rubrik-kilit.json
"""
from __future__ import annotations

import hashlib
import itertools
import json
import subprocess
import sys
from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from pathlib import Path

import yaml

KOK = Path(__file__).resolve().parents[1]
TAXONOMY = KOK / "configs/nuks-taxonomy.yaml"
SORULAR = KOK / "configs/nuks-questions.json"
REHBER = KOK / "docs/nuks/etiket-rehberi.md"
KILIT = KOK / "configs/nuks-rubrik-kilit.json"
KILITLI_DOSYALAR = (TAXONOMY, SORULAR, REHBER, Path(__file__).resolve())

DUZEYLER = ("dusuk", "orta", "yuksek")       # relapse_risk 0 / 1 / 2


class ProfilHatasi(ValueError):
    """Profil sözlüğe ya da uyumluluk kısıtlarına (U1–U4) uymuyor."""


# ── Parametreler ─────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class Rubrik:
    turler: tuple
    evre_agirlik: dict
    kayma_agirlik: float
    vazgecme_agirlik: float
    istek_duzey: tuple
    istek_agirlik: tuple
    oz_duzey: tuple
    oz_agirlik: tuple
    orta: tuple
    orta_agirlik: float
    bas_etme_duzey: tuple
    bas_etme_agirlik: tuple
    koruyucu: tuple
    koruyucu_agirlik: float
    esikler: tuple
    eps_max: float
    genislik: float
    tetikleyici_ture_gore: dict
    zor_ornek: dict
    taban: float = 2.25          # K1: eşiğin 0.25 üstü
    tavan: float = 4.75          # K2: eşiğin 0.25 altı


@lru_cache(maxsize=None)
def yukle(yol: str | None = None) -> Rubrik:
    t = yaml.safe_load(Path(yol or TAXONOMY).read_text(encoding="utf-8"))
    g = t["guclu"]
    return Rubrik(
        turler=tuple(t["bagimlilik_turu"]),
        evre_agirlik={k: float(v["agirlik"]) for k, v in t["evre"].items()},
        kayma_agirlik=float(g["yakin_kayma"]["agirlik"]),
        vazgecme_agirlik=float(g["hedeften_vazgecme"]["agirlik"]),
        istek_duzey=tuple(g["istek"]["duzeyler"]),
        istek_agirlik=tuple(float(x) for x in g["istek"]["agirlik"]),
        oz_duzey=tuple(g["oz_yeterlik"]["duzeyler"]),
        oz_agirlik=tuple(float(x) for x in g["oz_yeterlik"]["agirlik"]),
        orta=tuple(t["orta"]),
        orta_agirlik=float(t["orta_agirlik"]),
        bas_etme_duzey=tuple(t["bas_etme"]["duzeyler"]),
        bas_etme_agirlik=tuple(float(x) for x in t["bas_etme"]["agirlik"]),
        koruyucu=tuple(t["koruyucu"]),
        koruyucu_agirlik=float(t["koruyucu_agirlik"]),
        esikler=tuple(float(x) for x in t["esikler"]),
        eps_max=float(t["soft"]["eps_max"]),
        genislik=float(t["soft"]["genislik"]),
        tetikleyici_ture_gore={k: tuple(v) for k, v in t["tetikleyici"]["ture_gore"].items()},
        zor_ornek={k: v for k, v in t["zor_ornek"].items() if isinstance(v, dict)},
    )


# ── Doğrulama ────────────────────────────────────────────────────────────────
def dogrula(p: dict, rb: Rubrik | None = None) -> list[str]:
    """Hata listesi; boşsa profil geçerli. Sözlük + U1–U4 + tür/tetikleyici + zor kalıp."""
    rb = rb or yukle()
    h: list[str] = []
    beklenen = {"bagimlilik_turu", "evre", "yakin_kayma", "hedeften_vazgecme", "istek",
                "oz_yeterlik", "bas_etme", *rb.orta, *rb.koruyucu}
    eksik = beklenen - p.keys()
    if eksik:
        return [f"eksik alan: {sorted(eksik)}"]

    def secim(alan, izinli):
        if p[alan] not in izinli:
            h.append(f"{alan}={p[alan]!r} izinli değil {izinli}")

    secim("bagimlilik_turu", rb.turler)
    secim("evre", tuple(rb.evre_agirlik))
    secim("istek", rb.istek_duzey)
    secim("oz_yeterlik", rb.oz_duzey)
    secim("bas_etme", rb.bas_etme_duzey)
    for alan in ("yakin_kayma", "hedeften_vazgecme", *rb.orta, *rb.koruyucu):
        if not isinstance(p[alan], bool):
            h.append(f"{alan} bool olmalı")
    if h:
        return h
    if p["hedeften_vazgecme"] and not (p["yakin_kayma"] and p["oz_yeterlik"] != "yuksek"):
        h.append("U1: hedeften_vazgecme ⇒ yakin_kayma ∧ oz_yeterlik ≠ yuksek")
    if p["istek"] == "cok_guclu" and p["oz_yeterlik"] == "yuksek":
        h.append("U2: istek = cok_guclu ⇒ oz_yeterlik ≠ yuksek")
    if p["izolasyon"] and p["ayiklik_destegi"]:
        h.append("U3: izolasyon ve ayiklik_destegi birlikte olmaz")
    if p["surdurme_konusmasi"] and p["oz_yeterlik"] == "yuksek":
        h.append("U4: surdurme_konusmasi ⇒ oz_yeterlik ≠ yuksek")
    tet = p.get("tetikleyici")
    if tet is not None and tet not in rb.tetikleyici_ture_gore[p["bagimlilik_turu"]]:
        h.append(f"tetikleyici {tet!r} {p['bagimlilik_turu']} için izinli değil")
    kalip = p.get("zor_ornek")
    if kalip is not None:
        if kalip not in rb.zor_ornek:
            h.append(f"zor_ornek {kalip!r} tanımsız")
        else:
            if not kalip_uyar(p, kalip, rb):
                h.append(f"zor_ornek {kalip} kısıtlarına uymuyor")
            if p["bagimlilik_turu"] in rb.zor_ornek[kalip].get("turler_haric", ()):
                h.append(f"zor_ornek {kalip} {p['bagimlilik_turu']} için kullanılmaz")
    return h


def kalip_uyar(p: dict, kalip: str, rb: Rubrik | None = None) -> bool:
    rb = rb or yukle()
    kisit = rb.zor_ornek[kalip]["kisit"]
    orta_say = sum(p[k] for k in rb.orta)
    for alan, deger in kisit.items():
        if alan == "orta_en_cok":
            if orta_say > deger:
                return False
        elif alan == "orta_en_az":
            if orta_say < deger:
                return False
        elif isinstance(deger, list):
            if p[alan] not in deger:
                return False
        elif p[alan] != deger:
            return False
    return True


# ── Puan ─────────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class Puan:
    ham: float               # kurallardan önce R
    r: float                 # K1/K2 sonrası R
    duzey: int               # 0 düşük · 1 orta · 2 yüksek
    dusuk_yasak: bool        # K1
    yuksek_yasak: bool       # K2
    olasilik: tuple          # soft gold (düşük, orta, yüksek)


def guclu_sinyal(p: dict, rb: Rubrik) -> bool:
    return (p["yakin_kayma"]
            or rb.istek_duzey.index(p["istek"]) >= rb.istek_duzey.index("belirgin")
            or p["oz_yeterlik"] == "dusuk"
            or p["izin_verici_dusunce"])


def puan(p: dict, rb: Rubrik | None = None) -> Puan:
    rb = rb or yukle()
    hatalar = dogrula(p, rb)
    if hatalar:
        raise ProfilHatasi("; ".join(hatalar))
    r = rb.evre_agirlik[p["evre"]]
    r += rb.kayma_agirlik * p["yakin_kayma"] + rb.vazgecme_agirlik * p["hedeften_vazgecme"]
    r += rb.istek_agirlik[rb.istek_duzey.index(p["istek"])]
    r += rb.oz_agirlik[rb.oz_duzey.index(p["oz_yeterlik"])]
    r += rb.orta_agirlik * sum(p[k] for k in rb.orta)
    r += rb.bas_etme_agirlik[rb.bas_etme_duzey.index(p["bas_etme"])]
    r += rb.koruyucu_agirlik * sum(p[k] for k in rb.koruyucu)
    ham = r
    dusuk_yasak = bool(p["yakin_kayma"])               # K1
    yuksek_yasak = not guclu_sinyal(p, rb)             # K2
    if dusuk_yasak:
        r = max(r, rb.taban)
    if yuksek_yasak:
        r = min(r, rb.tavan)
    t1, t2 = rb.esikler
    duzey = 0 if r < t1 else (1 if r < t2 else 2)

    # Soft gold — rehber §7
    aralik = ((float("-inf"), t1), (t1, t2), (t2, float("inf")))[duzey]
    adaylar = []
    if duzey > 0:
        adaylar.append((r - aralik[0], duzey - 1))
    if duzey < 2:
        adaylar.append((aralik[1] - r, duzey + 1))
    d, komsu = min(adaylar)
    eps = rb.eps_max * max(0.0, 1.0 - d / rb.genislik)
    if (komsu == 0 and dusuk_yasak) or (komsu == 2 and yuksek_yasak):
        eps = 0.0
    olas = [0.0, 0.0, 0.0]
    olas[duzey] = round(1.0 - eps, 6)
    olas[komsu] = round(olas[komsu] + eps, 6)
    return Puan(ham, r, duzey, dusuk_yasak, yuksek_yasak, tuple(olas))


def gold(p: dict, rb: Rubrik | None = None) -> dict:
    """Unsloth `gold` sözlüğü: relapse_risk soft, diğerleri hard."""
    rb = rb or yukle()
    pu = puan(p, rb)
    return {
        "relapse_risk": {"label": str(pu.duzey),
                         "probabilities": {str(i): v for i, v in enumerate(pu.olasilik)}},
        "recent_lapse": bool(p["yakin_kayma"]),
        "craving_level": rb.istek_duzey.index(p["istek"]),
        "self_efficacy": rb.oz_duzey.index(p["oz_yeterlik"]),
    }


# ── Profil uzayı ─────────────────────────────────────────────────────────────
def tum_profiller(rb: Rubrik | None = None, tur: str = "alkol"):
    """Puanı etkileyen bütün alanların her geçerli birleşimi (tür ve tetikleyici sabit)."""
    rb = rb or yukle()
    alanlar = ["evre", "yakin_kayma", "hedeften_vazgecme", "istek", "oz_yeterlik",
               *rb.orta, "bas_etme", *rb.koruyucu]
    alanlar_deger = [tuple(rb.evre_agirlik), (False, True), (False, True), rb.istek_duzey,
                     rb.oz_duzey, *[(False, True)] * len(rb.orta), rb.bas_etme_duzey,
                     *[(False, True)] * len(rb.koruyucu)]
    for degerler in itertools.product(*alanlar_deger):
        p = {"bagimlilik_turu": tur, **dict(zip(alanlar, degerler))}
        if not dogrula(p, rb):
            yield p


# ── Kilit ────────────────────────────────────────────────────────────────────
def sha16(yol: Path) -> str:
    return hashlib.sha256(yol.read_bytes()).hexdigest()[:16]


def kilit_yaz() -> dict:
    rev = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=KOK,
                         capture_output=True, text=True).stdout.strip()
    kayit = {
        "tarih": date.today().isoformat(),
        "git_rev_onceki": rev,
        "not": "Rubrik donduruldu. Üretim betikleri (T8+) bu SHA'ları doğrular; dosya değişirse "
               "sürüm atlar ve kilit yeniden yazılır.",
        "dosyalar": {str(y.relative_to(KOK)): sha16(y) for y in KILITLI_DOSYALAR},
    }
    KILIT.write_text(json.dumps(kayit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return kayit


def kilit_dogrula() -> list[str]:
    """Kilitli dosyalardan değişenlerin listesi (boşsa rubrik dondurulduğu gibi)."""
    kayit = json.loads(KILIT.read_text(encoding="utf-8"))
    return [yol for yol, sha in kayit["dosyalar"].items() if sha16(KOK / yol) != sha]


# ── CLI ──────────────────────────────────────────────────────────────────────
def _kontrol() -> None:
    from collections import Counter
    rb = yukle()
    say, kaymasiz_yuksek, yuksek = Counter(), 0, 0
    profiller = list(tum_profiller(rb))
    for p in profiller:
        pu = puan(p, rb)
        say[pu.duzey] += 1
        if pu.duzey == 2:
            yuksek += 1
            kaymasiz_yuksek += not p["yakin_kayma"]
    n = len(profiller)
    print(f"geçerli profil (tür sabit): {n:,}")
    print("düzey (eşit ağırlıklı sayım, örnekleme dağılımı DEĞİL):",
          {DUZEYLER[k]: f"%{v / n * 100:.1f}" for k, v in sorted(say.items())})
    print(f"yüksek içinde kaymasız: %{kaymasiz_yuksek / yuksek * 100:.1f}")
    for kalip, tanim in rb.zor_ornek.items():
        uyan = [p for p in profiller if kalip_uyar(p, kalip, rb)]
        hedef = DUZEYLER.index(tanim["beklenen"])
        tutan = sum(puan(p, rb).duzey == hedef for p in uyan)
        print(f"{kalip}: {len(uyan)} profil, beklenen düzey %{tutan / len(uyan) * 100:.1f}")


def _ornek() -> None:
    p = {"bagimlilik_turu": "alkol", "evre": "erken", "yakin_kayma": True,
         "hedeften_vazgecme": False, "istek": "hafif", "oz_yeterlik": "orta",
         "olumsuz_duygu": False, "izolasyon": False, "rutin_bozulmasi": False,
         "ipucu_erisim": False, "surdurme_konusmasi": False, "izin_verici_dusunce": False,
         "bas_etme": "aktif", "ayiklik_destegi": True, "yardim_bagi": False,
         "tetikleyici": "sosyal"}
    print(json.dumps({"profil": p, "puan": puan(p).__dict__, "gold": gold(p)},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    komut = sys.argv[1] if len(sys.argv) > 1 else "kontrol"
    if komut == "kontrol":
        _kontrol()
    elif komut == "ornek":
        _ornek()
    elif komut == "kilit":
        print(json.dumps(kilit_yaz(), ensure_ascii=False, indent=2))
    else:
        sys.exit(f"bilinmeyen komut: {komut} (kontrol | ornek | kilit)")
