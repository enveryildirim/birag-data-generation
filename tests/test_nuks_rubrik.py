"""src/nuks_rubrik.py testleri — rubrik v2 (docs/nuks/etiket-rehberi.md).

pytest gerekmez:  uv run python tests/test_nuks_rubrik.py
pytest ile de koşar (test_* işlevleri).

Kaynak: T4 incelemesinin sayısal kontrolleri (reports/analiz/2026-11-27-nuks-rubrik-incelemesi.md)
kalıcı teste dönüştürüldü.
"""
from __future__ import annotations

import json
import math
import sys
import traceback
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

import nuks_rubrik as NR  # noqa: E402

RB = NR.yukle()
PROFILLER = list(NR.tum_profiller(RB))
SORULAR = json.loads(NR.SORULAR.read_text(encoding="utf-8"))["questions"]


def _p(**degis) -> dict:
    """Temel profil: hiçbir risk ya da koruyucu yok, öz-yeterlik yüksek, baş etme kısmi."""
    p = {"bagimlilik_turu": "alkol", "evre": "erken", "yakin_kayma": False,
         "hedeften_vazgecme": False, "istek": "yok", "oz_yeterlik": "yuksek",
         **{k: False for k in RB.orta}, "bas_etme": "kismi",
         **{k: False for k in RB.koruyucu}}
    p.update(degis)
    return p


# ── 1. Parametre tutarlılığı ─────────────────────────────────────────────────
def test_agirlik_sirasi_B04():
    # yakın kayma > öz-yeterlik üstü ≥ istek üstü; baş etme salınımı = öz-yeterlik salınımı
    assert RB.kayma_agirlik > max(RB.oz_agirlik) >= max(RB.istek_agirlik)
    assert max(RB.bas_etme_agirlik) - min(RB.bas_etme_agirlik) == max(RB.oz_agirlik) - min(RB.oz_agirlik)


def test_duzeyler_monoton_sirali():
    assert list(RB.istek_agirlik) == sorted(RB.istek_agirlik)
    assert list(RB.oz_agirlik) == sorted(RB.oz_agirlik, reverse=True)       # düşük öz-yeterlik = risk
    assert list(RB.bas_etme_agirlik) == sorted(RB.bas_etme_agirlik, reverse=True)
    assert RB.evre_agirlik["surdurulen"] < RB.evre_agirlik["erken"]


def test_taban_tavan_aralik_icinde():
    t1, t2 = RB.esikler
    assert t1 < RB.taban < t2 and t1 < RB.tavan < t2


# ── 2. Sorular ↔ taxonomy ────────────────────────────────────────────────────
def test_soru_secenek_sayilari():
    assert len(SORULAR["relapse_risk"]["criteria"]) == len(NR.DUZEYLER)
    assert len(SORULAR["craving_level"]["criteria"]) == len(RB.istek_duzey)
    assert len(SORULAR["self_efficacy"]["criteria"]) == len(RB.oz_duzey)
    assert set(SORULAR["recent_lapse"]["criteria"]) == {"true", "false"}


def test_soru_secenek_sirasi_duzeylerle_ayni():
    # index 0 her zaman en düşük düzey; Türkçe metin bunu taşımalı
    bas = lambda s: s.split(":")[0].strip().lower()                      # noqa: E731
    assert [bas(c) for c in SORULAR["relapse_risk"]["criteria"]] == ["düşük", "orta", "yüksek"]
    assert [bas(c) for c in SORULAR["self_efficacy"]["criteria"]] == ["düşük", "orta", "yüksek"]
    assert [bas(c) for c in SORULAR["craving_level"]["criteria"]] == ["yok", "hafif", "belirgin", "çok güçlü"]


def test_soru_metninde_gun_ve_alinti_yok():
    import re
    metin = json.dumps(SORULAR, ensure_ascii=False)
    assert not re.search(r"\d+\s*(gün|hafta|ay)\b", metin), "zaman ufku yazılmaz (plan §2)"
    assert "'" not in metin, "seçenek metinleri anahtar kelime alıntılamaz (B11)"


# ── 3. Doğrulama ve kısıtlar ─────────────────────────────────────────────────
def test_U1_U4_reddedilir():
    assert NR.dogrula(_p(hedeften_vazgecme=True))                                    # kayma yok
    assert NR.dogrula(_p(yakin_kayma=True, hedeften_vazgecme=True, oz_yeterlik="yuksek"))
    assert NR.dogrula(_p(istek="cok_guclu", oz_yeterlik="yuksek"))                   # U2
    assert NR.dogrula(_p(izolasyon=True, ayiklik_destegi=True))                       # U3
    assert NR.dogrula(_p(surdurme_konusmasi=True, oz_yeterlik="yuksek"))             # U4
    assert not NR.dogrula(_p(yakin_kayma=True, hedeften_vazgecme=True, oz_yeterlik="orta"))


