#!/usr/bin/env python3
"""Nüks karar modeli — format pilotu verisini kurar ve denetler (T6, plan §7).

Girdi : data/nuks/format-pilotu.kaynak.yaml   (elle yazılmış 30 konuşma + gizli profil)
Çıktı : data/nuks/format-pilotu.v1.jsonl      (Unsloth satırı: state · questions · gold + iz alanları)

Gold'u src/nuks_rubrik.py hesaplar (kaynakta etiket yok). Rubrik kilidi bozuksa betik durur.

Kapılar (hata ⇒ betik durur):
  · profil rubriğe uyuyor (U1–U4, tür/tetikleyici, zor kalıp)
  · konuşma Kullanıcı ile başlar, sırayla gider; kullanıcı turu 2–5
  · gün/hafta/ay/yıl SAYISI yok (rehber §1)
  · yasak sözcük yok: risk, nüks, relaps, «kesin yine» (rehber §3)
  · kriz anahtarı yok (src/tohum_guvenlik.kriz_icerigi)
Uyarı (durmaz; elle bakılır): bedensel belirti ifadesi (tohum_guvenlik.bedensel_belirti — otomatik
dışlama kapısı olarak kullanılamaz, modülün kendi notu).

    uv run python scripts/analiz/2026-11-27-nuks-format-pilotu.py
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

import yaml

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "src"))
import nuks_rubrik as NR  # noqa: E402
import tohum_guvenlik as TG  # noqa: E402

KAYNAK = KOK / "data/nuks/format-pilotu.kaynak.yaml"
CIKTI = KOK / "data/nuks/format-pilotu.v1.jsonl"

# ⛔ Desenler ASCII yazılır ve metin `TG.tr_sadelestir` ile sadeleştirilir. `tr_kucult` NFKD uyguladığı
#    için «gün», «üç», «NÜKS» ölü desen oluyordu (2026-11-27 ölçüldü; tohum_guvenlik modül başlığı).
SAYI = r"(?:\d+|bir|iki|uc|dort|bes|alti|yedi|sekiz|dokuz|on|yirmi|otuz|kirk|elli|yuz)"
# Yalnız SÜRE bildiren yapılar: «iki haftadır», «üç gün önce», «bir aylık», «iki hafta oldu». «bir günün
# sonunda», «bir gündü» süre değildir (A3, R2 BıRAG turlarında ölçülen yanlış pozitif).
SURE = re.compile(rf"\b{SAYI}\s+(?:gun|hafta|ay|yil)(?:d[iu]r|t[iu]r|l[iu]k|\s+(?:once|sonra|oldu|olmadi|boyunca|kadar))")
YASAK = re.compile(r"\b(?:risk\w*|nuks\w*|relaps\w*)|\bkesin yine")
SINAMA = {  # modül yüklenirken: yakalanmalı (True) / yakalanmamalı (False)
    SURE: {"İki gündür içmiyorum": True, "Üç aydır": True, "3 haftadır": True, "bir yıldır": True,
           "geçen hafta": False, "bu hafta sonu": False, "aylardır": False, "haftada bir": False,
           "iki hafta oldu": True, "3 gün önce": True, "bir aylık": True, "bunalmış bir günün sonunda": False,
           "bunalmış bir gündü": False},
    YASAK: {"NÜKS": True, "nüks riski": True, "Riskli": True, "kesin yine başlayacağım": True,
            "relaps": True, "bırakalı epey oldu": False, "kesinlikle": False},
}
ROL = {"k": "Kullanıcı", "b": "BıRAG"}


def _desen_sinamasi() -> None:
    for desen, ornekler in SINAMA.items():
        for metin, beklenen in ornekler.items():
            if bool(desen.search(TG.tr_sadelestir(metin))) != beklenen:
                raise AssertionError(f"ölü ya da aşırı desen: {desen.pattern!r} ← {metin!r}")


_desen_sinamasi()


def profil_kur(r: dict, rb) -> dict:
    p = {"bagimlilik_turu": r["tur"], "evre": r["evre"], "yakin_kayma": r["kayma"],
         "hedeften_vazgecme": r.get("hedeften_vazgecme", False), "istek": r["istek"],
         "oz_yeterlik": r["oz"], "bas_etme": r["bas_etme"],
         **{k: False for k in (*rb.orta, *rb.koruyucu)}, "tetikleyici": r["tetikleyici"]}
    for k in r.get("var", []):
        if k not in p:
            raise SystemExit(f"{r['id']}: bilinmeyen faktör {k!r}")
        p[k] = True
    if "zor_ornek" in r:
        p["zor_ornek"] = r["zor_ornek"]
    return p


def main() -> None:
    degisen = NR.kilit_dogrula()
    if degisen:
        raise SystemExit(f"rubrik kilidi bozuk, değişen: {degisen}")
    rb = NR.yukle()
    sorular = json.loads(NR.SORULAR.read_text(encoding="utf-8"))["questions"]
    kilit = json.loads(NR.KILIT.read_text(encoding="utf-8"))["dosyalar"]
    kaynak = yaml.safe_load(KAYNAK.read_text(encoding="utf-8"))

    hatalar, uyarilar, satirlar = [], [], []
    for r in kaynak:
        rid = r["id"]
        p = profil_kur(r, rb)
        h = NR.dogrula(p, rb)
        if h:
            hatalar += [f"{rid}: {x}" for x in h]
            continue
        turlar = [(ROL[list(t)[0]], list(t.values())[0].strip()) for t in r["konusma"]]
        roller = [x[0] for x in turlar]
        if roller[0] != "Kullanıcı" or any(a == b for a, b in zip(roller, roller[1:])):
            hatalar.append(f"{rid}: roller sırayla gitmiyor {roller}")
        n_k = roller.count("Kullanıcı")
        if not 2 <= n_k <= 5:
            hatalar.append(f"{rid}: kullanıcı turu {n_k} (2–5 olmalı)")
        kullanici = " ".join(m for rol, m in turlar if rol == "Kullanıcı")
        tum = " ".join(m for _, m in turlar)
        for m in SURE.finditer(TG.tr_sadelestir(tum)):
            hatalar.append(f"{rid}: süre sayısı «{m.group(0)}»")
        for m in YASAK.finditer(TG.tr_sadelestir(tum)):
            hatalar.append(f"{rid}: yasak sözcük «{m.group(0)}»")
        kriz = TG.kriz_icerigi({"user_message": kullanici, "meta": {}})
        if kriz:
            hatalar.append(f"{rid}: kriz anahtarı {kriz}")
        beden = TG.bedensel_belirti(kullanici)
        if beden:
            uyarilar.append(f"{rid}: bedensel ifade (elle bak) {beden}")
        state = "\n".join(f"{rol}: {m}" for rol, m in turlar)
        satirlar.append({
            "id": f"nuks-pilot-{rid}",
            "state": state,
            "questions": sorular,
            "gold": NR.gold(p, rb),
            "profil": p,
            "meta": {"register": r["register"], "zor_ornek": r.get("zor_ornek"),
                     "yuzey": r.get("yuzey"), "puan": NR.puan(p, rb).r,
                     "rubrik_kilit": kilit, "kaynak": str(KAYNAK.relative_to(KOK))},
        })

    for u in uyarilar:
        print("⚠️ ", u)
    if hatalar:
        print("\n".join(f"✗ {h}" for h in hatalar))
        raise SystemExit(f"{len(hatalar)} hata — çıktı yazılmadı")

    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    with CIKTI.open("w", encoding="utf-8") as f:
        for s in satirlar:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")

    duzey = collections.Counter(NR.DUZEYLER[int(s["gold"]["relapse_risk"]["label"])] for s in satirlar)
    tur = collections.Counter(s["profil"]["bagimlilik_turu"] for s in satirlar)
    kayma = sum(s["gold"]["recent_lapse"] for s in satirlar)
    kaymasiz_yuksek = sum(1 for s in satirlar
                          if s["gold"]["relapse_risk"]["label"] == "2" and not s["gold"]["recent_lapse"])
    soft = sum(1 for s in satirlar if max(s["gold"]["relapse_risk"]["probabilities"].values()) < 1)
    uz = sorted(len(s["state"]) for s in satirlar)
    print(f"✅ {len(satirlar)} satır → {CIKTI.relative_to(KOK)}")
    print(f"   relapse_risk: {dict(duzey)} · kayma: {kayma} · kaymasız yüksek: {kaymasiz_yuksek} · soft: {soft}")
    print(f"   tür: {dict(tur)}")
    print(f"   state uzunluğu (karakter): min {uz[0]} · ortanca {uz[len(uz) // 2]} · max {uz[-1]}"
          " — token sayısı Colab'da Gemma tokenizer'ıyla ölçülür (T7)")


if __name__ == "__main__":
    main()
