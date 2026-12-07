"""Duygu ajanı — veri seti `duygu-v0.1.0` (D-T5 sonu).

- **train:** doğal eğitim havuzunun %90'ı (Sonnet etiketi, rehber v2) + süzgeçten geçen üretilmiş mesajlar
  (`data/duygu/uretim/kabul.jsonl`).
- **dev:** doğal eğitim havuzunun %10'u, **sohbet düzeyinde** ayrılır; yalnız doğal mesaj (model seçimi
  test gibi gerçek dağılımda yapılsın).
- **test:** locked gold (`data/duygu/test.gold.jsonl`, üç etiketçi çoğunluk oyu). Değişmez.

Denetimler: bölmeler arası id ve sohbet kesişimi yok; tekilleştirme anahtarıyla (diakritiksiz, küçük harf)
train/dev ↔ test arasında yinelenen metin yok; dondurulmuş rehber SHA'sı tutuyor.

    uv run python scripts/analiz/2026-11-30-duygu-veri-seti.py
"""
import collections
import hashlib
import importlib.util
import json
import random
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
DUYGU = KOK / "data/duygu"
CIKTI = KOK / "datasets/duygu-v0.1.0"
TOHUM = 20261130
DEV_ORAN = 0.10
SINIF = ("pozitif", "notr", "negatif")

_spec = importlib.util.spec_from_file_location("havuz", KOK / "scripts/analiz/2026-11-29-duygu-havuz.py")
_havuz = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_havuz)
anahtar = _havuz.anahtar


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> None:
    kilit = json.loads((KOK / "configs/duygu-rehber-kilit.json").read_text())
    for f, h in kilit["dosyalar"].items():
        assert sha(KOK / f) == h, f"⛔ dondurulmuş dosya değişmiş: {f}"

    havuz = {}
    for l in open(DUYGU / "havuz.jsonl", encoding="utf-8"):
        r = json.loads(l)
        havuz[r["id"]] = r

    # doğal eğitim etiketleri
    dogal = []
    for n in range(1, 31):
        for l in open(DUYGU / f"etiket/sonnet/egitim-{n:02d}.jsonl", encoding="utf-8"):
            x = json.loads(l)
            h = havuz[x["id"]]
            assert h["bolme"] == "egitim"
            dogal.append({"id": x["id"], "metin": h["metin"], "etiket": x["etiket"], "emin": x["emin"],
                          "kaynak": h["kaynak"], "sohbet": h["sohbet"]})
    assert len(dogal) == 3000 and len({r["id"] for r in dogal}) == 3000

    # dev: sohbet düzeyinde, kaynak başına %10
    rng = random.Random(TOHUM)
    dev_sohbet = set()
    for k in ("birag-v0.2.1", "nuks"):
        s = sorted({r["sohbet"] for r in dogal if r["kaynak"] == k})
        rng.shuffle(s)
        hedef = round(DEV_ORAN * sum(r["kaynak"] == k for r in dogal))
        say = collections.Counter(r["sohbet"] for r in dogal)
        dolu = 0
        for x in s:
            if dolu >= hedef:
                break
            dev_sohbet.add(x)
            dolu += say[x]
    dev = [r for r in dogal if r["sohbet"] in dev_sohbet]
    train = [r for r in dogal if r["sohbet"] not in dev_sohbet]

    uretim = [json.loads(l) for l in open(DUYGU / "uretim/kabul.jsonl", encoding="utf-8")]
    for u in uretim:
        train.append({"id": u["id"], "metin": u["metin"], "etiket": u["hedef"], "emin": u["emin"],
                      "kaynak": f"uretim/{u['tip']}", "sohbet": f"uretim/{u['uid'].rsplit('-', 1)[0] if u['tip'] == 'cift' else u['uid']}"})

    test = [json.loads(l) for l in open(DUYGU / "test.gold.jsonl", encoding="utf-8")]
    test_sohbet = {havuz[r["id"]]["sohbet"] for r in test}

    # denetimler
    for a, b, ad in ((train, dev, "train↔dev"), (train, test, "train↔test"), (dev, test, "dev↔test")):
        assert not {r["id"] for r in a} & {r["id"] for r in b}, f"⛔ id kesişimi {ad}"
    assert not {r["sohbet"] for r in train + dev} & test_sohbet, "⛔ sohbet kesişimi test ile"
    assert not {r["sohbet"] for r in train} & {r["sohbet"] for r in dev}, "⛔ sohbet kesişimi train↔dev"
    test_k = {anahtar(r["metin"]) for r in test}
    yinelenen = [r["id"] for r in train + dev if anahtar(r["metin"]) in test_k]
    assert not yinelenen, f"⛔ test ile yinelenen metin: {yinelenen[:5]}"

    CIKTI.mkdir(parents=True, exist_ok=True)
    alanlar = ("id", "metin", "etiket", "kaynak", "emin")
    for ad, satirlar in (("train", train), ("dev", dev)):
        rng.shuffle(satirlar)
        (CIKTI / f"{ad}.jsonl").write_text("".join(
            json.dumps({k: r[k] for k in alanlar}, ensure_ascii=False) + "\n" for r in satirlar), encoding="utf-8")
    (CIKTI / "test.jsonl").write_text("".join(json.dumps(
        {"id": r["id"], "metin": r["metin"], "etiket": r["etiket"], "kaynak": r["kaynak"],
         "oy_birligi": r["oy_birligi"]}, ensure_ascii=False) + "\n" for r in test), encoding="utf-8")

    def ozet(satirlar):
        c = collections.Counter(r["etiket"] for r in satirlar)
        k = collections.Counter(r["kaynak"] for r in satirlar)
        return {"n": len(satirlar), "etiket": {s: c[s] for s in SINIF}, "kaynak": dict(sorted(k.items()))}

    manifest = {
        "surum": "duygu-v0.1.0", "betik": "scripts/analiz/2026-11-30-duygu-veri-seti.py", "tohum": TOHUM,
        "rehber": kilit["dosyalar"],
        "girdiler": {str(p.relative_to(KOK)): sha(p) for p in
                     [DUYGU / "havuz.jsonl", DUYGU / "test.gold.jsonl", DUYGU / "uretim/kabul.jsonl"]},
        "bolmeler": {"train": ozet(train), "dev": ozet(dev), "test": ozet(test)},
        "dosyalar": {f.name: sha(f) for f in sorted(CIKTI.glob("*.jsonl"))},
    }
    (CIKTI / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest["bolmeler"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
