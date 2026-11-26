#!/usr/bin/env python3
"""Nüks karar modeli — format pilotu verisini kurar ve denetler (T6, plan §7).

Girdi : data/nuks/format-pilotu.kaynak.yaml   (elle yazılmış 30 konuşma + gizli profil)
Çıktı : data/nuks/format-pilotu.v1.jsonl      (Unsloth satırı: state · questions · gold + iz alanları)

Gold'u src/nuks_rubrik.py hesaplar (kaynakta etiket yok). Rubrik kilidi bozuksa betik durur.

Kapılar: profil rubriğe uyuyor (U1–U4, tür/tetikleyici, zor kalıp) + src/nuks_kapilar.konusma_kapilari
(rol sırası, kullanıcı turu 2–5, süre sayısı, yasak sözcük, doz, kriz, BıRAG soru sayısı ve hitap).

    uv run python scripts/analiz/2026-11-27-nuks-format-pilotu.py
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

import yaml

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "src"))
import nuks_kapilar as KP  # noqa: E402
import nuks_rubrik as NR  # noqa: E402

KAYNAK = KOK / "data/nuks/format-pilotu.kaynak.yaml"
CIKTI = KOK / "data/nuks/format-pilotu.v1.jsonl"

ROL = {"k": "Kullanıcı", "b": "BıRAG"}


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
        h, u = KP.konusma_kapilari(turlar, r["register"])
        hatalar += [f"{rid}: {x}" for x in h]
        uyarilar += [f"{rid}: {x}" for x in u]
        state = KP.state_kur(turlar)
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