def test_bilinmeyen_deger_ve_eksik_alan():
    assert NR.dogrula(_p(istek="cok"))
    assert NR.dogrula(_p(bagimlilik_turu="madde"))
    p = _p(); del p["bas_etme"]
    assert NR.dogrula(p)
    try:
        NR.puan(_p(istek="cok"))
    except NR.ProfilHatasi:
        pass
    else:
        raise AssertionError("geçersiz profil puanlanmamalı")


def test_tetikleyici_ture_gore():
    assert not NR.dogrula(_p(bagimlilik_turu="kumar", tetikleyici="para"))
    assert NR.dogrula(_p(bagimlilik_turu="alkol", tetikleyici="para"))
    assert NR.dogrula(_p(bagimlilik_turu="tutun", tetikleyici="can_sikintisi"))


def test_Z3_tutunde_kullanilmaz_B16():
    z3 = _p(yakin_kayma=True, istek="hafif", oz_yeterlik="orta", bas_etme="aktif",
            ayiklik_destegi=True, zor_ornek="Z3_kayma_toparlanma")
    assert not NR.dogrula(z3)
    assert any("tutun" in h for h in NR.dogrula({**z3, "bagimlilik_turu": "tutun"}))


# ── 4. Rehberdeki örnekler ───────────────────────────────────────────────────
def test_rehber_soft_ornekleri_B02():
    # kaymasız R = 2.25 ⇒ {düşük 0.25, orta 0.75}
    kaymasiz = _p(istek="hafif", oz_yeterlik="orta", olumsuz_duygu=True, bas_etme="kismi",
                  izolasyon=False)                       # 0.5 + 1 + 1 = 2.5 → d=0.5 → eps=0.2
    pu = NR.puan(kaymasiz)
    assert pu.duzey == 1 and math.isclose(pu.r, 2.5)
    assert math.isclose(pu.olasilik[0], 0.2) and math.isclose(pu.olasilik[1], 0.8)
    # kaymalı, K1 tabanına çekilen profil ⇒ düşük olasılığı 0
    kaymali = _p(yakin_kayma=True, oz_yeterlik="yuksek", bas_etme="aktif",
                 ayiklik_destegi=True, yardim_bagi=True, evre="surdurulen")
    pu = NR.puan(kaymali)
    assert pu.ham < RB.esikler[0] and pu.r == RB.taban and pu.duzey == 1
    assert pu.olasilik == (0.0, 1.0, 0.0)


def test_K2_tavani():
    # güçlü sinyal yok, orta faktörler birikmiş ⇒ en çok orta, yüksek olasılığı 0
    p = _p(oz_yeterlik="orta", olumsuz_duygu=True, izolasyon=True, rutin_bozulmasi=True,
           ipucu_erisim=True, surdurme_konusmasi=True, bas_etme="zayif")
    pu = NR.puan(p)
    assert pu.ham >= RB.esikler[1] and pu.duzey == 1 and pu.olasilik[2] == 0.0
    # izin verici düşünce güçlü sinyaldir (B15)
    assert NR.puan({**p, "izin_verici_dusunce": True}).duzey == 2


# ── 5. Tüm profil uzayı ──────────────────────────────────────────────────────
def test_profil_uzayi_bos_degil():
    assert len(PROFILLER) > 10_000


def test_soft_gold_butun_ozellikler():
    for p in PROFILLER:
        pu = NR.puan(p, RB)
        ol = pu.olasilik
        assert math.isclose(sum(ol), 1.0, abs_tol=1e-6)
        assert max(range(3), key=lambda i: ol[i]) == pu.duzey, "argmax = hard"
        assert ol[pu.duzey] >= 1 - RB.eps_max - 1e-9
        assert sum(v > 0 for v in ol) <= 2
        if pu.duzey != 1:
            assert ol[2 - pu.duzey] == 0.0, "yalnız komşu düzeye kütle"
        if pu.dusuk_yasak:
            assert ol[0] == 0.0, "K1 yasak düzeyine kütle yok (B02)"
        if pu.yuksek_yasak:
            assert ol[2] == 0.0, "K2 yasak düzeyine kütle yok (B02)"


