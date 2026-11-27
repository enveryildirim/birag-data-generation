#!/usr/bin/env python3
"""Nüks karar modeli — tasarım matrisi (T8, plan §4 · taxonomy §11–§12).

Çıktı:
  data/plan/nuks.jsonl           3.000 satır, 120 parça × 25 — gizli profil + gold + yüzey + tohum + bölme
  data/plan/nuks-kontrast.jsonl  100 satır, 4 parça (121–124) — test kayıtlarından tek faktör değişimi (D)
  reports/analiz/2026-11-27-nuks-plan.md  dağılım raporu

Yöntem:
  · Hedef düzey ÖNCE seçilir (1000/1000/1000), tür her düzeyde eşit (200).
  · Kayma kotası: düşük 0 (K1) · orta %35 · yüksek %55 ⇒ toplam %30, yüksek içinde kaymasız %45 (≥ %40, taxonomy §12).
  · Zor örnek ~%20: Z1 120 (düşük) · Z2 100 (yüksek, kaymasız) · Z3 100 (orta, tütün hariç) · Z4 100 (yüksek, kaymalı)
    + yüzey kalıbı N1 90 · N2 90 (kaymasız satırlar).
  · Profil, hedef hücreye uyana kadar önsel dağılımdan çekilir (ret örneklemesi); gold nuks_rubrik'ten.
  · Uzunluk, kullanıcı turu ve register düzeyden BAĞIMSIZ (B12).
  · Tetikleyici puana girmez; kabul edilen profille UYUMLU olanlardan çekilir (TETIK_GEREKTIRIR, T9 pilotu).
  · Tohum: kriz içermeyen, antidepresan olmayan seeds.v2 kaydı; yalnız ÜSLUP çapası (A brifi).
  · Bölme tohuma göre gruplu (aynı tohum iki tarafa düşmez): test ~%17 · calibration ~%10 · train ~%73.
  · Rubrik kilidi bozuksa betik durur. Tohum sabit ⇒ çıktı deterministik.

    uv run python scripts/analiz/2026-11-27-nuks-plan.py
"""
from __future__ import annotations

import collections
import hashlib
import json
import random
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "src"))
import nuks_rubrik as NR  # noqa: E402
import tohum_guvenlik as TG  # noqa: E402

HAVUZ = KOK / "data/seeds.v2.jsonl"
PLAN = KOK / "data/plan/nuks.jsonl"
KONTRAST = KOK / "data/plan/nuks-kontrast.jsonl"
RAPOR = KOK / "reports/analiz/2026-11-27-nuks-plan.md"
TOHUM = 20261127
PARCA = 25
N_DUZEY = 1000
KAYMA_PAYI = {0: 0.0, 1: 0.35, 2: 0.55}
ZOR = {  # kalıp: (düzey, kayma, adet, hariç türler)
    "Z1_guclu_istek_guclu_koruma": (0, False, 120, ()),
    "Z2_sessiz_risk": (2, False, 100, ()),
    "Z3_kayma_toparlanma": (1, True, 100, ("tutun",)),
    "Z4_kayma_vazgecme": (2, True, 100, ()),
}
YUZEY_KALIBI = {"N1_birakma_oncesi_kullanim": 90, "N2_kil_payi": 90}
BOLME_PAYI = {"test": 0.17, "calibration": 0.10, "train": 0.73}
# T9 pilotu (2026-11-27): bir faktörü ANLATAN tetikleyici, o faktör profilde yoksa seçilemez. v1 planda tetikleyici
# faktörlerden bağımsız çekiliyordu; 1.083 satırda (%36) A, gold'da «yok» olan faktörü metne taşımak zorunda kaldı.
# sosyal ve para da ipucu/erişimdir — rehber §3b örnekleri «eski arkadaşlar yine çağırdı», «maaş yattı».
# stres / çatışma / can sıkıntısı serbest; olumsuz duygu yoksa OLAY olarak anlatılır (araç: profil_anlat).
TETIK_GEREKTIRIR = {"ipucu": "ipucu_erisim", "sosyal": "ipucu_erisim", "para": "ipucu_erisim",
                    "olumsuz_duygu": "olumsuz_duygu"}
