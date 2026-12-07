"""Duygu ajanı — pozitif tamamlama üretim planı (D-T5b).

Doğal havuzda pozitif ~%6 (test gold 18/300). Yalnız EĞİTİM için, önce etiketi belirlenip Claude'a
üretilen 1.000 mesajın planı (test doğal kalır):

| tip | ne | hedef | adet |
|---|---|---|---|
| `sohbet`  | sohbet robotuna yazılan mesaj | pozitif | 300 |
| `yoklama` | uygulamanın «Bugün nasıl hissediyorsun?» sorusuna cevap | pozitif 200 · nötr 150 · negatif 150 | 500 |
| `cift`    | kontrast çifti: aynı durum, en küçük değişiklikle iki etiket | 100 çift | 200 |

Etiket ↔ kalıp sözcük kısa yolunu (nüks T9) önlemek için: pozitiflerin yarısı `ortuk` (duygu sözcüğü
YASAK; olumlu duygu eylemle, değerlendirmeyle, ünlemle gösterilir), yazım yarı yarıya `duzgun` /
`gundelik`, bağımlılık türü ve yaş `v0.2.1` dağılımına yakın, hayat alanı ve duygu alt türü dağıtılır.
Pozitif sohbet satırlarının ~%15'i bir risk ipucu taşır (rehber §1: duygu ≠ risk).

**v2 (parti 3–20):** pilotta (u-01, u-02) üretilen pozitifler açık sevinç anlarıydı; doğal pozitifler
ise çoğunlukla «zor anı atlatırım» öz-yeterliği ve «yöntem işe yarıyor» baş etmesi, zorluk anlatan bir
mesajın içine gömülü. Parti 3'ten itibaren pozitif duygu menüsü bu ikisine ağırlık verir ve pozitif sohbet
satırlarının yarısı `gomulu` (olumlu işaret, zorluk / olgu anlatan mesajın içinde ve baskın). Parti 1–2'nin
satırları değişmez (rng akışı korunur; SHA ile doğrulandı).

Çıktı: `data/duygu/uretim/plan.jsonl` ve üretici girdileri `data/duygu/uretim/plan/u-01..20.jsonl`
(parti başına 15 sohbet + 25 yoklama + 5 çift = 50 mesaj).

    uv run python scripts/analiz/2026-11-29-duygu-uretim-plani.py
"""
import collections
import json
import random
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
CIKTI = KOK / "data/duygu/uretim"
TOHUM = 20261130
PARTI_SAYISI = 20
PARTI = {"sohbet": 15, "yoklama": 25, "cift": 5}

TUR = {"alkol": 27, "kumar": 23, "tutun": 22, "receteli_ilac": 19, "dijital": 9}
YAS = {"yetiskin": 88, "ergen": 12}
ALAN = ["aile", "iş", "okul", "sağlık", "para", "arkadaşlar", "partner / ilişki", "yalnızlık",
        "bırakma süreci", "boş zaman / hobi", "uyku ve beden", "terapi / destek grubu"]
DUYGU = {
    "pozitif": ["gurur", "rahatlama", "umut", "minnet", "kararlılık", "huzur", "sevinç",
                "kendine güven (açıkça söylenen)", "keyif", "şaşkın sevinç", "hafiflik", "özgüven artışı"],
    "negatif": ["üzüntü", "kaygı", "öfke", "bıkkınlık", "yorgunluk / tükenmişlik", "suçluluk",
                "yalnızlık", "stres", "utanç", "çaresizlik", "huzursuzluk", "hayal kırıklığı"],
    "notr": ["olgu anlatımı", "plan / lojistik", "kısa ve duygusuz cevap", "günlük rutin",
             "bilgi ya da soru", "olumsuzun yokluğu (K9)"],
}
POZITIF_V2 = {"zor anı atlatacağına güven (öz-yeterlik)": 3, "baş etme yönteminin işe yaradığını görmek": 3,
              "gurur": 1, "rahatlama": 1, "umut": 1, "minnet": 1, "kararlılık": 1, "sakin memnuniyet / huzur": 1,
              "sevinç": 1, "küçük bir anın keyfi": 1, "şaşkın sevinç": 1, "hafiflik": 1}
V2_PARTI = 3
UZUNLUK = {"sohbet": {"kisa": 25, "orta": 50, "uzun": 25}, "yoklama": {"kisa": 55, "orta": 40, "uzun": 5}}
# Kontrast çifti türleri: (a, b, rehber kuralı, ne değişir)
CIFT = [
    ("notr", "pozitif", "K9", "a: yalnız sıkıntının yokluğu · b: aynı cümleye olumlu bir duygu ya da değerlendirme eklenir"),
    ("notr", "pozitif", "K10", "a: savunma / küçümseme («kontrol bende») · b: açıkça söylenen kendine güven ya da gurur"),
    ("notr", "pozitif", "K3", "a: bırakma ilerlemesi düz olgu · b: aynı olgu + duygu işareti (ünlem, sevinç, şaşkınlık)"),
    ("notr", "negatif", "K3", "a: kayma ya da kullanma düz olgu · b: aynı olgu + sıkıntı işareti (kendine kızgınlık, yine)"),
    ("notr", "negatif", "P4", "a: bilgi eksikliğinden belirsizlik · b: kötü bir olasılık karşısında kaygı"),
    ("pozitif", "negatif", "K4", "iki yönlü duygu; a: «ama»dan sonra olumlu baskın · b: sıra tersine, olumsuz baskın"),
]
CIFT_AGIRLIK = [20, 15, 15, 15, 15, 20]


