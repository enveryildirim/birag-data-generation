"""Duygu ajanı — hedefli yeniden etiketleme ve duygu-v0.1.1 (D-T6 düzeltmesi).

İlk eğitimde (duygu-v0.1.0) baskın hata negatif → nötr (test: negatiflerin %24'ü). Sebep eğitim etiketçisi
Sonnet'in sabit nötr eğilimi (kayma denetimi: uyuşmazlıkların çoğunda Sonnet `notr`, Opus `negatif`).

- **duzelt:** train'deki doğal mesajlardan Sonnet'in `notr` + `emin: false` dediği 530 mesajı Opus yeniden
  etiketler; Opus'un etiketi geçer. (Yalnız bu sınıf seçilir — bilinen eğilimin olduğu yer; asimetri raporda.)
- **dev:** 303 doğal mesaj; Sonnet'in mevcut etiketi + Haiku + Opus (kör) → çoğunluk oyu; üçü farklıysa Opus.
  Model seçimi böylece testteki gold yöntemine yakın bir etiketle yapılır.

    uv run python scripts/analiz/2026-12-07-duygu-yeniden-etiket.py girdi   # kör girdileri yazar
    uv run python scripts/analiz/2026-12-07-duygu-yeniden-etiket.py kur     # duygu-v0.1.1'i kurar
"""
import collections
import hashlib
import json
import random
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
ESKI = KOK / "datasets/duygu-v0.1.0"
YENI = KOK / "datasets/duygu-v0.1.1"
ETIKET = KOK / "data/duygu/etiket"
TOHUM = 20261207
SINIF = ("pozitif", "notr", "negatif")


def oku(p: Path) -> list[dict]:
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def parcala(satirlar: list[dict], ad: str, boyut: int) -> list[str]:
    adlar = []
    for i in range(0, len(satirlar), boyut):
        a = f"{ad}-{i // boyut + 1:02d}"
        (ETIKET / "girdi" / f"{a}.jsonl").write_text("".join(
            json.dumps({"id": r["id"], "metin": r["metin"]}, ensure_ascii=False) + "\n"
            for r in satirlar[i:i + boyut]), encoding="utf-8")
        adlar.append(a)
    return adlar


def secim():
    train, dev = oku(ESKI / "train.jsonl"), oku(ESKI / "dev.jsonl")
    duzelt = [r for r in train if not r["kaynak"].startswith("uretim") and r["etiket"] == "notr" and not r["emin"]]
    rng = random.Random(TOHUM)
    rng.shuffle(duzelt)
    dev = sorted(dev, key=lambda r: r["id"])
    rng.shuffle(dev)
    return train, dev, duzelt


def girdi():
    _, dev, duzelt = secim()
    d = parcala(duzelt, "duzelt", 89)   # 530 → 6 parti
    v = parcala(dev, "dev", 101)        # 303 → 3 parti
    print(f"duzelt: {len(duzelt)} → {d}\ndev: {len(dev)} → {v}")


def etiketler(etiketci: str, onek: str) -> dict:
    out = {}
    for p in sorted((ETIKET / etiketci).glob(f"{onek}-*.jsonl")):
        for r in oku(p):
            assert r["etiket"] in SINIF, (p, r)
            out[r["id"]] = r
    return out


def kur():
    train, dev, duzelt = secim()
    opus_d = etiketler("opus", "duzelt")
    assert set(opus_d) == {r["id"] for r in duzelt}, "⛔ duzelt etiketleri eksik"
    degisim = collections.Counter()
    yeni_train = []
    for r in train:
        if r["id"] in opus_d:
            o = opus_d[r["id"]]
            degisim[o["etiket"]] += 1
            r = {**r, "etiket": o["etiket"], "emin": o["emin"], "kaynak_etiket": "opus-duzelt"}
        yeni_train.append(r)

    haiku_v, opus_v = etiketler("haiku", "dev"), etiketler("opus", "dev")
    ids = {r["id"] for r in dev}
    assert set(haiku_v) == ids and set(opus_v) == ids, "⛔ dev etiketleri eksik"
    yeni_dev, dev_degisim, uclu = [], collections.Counter(), 0
    for r in dev:
        oylar = [r["etiket"], haiku_v[r["id"]]["etiket"], opus_v[r["id"]]["etiket"]]
        s, v = collections.Counter(oylar).most_common(1)[0]
        if v < 2:
            s, uclu = oylar[2], uclu + 1
        dev_degisim[(r["etiket"], s)] += r["etiket"] != s
        yeni_dev.append({**r, "etiket": s, "oylar": dict(zip(("sonnet", "haiku", "opus"), oylar))})

    YENI.mkdir(parents=True, exist_ok=True)
    for ad, d in (("train", yeni_train), ("dev", yeni_dev)):
        (YENI / f"{ad}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in d),
                                          encoding="utf-8")
    (YENI / "test.jsonl").write_bytes((ESKI / "test.jsonl").read_bytes())

    ozet = lambda d: {s: sum(r["etiket"] == s for r in d) for s in SINIF}
    manifest = {
        "surum": "duygu-v0.1.1", "temel": "duygu-v0.1.0", "betik": "scripts/analiz/2026-12-07-duygu-yeniden-etiket.py",
        "duzelt": {"n": len(duzelt), "opus_sonucu": dict(degisim)},
        "dev": {"n": len(dev), "degisen": sum(dev_degisim.values()),
                "gecisler": {f"{a}→{b}": n for (a, b), n in dev_degisim.items() if n}, "ucu_farkli": uclu},
        "bolmeler": {"train": ozet(yeni_train), "dev": ozet(yeni_dev), "test": ozet(oku(ESKI / "test.jsonl"))},
        "dosyalar": {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(YENI.glob("*.jsonl"))},
    }
    (YENI / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: manifest[k] for k in ("duzelt", "dev", "bolmeler")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    {"girdi": girdi, "kur": kur}[sys.argv[1]]()