N_KONTRAST = 100
REGISTER = (("duzgun", 0.75), ("bozuk", 0.25))
ONSEL = {"orta": 0.30, "ayiklik_destegi": 0.45, "yardim_bagi": 0.35, "hedeften_vazgecme": 0.35, "erken": 0.60}


def tohumlar() -> dict[str, list[dict]]:
    havuz = collections.defaultdict(list)
    for line in HAVUZ.read_text(encoding="utf-8").splitlines():
        t = json.loads(line)
        if TG.kriz_icerigi(t) or t["meta"]["bagimlilik_alt_turu"] == "antidepresan":
            continue
        havuz[t["meta"]["bagimlilik_turu"]].append(t)
    return havuz


def tetik_uygun(p: dict) -> bool:
    f = TETIK_GEREKTIRIR.get(p.get("tetikleyici"))
    return f is None or bool(p.get(f))


def profil_cek(rng: random.Random, rb, tur: str, duzey: int, kayma: bool, kalip: str | None) -> dict:
    tet = list(rb.tetikleyici_ture_gore[tur])
    if tur == "kumar":
        tet += ["para"]                       # hodgins2004retrospective: kumarda para baskın
    for _ in range(200_000):
        oz = rng.choice(rb.oz_duzey)
        p = {"bagimlilik_turu": tur,
             "evre": "erken" if rng.random() < ONSEL["erken"] else "surdurulen",
             "yakin_kayma": kayma,
             "hedeften_vazgecme": kayma and oz != "yuksek" and rng.random() < ONSEL["hedeften_vazgecme"],
             "istek": rng.choice(rb.istek_duzey),
             "oz_yeterlik": oz,
             **{k: rng.random() < ONSEL["orta"] for k in rb.orta},
             "bas_etme": rng.choice(rb.bas_etme_duzey),
             "ayiklik_destegi": rng.random() < ONSEL["ayiklik_destegi"],
             "yardim_bagi": rng.random() < ONSEL["yardim_bagi"]}
        if kalip:
            p["zor_ornek"] = kalip
        if NR.dogrula(p, rb):
            continue
        if kalip and not NR.kalip_uyar(p, kalip, rb):
            continue
        if NR.puan(p, rb).duzey == duzey:
            # tetikleyici puana girmez; kabul edilen profille uyumlu olanlardan çekilir («karisik» her zaman uyumlu)
            p["tetikleyici"] = rng.choice([t for t in tet if tetik_uygun({**p, "tetikleyici": t})])
            assert not NR.dogrula(p, rb)
            return p
    raise SystemExit(f"profil bulunamadı: {tur} düzey {duzey} kayma {kayma} kalıp {kalip}")


def hucreler(rng: random.Random, rb) -> list[dict]:
    """Her satır için hedef (düzey, tür, kayma, kalıp, yüzey kalıbı)."""
    satirlar = []
    for duzey in (0, 1, 2):
        for tur in rb.turler:
            n = N_DUZEY // len(rb.turler)
            n_kayma = round(n * KAYMA_PAYI[duzey])
            hucre = [{"duzey": duzey, "tur": tur, "kayma": i < n_kayma, "kalip": None, "yuzey_kalibi": None}
                     for i in range(n)]
            for kalip, (kd, kk, adet, haric) in ZOR.items():
                if kd != duzey or tur in haric:
                    continue
                turler = [t for t in rb.turler if t not in haric]
                pay = adet // len(turler) + (1 if turler.index(tur) < adet % len(turler) else 0)
                uygun = [h for h in hucre if h["kayma"] == kk and h["kalip"] is None]
                for h in uygun[:pay]:
                    h["kalip"] = kalip
            satirlar += hucre
    kaymasiz = [s for s in satirlar if not s["kayma"] and s["kalip"] is None]
    rng.shuffle(kaymasiz)
    i = 0
    for yk, adet in YUZEY_KALIBI.items():
        for s in kaymasiz[i:i + adet]:
            s["yuzey_kalibi"] = yk
        i += adet
    return satirlar