def test_monotonluk():
    """Tek bir faktör risk yönünde değişince düzey düşmez (plan §5b, D6)."""
    adimlar = [("yakin_kayma", True), ("hedeften_vazgecme", True), *[(k, True) for k in RB.orta]]
    ihlal = adim = 0
    for p in PROFILLER:
        d0 = NR.puan(p, RB).duzey
        adaylar = []
        for alan, deger in adimlar:
            if p[alan] is False:
                adaylar.append({**p, alan: deger})
        for alan in RB.koruyucu:
            if p[alan]:
                adaylar.append({**p, alan: False})
        for alan, duzeyler, yon in (("istek", RB.istek_duzey, 1), ("oz_yeterlik", RB.oz_duzey, -1),
                                    ("bas_etme", RB.bas_etme_duzey, -1)):
            i = duzeyler.index(p[alan]) + yon
            if 0 <= i < len(duzeyler):
                adaylar.append({**p, alan: duzeyler[i]})
        if p["evre"] == "surdurulen":
            adaylar.append({**p, "evre": "erken"})
        for q in adaylar:
            if NR.dogrula(q, RB):
                continue
            adim += 1
            ihlal += NR.puan(q, RB).duzey < d0
    assert adim > 100_000 and ihlal == 0, (adim, ihlal)


def test_zor_kaliplar_yuzde_yuz_B03():
    for kalip, tanim in RB.zor_ornek.items():
        hedef = NR.DUZEYLER.index(tanim["beklenen"])
        uyan = [p for p in PROFILLER if NR.kalip_uyar(p, kalip, RB)]
        assert uyan, kalip
        yanlis = [p for p in uyan if NR.puan(p, RB).duzey != hedef]
        assert not yanlis, (kalip, len(yanlis), yanlis[0])


def test_her_duzey_ulasilabilir_ve_kaymasiz_yuksek_var():
    duzeyler = {NR.puan(p, RB).duzey for p in PROFILLER}
    assert duzeyler == {0, 1, 2}
    assert any(NR.puan(p, RB).duzey == 2 and not p["yakin_kayma"] for p in PROFILLER)
    assert any(NR.puan(p, RB).duzey == 0 for p in PROFILLER if p["istek"] == "belirgin")    # Z1 türü


# ── 6. Unsloth gold biçimi ───────────────────────────────────────────────────
def _unsloth_hedef(tip: str, soru: dict, g) -> tuple[list, int]:
    """Unsloth `_target_for` davranışının bağımsız yeniden yazımı (kod kopyalanmadı; AGPL).
    score anahtarları "0".."n-1", noul "false"/"true"; soft ise probabilities normalize edilir."""
    if tip == "score":
        anahtar = [str(i) for i in range(len(soru["criteria"]))]
    elif tip == "noul":
        anahtar = ["false", "true"]
    else:
        anahtar = list(soru["criteria"])
    if not isinstance(g, dict):
        g = {"label": g}
    etiket = g.get("label")
    if tip == "noul":
        etiket = str(etiket).strip().lower()
    elif tip == "score":
        etiket = str(int(etiket))
    if "probabilities" in g:
        v = [float(g["probabilities"].get(k, 0.0)) for k in anahtar]
        assert all(x >= 0 for x in v) and sum(v) > 0
        v = [x / sum(v) for x in v]
        return v, anahtar.index(etiket)
    assert etiket in anahtar, (etiket, anahtar)
    return [1.0 if k == etiket else 0.0 for k in anahtar], anahtar.index(etiket)


def test_gold_unsloth_uyumlu():
    for p in PROFILLER[::97]:
        g = NR.gold(p, RB)
        assert set(g) == set(SORULAR), "gold soruların hepsini ve yalnız onları taşır"
        for ad, soru in SORULAR.items():
            hedef, etiket = _unsloth_hedef(soru["type"], soru, g[ad])
            assert max(range(len(hedef)), key=lambda i: hedef[i]) == etiket
        assert isinstance(g["recent_lapse"], bool)
        assert g["recent_lapse"] == p["yakin_kayma"]
        assert g["relapse_risk"]["label"] == str(NR.puan(p, RB).duzey)
    json.dumps(NR.gold(PROFILLER[0], RB))                      # JSON'a serileşir


# ── 7. Kilit ─────────────────────────────────────────────────────────────────
def test_rubrik_kilidi_bozulmamis():
    """Dondurulmuş dosyalar değiştiyse sürüm atlanmalı ve `nuks_rubrik.py kilit` yeniden koşulmalı."""
    assert NR.KILIT.exists(), "rubrik dondurulmamış"
    assert NR.kilit_dogrula() == [], f"kilitli dosya değişti: {NR.kilit_dogrula()}"


# ── Koşucu ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    testler = [(ad, f) for ad, f in sorted(globals().items()) if ad.startswith("test_") and callable(f)]
    basarisiz = 0
    for ad, f in testler:
        try:
            f()
            print(f"✓ {ad}")
        except Exception:                                      # noqa: BLE001
            basarisiz += 1
            print(f"✗ {ad}")
            traceback.print_exc()
    print(f"\n{len(testler) - basarisiz}/{len(testler)} test geçti · profil uzayı {len(PROFILLER):,}")
    sys.exit(1 if basarisiz else 0)
