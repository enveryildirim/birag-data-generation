"""Duygu ajanı — locked test gold'u (D-T4).

`test-01..03` partilerinin üç etiketçisinden (Sonnet · Haiku · Opus, rehber v2, kör) çoğunluk oyuyla gold
kurar. Çoğunluk yoksa (üçü farklı) mesaj `hakem` listesine düşer ve gold'a GİRMEZ; hakem kararı
`data/duygu/etiket/hakem/test.jsonl`'dan okunur (varsa).

Çıktı `data/duygu/test.gold.jsonl`: `id` · `metin` · `etiket` · `oylar` · `oy_birligi` · `kaynak` ·
`egitim_etiketcisi_haric` (Sonnet dışındaki ikisi anlaşıyorsa onların etiketi, yoksa null — plan §3.2
duyarlılık analizi için).

    uv run python scripts/analiz/2026-11-29-duygu-gold.py
"""
import collections
import hashlib
import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
ETIKET = KOK / "data/duygu/etiket"
PARTILER = ("test-01", "test-02", "test-03")
ETIKETCILER = ("sonnet", "haiku", "opus")
EGITIM_ETIKETCISI = "sonnet"
SINIF = ("pozitif", "notr", "negatif")
KILIT = KOK / "configs/duygu-rehber-kilit.json"


def main() -> None:
    kilit = json.loads(KILIT.read_text())
    for f, sha in kilit["dosyalar"].items():
        assert hashlib.sha256((KOK / f).read_bytes()).hexdigest() == sha, f"⛔ dondurulmuş dosya değişmiş: {f}"

    havuz = {}
    for l in open(KOK / "data/duygu/havuz.jsonl", encoding="utf-8"):
        r = json.loads(l)
        havuz[r["id"]] = r
    hakem_yol = ETIKET / "hakem/test.jsonl"
    hakem = {}
    if hakem_yol.exists():
        for l in open(hakem_yol, encoding="utf-8"):
            r = json.loads(l)
            hakem[r["id"]] = r["etiket"]

    gold, bekleyen = [], []
    for parti in PARTILER:
        ids = [json.loads(l)["id"] for l in open(ETIKET / "girdi" / f"{parti}.jsonl", encoding="utf-8")]
        L = {}
        for e in ETIKETCILER:
            L[e] = {}
            for l in open(ETIKET / e / f"{parti}.jsonl", encoding="utf-8"):
                if l.strip():
                    r = json.loads(l)
                    assert r["etiket"] in SINIF, (e, parti, r)
                    L[e][r["id"]] = r
            eksik = [i for i in ids if i not in L[e]]
            assert not eksik, f"⛔ {e}/{parti}: {len(eksik)} eksik id"
        for i in ids:
            oylar = {e: L[e][i]["etiket"] for e in ETIKETCILER}
            s, v = collections.Counter(oylar.values()).most_common(1)[0]
            etiket = s if v >= 2 else hakem.get(i)
            digerleri = [oylar[e] for e in ETIKETCILER if e != EGITIM_ETIKETCISI]
            kayit = {
                "id": i, "metin": havuz[i]["metin"], "etiket": etiket, "oylar": oylar,
                "oy_birligi": v == len(ETIKETCILER), "hakem": v < 2,
                "kaynak": havuz[i]["kaynak"],
                "egitim_etiketcisi_haric": digerleri[0] if len(set(digerleri)) == 1 else None,
            }
            if etiket is None:
                bekleyen.append(kayit)
            else:
                gold.append(kayit)

    (KOK / "data/duygu/test.gold.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in gold), encoding="utf-8")

    c = collections.Counter(r["etiket"] for r in gold)
    print(f"gold: {len(gold)} · " + " · ".join(f"{s} {c[s]}" for s in SINIF)
          + f" · oy birliği {sum(r['oy_birligi'] for r in gold)} · hakemli {sum(r['hakem'] for r in gold)}")
    for k in ("birag-v0.2.1", "nuks"):
        ck = collections.Counter(r["etiket"] for r in gold if r["kaynak"] == k)
        print(f"  {k:>13}: " + " · ".join(f"{s} {ck[s]}" for s in SINIF))
    duy = [r for r in gold if r["egitim_etiketcisi_haric"] is not None]
    print(f"duyarlılık altkümesi (Haiku = Opus): {len(duy)} · gold ile aynı "
          f"{sum(r['egitim_etiketcisi_haric'] == r['etiket'] for r in duy)}")
    if bekleyen:
        print(f"\n⏳ hakem bekleyen {len(bekleyen)} mesaj (gold'a girmedi):")
        for r in bekleyen:
            print(f"- {r['id']} · {r['oylar']}\n    «{r['metin'][:300]}»")


if __name__ == "__main__":
    main()