def bolme_ata(rng: random.Random, satirlar: list[dict]) -> None:
    """Tohuma göre gruplu, türe göre katmanlı bölme."""
    for tur in sorted({s["profil"]["bagimlilik_turu"] for s in satirlar}):
        grup = collections.defaultdict(list)
        for s in satirlar:
            if s["profil"]["bagimlilik_turu"] == tur:
                grup[s["tohum"]["seed_id"]].append(s)
        anahtar = sorted(grup)
        rng.shuffle(anahtar)
        toplam = sum(len(v) for v in grup.values())
        say = collections.Counter()
        for g in anahtar:
            eksik = {b: BOLME_PAYI[b] * toplam - say[b] for b in BOLME_PAYI}
            b = max(eksik, key=eksik.get)
            for s in grup[g]:
                s["bolme"] = b
            say[b] += len(grup[g])


DEGISIM_ADAY = [("yakin_kayma", True), ("olumsuz_duygu", None), ("izolasyon", None), ("rutin_bozulmasi", None),
                ("ipucu_erisim", None), ("surdurme_konusmasi", None), ("izin_verici_dusunce", None),
                ("ayiklik_destegi", None), ("yardim_bagi", None), ("istek", +1), ("istek", -1),
                ("oz_yeterlik", +1), ("oz_yeterlik", -1), ("bas_etme", +1), ("bas_etme", -1), ("evre", None)]
DEGISIM_TAVAN = 12   # tür başına çeşitlilik (Joshi & He 2022): tek bir değişim türü baskın olmasın


def degistir(p: dict, rb, alan: str, arg) -> dict | None:
    q = dict(p)
    q.pop("zor_ornek", None)
    if alan == "yakin_kayma":
        if p["yakin_kayma"]:
            return None
        q["yakin_kayma"] = True
    elif alan == "evre":
        q["evre"] = "surdurulen" if p["evre"] == "erken" else "erken"
    elif alan in ("istek", "oz_yeterlik", "bas_etme"):
        d = {"istek": rb.istek_duzey, "oz_yeterlik": rb.oz_duzey, "bas_etme": rb.bas_etme_duzey}[alan]
        i = d.index(p[alan]) + arg
        if not 0 <= i < len(d):
            return None
        q[alan] = d[i]
    else:
        q[alan] = not p[alan]
    return None if NR.dogrula(q, rb) or not tetik_uygun(q) else q


def n2_tasi(satirlar: list[dict]) -> None:
    """T10 (parça 4, sira 76): kıl payı (N2) — son anda vazgeçme — anlık bir istek ima eder; istek «yok» profilde
    metin gold'la çelişir (90 N2'nin 22'si). N2 etiketi aynı düzey ve türde, istek ≠ yok, kaymasız, kalıpsız bir
    satıra taşınır (önce aynı parçada). Profil ve gold DEĞİŞMEZ; ayrı rastgele akış ⇒ ana akış ve profiller korunur."""
    rng = random.Random(TOHUM + 2)
    duz = lambda s: s["gold"]["relapse_risk"]["label"]                       # noqa: E731
    uygun = lambda s: (s["yuzey"]["yuzey_kalibi"] is None and not s["profil"]["yakin_kayma"]   # noqa: E731
                       and s["profil"].get("zor_ornek") is None and s["profil"]["istek"] != "yok")
    for s in satirlar:
        if s["yuzey"]["yuzey_kalibi"] != "N2_kil_payi" or s["profil"]["istek"] != "yok":
            continue
        ayni = [t for t in satirlar if uygun(t) and duz(t) == duz(s)
                and t["profil"]["bagimlilik_turu"] == s["profil"]["bagimlilik_turu"]]
        aday = [t for t in ayni if t["parca"] == s["parca"]] or ayni
        hedef = rng.choice(aday)
        hedef["yuzey"]["yuzey_kalibi"], s["yuzey"]["yuzey_kalibi"] = "N2_kil_payi", None


YAZILMIS_SON_PARCA = 12      # plan v2.2 anında A'sı yazılmış son parça (T10 grup 1–3); bunlara dokunulmaz