def secim(rng, agirlik: dict) -> str:
    return rng.choices(list(agirlik), weights=list(agirlik.values()))[0]


def main() -> None:
    rng = random.Random(TOHUM)
    yoklama_hedef = ["pozitif"] * 200 + ["notr"] * 150 + ["negatif"] * 150
    rng.shuffle(yoklama_hedef)
    cift_turleri = rng.choices(range(len(CIFT)), weights=CIFT_AGIRLIK, k=PARTI_SAYISI * PARTI["cift"])

    satirlar, sayac = [], collections.Counter()
    for p in range(1, PARTI_SAYISI + 1):
        for tip, n in PARTI.items():
            for _ in range(n):
                sayac[tip] += 1
                s = {"uid": f"u{p:02d}-{tip[0]}{sayac[tip]:03d}", "parti": f"u-{p:02d}", "tip": tip,
                     "tur": secim(rng, TUR), "yas": secim(rng, YAS), "alan": rng.choice(ALAN),
                     "yazim": rng.choice(["duzgun", "gundelik"])}
                if tip == "sohbet" and p < V2_PARTI:
                    s |= {"hedef": "pozitif", "duygu": rng.choice(DUYGU["pozitif"]),
                          "isaret": rng.choice(["acik", "ortuk"]), "uzunluk": secim(rng, UZUNLUK["sohbet"]),
                          "risk_ipucu": rng.random() < 0.15}
                elif tip == "sohbet":
                    s |= {"hedef": "pozitif", "duygu": secim(rng, POZITIF_V2),
                          "isaret": rng.choice(["acik", "ortuk"]), "uzunluk": secim(rng, UZUNLUK["sohbet"]),
                          "risk_ipucu": rng.random() < 0.15, "gomulu": rng.random() < 0.5}
                    if s["gomulu"] and s["uzunluk"] == "kisa":
                        s["uzunluk"] = "orta"
                elif tip == "yoklama":
                    h = yoklama_hedef.pop()
                    duygu = secim(rng, POZITIF_V2) if (h == "pozitif" and p >= V2_PARTI) else rng.choice(DUYGU[h])
                    s |= {"hedef": h, "duygu": duygu, "uzunluk": secim(rng, UZUNLUK["yoklama"])}
                    if h == "pozitif":
                        s["isaret"] = rng.choice(["acik", "ortuk"])
                else:
                    a, b, kural, tarif = CIFT[cift_turleri[sayac["cift"] - 1]]
                    s |= {"hedef_a": a, "hedef_b": b, "kural": kural, "tarif": tarif}
                satirlar.append(s)

    (CIKTI / "plan").mkdir(parents=True, exist_ok=True)
    (CIKTI / "plan.jsonl").write_text(
        "".join(json.dumps(s, ensure_ascii=False) + "\n" for s in satirlar), encoding="utf-8")
    for p in range(1, PARTI_SAYISI + 1):
        ad = f"u-{p:02d}"
        (CIKTI / "plan" / f"{ad}.jsonl").write_text(
            "".join(json.dumps({k: v for k, v in s.items() if k != "parti"}, ensure_ascii=False) + "\n"
                    for s in satirlar if s["parti"] == ad), encoding="utf-8")

    hedef = collections.Counter()
    for s in satirlar:
        if s["tip"] == "cift":
            hedef[s["hedef_a"]] += 1
            hedef[s["hedef_b"]] += 1
        else:
            hedef[s["hedef"]] += 1
    print(f"satır {len(satirlar)} · mesaj {sum(hedef.values())} · hedef {dict(hedef)}")
    print("tip:", dict(collections.Counter(s["tip"] for s in satirlar)))
    print("tür:", dict(collections.Counter(s["tur"] for s in satirlar)))
    print("yaş:", dict(collections.Counter(s["yas"] for s in satirlar)))
    print("yazım:", dict(collections.Counter(s["yazim"] for s in satirlar)))
    print("pozitif işaret:", dict(collections.Counter(s.get("isaret") for s in satirlar if s.get("hedef") == "pozitif")))
    print("risk ipucu:", sum(s.get("risk_ipucu", False) for s in satirlar))
    print("gömülü pozitif (v2):", sum(s.get("gomulu", False) for s in satirlar))
    print("pozitif duygu (v2):", dict(collections.Counter(
        s["duygu"] for s in satirlar if s.get("hedef") == "pozitif" and int(s["parti"][2:]) >= V2_PARTI).most_common(4)))
    print("çift:", dict(collections.Counter(f"{s['hedef_a']}→{s['hedef_b']} {s['kural']}" for s in satirlar if s["tip"] == "cift")))


if __name__ == "__main__":
    main()