def n2_ipucu_tasi(satirlar: list[dict]) -> int:
    """Plan v2.2 (T10 grup 3, A parça 8 sira 181): kıl payı — «aldım ama içmedim» (rehber §2a) — anlık erişim
    sahnesidir; profilde ipucu / erişim YOKKEN metin bu faktörü gösterir, gold göstermez (90 N2'nin 64'ü). Henüz
    yazılmamış parçalarda (> YAZILMIS_SON_PARCA) N2 etiketi aynı düzey ve türde, ipucu VAR, istek ≠ yok, kaymasız,
    kalıpsız bir satıra taşınır: önce aynı bölme ve parça, sonra aynı bölme, sonra herhangi. Profil, gold, tohum ve
    bölme DEĞİŞMEZ; ayrı rastgele akış. Yazılmış parçalardaki 7 N2 (ipucusuz 6) yerinde kalır. Taşınamayan sayısını
    döndürür."""
    rng = random.Random(TOHUM + 3)
    duz = lambda s: s["gold"]["relapse_risk"]["label"]                       # noqa: E731
    acik = lambda s: s["parca"] > YAZILMIS_SON_PARCA                          # noqa: E731
    uygun = lambda s: (acik(s) and s["yuzey"]["yuzey_kalibi"] is None and not s["profil"]["yakin_kayma"]  # noqa: E731
                       and s["profil"].get("zor_ornek") is None and s["profil"]["istek"] != "yok"
                       and s["profil"].get("ipucu_erisim"))
    kalan = 0
    for s in satirlar:
        if not acik(s) or s["yuzey"]["yuzey_kalibi"] != "N2_kil_payi" or s["profil"].get("ipucu_erisim"):
            continue
        ayni = [t for t in satirlar if uygun(t) and duz(t) == duz(s)
                and t["profil"]["bagimlilik_turu"] == s["profil"]["bagimlilik_turu"]]
        bolme = [t for t in ayni if t["bolme"] == s["bolme"]]
        aday = [t for t in bolme if t["parca"] == s["parca"]] or bolme or ayni
        if not aday:
            kalan += 1
            continue
        hedef = rng.choice(aday)
        hedef["yuzey"]["yuzey_kalibi"], s["yuzey"]["yuzey_kalibi"] = "N2_kil_payi", None
    return kalan


def kontrast_sec(rng: random.Random, rb, satirlar: list[dict]) -> list[dict]:
    aday = [s for s in satirlar if s["bolme"] == "test" and s["profil"].get("zor_ornek") is None
            and s["yuzey"]["yuzey_kalibi"] is None]
    rng.shuffle(aday)
    secilen, tur_say, duzey_say = [], collections.Counter(), collections.Counter()
    hedef_duzey = {0: 33, 1: 33, 2: 34}
    for s in aday:
        d0 = int(s["gold"]["relapse_risk"]["label"])
        if duzey_say[d0] >= hedef_duzey[d0]:
            continue
        secenek = []
        for alan, arg in DEGISIM_ADAY:
            ad = f"{alan}{'' if arg in (None, True) else ('+' if arg > 0 else '-')}"
            if tur_say[ad] >= DEGISIM_TAVAN:
                continue
            q = degistir(s["profil"], rb, alan, arg)
            if q is None:
                continue
            d1 = NR.puan(q, rb).duzey
            secenek.append((d1 != d0, rng.random(), ad, alan, q, d1))
        if not secenek:
            continue
        secenek.sort(key=lambda x: (not x[0], x[1]))          # düzey değiştiren değişim öncelikli
        _, _, ad, alan, q, d1 = secenek[0]
        tur_say[ad] += 1
        duzey_say[d0] += 1
        secilen.append({"kaynak_sira": s["sira"], "kaynak_id": s["id"], "degisim": ad, "alan": alan,
                        "eski": s["profil"][alan], "yeni": q[alan], "profil": q, "gold": NR.gold(q, rb),
                        "duzey_once": d0, "duzey_sonra": d1})
        if len(secilen) == N_KONTRAST:
            break
    if len(secilen) < N_KONTRAST:
        raise SystemExit(f"kontrast yetmedi: {len(secilen)}")
    for i, k in enumerate(secilen):
        k["sira"] = len(satirlar) + i + 1
        k["parca"] = 120 + i // PARCA + 1
        k["id"] = f"nuks-k{k['sira']:04d}"
    return secilen


def main() -> None:
    degisen = NR.kilit_dogrula()
    if degisen:
        raise SystemExit(f"rubrik kilidi bozuk, değişen: {degisen}")
    rb = NR.yukle()
    kilit = json.loads(NR.KILIT.read_text(encoding="utf-8"))["dosyalar"]
    rng = random.Random(TOHUM)
    havuz = tohumlar()
    for t in havuz.values():
        rng.shuffle(t)
    sira_tohum = collections.Counter()

    satirlar = []
    for h in hucreler(rng, rb):
        p = profil_cek(rng, rb, h["tur"], h["duzey"], h["kayma"], h["kalip"])
        tlist = havuz[h["tur"]]
        t = tlist[sira_tohum[h["tur"]] % len(tlist)]
        sira_tohum[h["tur"]] += 1
        satirlar.append({
            "profil": p,
            "gold": NR.gold(p, rb),
            "puan": NR.puan(p, rb).r,
            "yuzey": {"register": rng.choices(*zip(*REGISTER))[0],
                      "uzunluk": rng.choice(("kisa", "orta", "uzun")),
                      "kullanici_turu": rng.randint(2, 5),
                      "yuzey_kalibi": h["yuzey_kalibi"],
                      "alt_tur": t["meta"]["bagimlilik_alt_turu"],
                      "yas_grubu": t["meta"]["yas_grubu"],
                      "cinsiyet": t["meta"]["cinsiyet"]},
            "tohum": {"seed_id": t["seed_id"], "metin": t["user_message"]},
        })
    rng.shuffle(satirlar)
    for i, s in enumerate(satirlar):
        s["sira"] = i + 1
        s["parca"] = i // PARCA + 1
        s["id"] = f"nuks-{s['sira']:04d}"
    bolme_ata(rng, satirlar)
    n2_tasi(satirlar)
    n2_kalan = n2_ipucu_tasi(satirlar)
    print(f"plan v2.2: ipucusuz N2'den taşınamayan {n2_kalan}")
    kontrast = kontrast_sec(rng, rb, satirlar)

    PLAN.parent.mkdir(parents=True, exist_ok=True)
    alanlar = ("sira", "parca", "id", "bolme", "profil", "gold", "puan", "yuzey", "tohum")
    with PLAN.open("w", encoding="utf-8") as f:
        for s in satirlar:
            f.write(json.dumps({k: s[k] for k in alanlar} | {"rubrik_kilit": kilit}, ensure_ascii=False) + "\n")
    with KONTRAST.open("w", encoding="utf-8") as f:
        for k in kontrast:
            f.write(json.dumps(k | {"rubrik_kilit": kilit}, ensure_ascii=False) + "\n")
    rapor(satirlar, kontrast)


def _yuzde(c: collections.Counter, n: int) -> str:
    return " · ".join(f"{k} {v} (%{v / n * 100:.0f})" for k, v in sorted(c.items(), key=lambda x: str(x[0])))


def rapor(satirlar: list[dict], kontrast: list[dict]) -> None:
    n = len(satirlar)
    D = NR.DUZEYLER
    duz = lambda s: D[int(s["gold"]["relapse_risk"]["label"])]                       # noqa: E731
    c = collections.Counter
    yuksek = [s for s in satirlar if duz(s) == "yuksek"]
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()[:16]                 # noqa: E731
    satir = [
        "# Nüks karar modeli — tasarım matrisi (T8)", "",
        f"- Betik: `scripts/analiz/2026-11-27-nuks-plan.py` · tohum {TOHUM} · rubrik kilidi doğrulandı",
        f"- `data/plan/nuks.jsonl` sha256/16 `{sha(PLAN)}` · `data/plan/nuks-kontrast.jsonl` `{sha(KONTRAST)}`", "",
        f"## Plan: {n} satır, {max(s['parca'] for s in satirlar)} parça", "",
        f"- relapse_risk: {_yuzde(c(duz(s) for s in satirlar), n)}",
        f"- recent_lapse true: {sum(s['gold']['recent_lapse'] for s in satirlar)} (%{sum(s['gold']['recent_lapse'] for s in satirlar) / n * 100:.0f})",
        f"- yüksek içinde kaymasız: %{sum(not s['gold']['recent_lapse'] for s in yuksek) / len(yuksek) * 100:.0f}",
        f"- soft relapse_risk: {sum(max(s['gold']['relapse_risk']['probabilities'].values()) < 1 for s in satirlar)}",
        f"- craving_level: {_yuzde(c(s['gold']['craving_level'] for s in satirlar), n)}",
        f"- self_efficacy: {_yuzde(c(s['gold']['self_efficacy'] for s in satirlar), n)}",
        f"- tür: {_yuzde(c(s['profil']['bagimlilik_turu'] for s in satirlar), n)}",
        f"- evre: {_yuzde(c(s['profil']['evre'] for s in satirlar), n)}",
        f"- zor örnek: {_yuzde(c(s['profil'].get('zor_ornek') or '-' for s in satirlar), n)}",
        f"- yüzey kalıbı: {_yuzde(c(s['yuzey']['yuzey_kalibi'] or '-' for s in satirlar), n)}",
        f"- register: {_yuzde(c(s['yuzey']['register'] for s in satirlar), n)}",
        f"- kullanıcı turu: {_yuzde(c(s['yuzey']['kullanici_turu'] for s in satirlar), n)}",
        f"- tohum: {len({s['tohum']['seed_id'] for s in satirlar})} farklı",
        f"- tetikleyici: {_yuzde(c(s['profil']['tetikleyici'] for s in satirlar), n)}",
        f"- tetikleyici–faktör çelişkisi (T9): **{sum(not tetik_uygun(s['profil']) for s in satirlar)}** (0 olmalı)",
        "", "## Bölme (tohuma göre gruplu)", "",
        "| bölme | satır | düşük | orta | yüksek | kayma |", "|---|---|---|---|---|---|",
    ]
    for b in ("train", "calibration", "test"):
        bs = [s for s in satirlar if s["bolme"] == b]
        dc = c(duz(s) for s in bs)
        satir.append(f"| {b} | {len(bs)} | {dc['dusuk']} | {dc['orta']} | {dc['yuksek']} | "
                     f"{sum(s['gold']['recent_lapse'] for s in bs)} |")
    ortak = ({s["tohum"]["seed_id"] for s in satirlar if s["bolme"] == "test"}
             & {s["tohum"]["seed_id"] for s in satirlar if s["bolme"] != "test"})
    satir += ["", f"Test ile diğer bölmeler arasında ortak tohum: **{len(ortak)}** (0 olmalı)", "",
              "## Uzunluk düzeyden bağımsız mı (B12)", "",
              "| düzey | kısa | orta | uzun | ort. kullanıcı turu |", "|---|---|---|---|---|"]
    for d in D:
        ds = [s for s in satirlar if duz(s) == d]
        uc = c(s["yuzey"]["uzunluk"] for s in ds)
        satir.append(f"| {d} | {uc['kisa']} | {uc['orta']} | {uc['uzun']} | "
                     f"{sum(s['yuzey']['kullanici_turu'] for s in ds) / len(ds):.2f} |")
    satir += ["", f"## Kontrast (D): {len(kontrast)} çift, parça 121–124", "",
              f"- düzeyi değişen: {sum(k['duzey_once'] != k['duzey_sonra'] for k in kontrast)}",
              f"- değişim türü: {_yuzde(c(k['degisim'] for k in kontrast), len(kontrast))}",
              f"- kaynak düzey: {_yuzde(c(D[k['duzey_once']] for k in kontrast), len(kontrast))}", ""]
    RAPOR.write_text("\n".join(satir) + "\n", encoding="utf-8")
    print("\n".join(satir))


if __name__ == "__main__":
    main()
