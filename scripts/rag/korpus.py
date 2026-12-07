"""RAG v1 — korpus: toplanan metinleri parçalara (chunk) böler.

Girdi: `data/rag/v1/metin/*.jsonl` (topla.py) + `data/rag/v0/korpus.jsonl`'dan yeniden toplanmayan v0 belgeleri
(denetimli serbestlik, YEDAM, Yeşilay KVKK). v0'daki ALO 191 belgeleri yeni toplamayla geldiği için alınmaz.

Parçalama (v0'ın 700 karakterde sözcük ortasından kesme hatası yok):
- Paragraf (satır) sınırı; uzun paragraf cümle sınırından bölünür. Hedef ~HEDEF karakter, en çok ENCOK.
- KISA'dan küçük belge tek parça. Her parçanın başında belge başlığı (retrieval + modelin bağlamı anlaması).
- Dışlananlar: il il poliklinik tabloları (bayatlar; kullanıcı ALO 171 / MHRS'ye yönlendirilir), kurumsal sayfalar.

Çıktı: `data/rag/v1/korpus.jsonl` (metin — git'e girmez) · `data/rag/v1/manifest/parcalar.jsonl` (metinsiz, repoda).

    uv run python scripts/rag/korpus.py
"""
import collections
import hashlib
import json
import re
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
METIN = KOK / "data/rag/v1/metin"
V0 = KOK / "data/rag/v0/korpus.jsonl"
CIKTI = KOK / "data/rag/v1/korpus.jsonl"
MANIFEST = KOK / "data/rag/v1/manifest/parcalar.jsonl"
HEDEF, ENCOK, KISA = 650, 1000, 900
KISA_KAYNAK = {"alo191": "T.C. Sağlık Bakanlığı — ALO 191", "alo171": "T.C. Sağlık Bakanlığı — ALO 171",
               "yesilay": "Türkiye Yeşilay Cemiyeti"}
DISLA_BASLIK = re.compile(r"^(Stratejimiz|Misyonumuz|Vizyonumuz)$", re.I)


def temiz_baslik(b: str) -> str:
    return re.sub(r"\s*\|\s*Yeşilay\s*$", "", b).strip()


def cumleler(p: str) -> list[str]:
    return [c for c in re.split(r"(?<=[.!?…])\s+(?=[A-ZÇĞİÖŞÜ0-9\"“'(])", p) if c.strip()]


KAYNAKCA_BASLIK = re.compile(r"^(Referanslar|Kaynaklar|Kaynakça)\s*:?\s*$", re.I)
KAYNAKCA_SATIR = re.compile(r"\[Link:|^-?\s?[^\n]{0,160}\((19|20)\d\d[a-z]?\)\.")


def parcala(metin: str) -> list[str]:
    metin = re.sub(r"-\n(?=[a-zçğıöşü])", "", metin)              # satır sonu tirelemesi
    paragraflar = []
    for p in (p.strip() for p in metin.split("\n")):
        if KAYNAKCA_BASLIK.match(p):
            break                                                # kaynakça bölümü: sonrası atılır
        if p and not KAYNAKCA_SATIR.search(p):
            paragraflar.append(p)
    metin = "\n".join(paragraflar)
    if len(metin) <= KISA:
        return ["\n".join(paragraflar)]
    birimler = []
    for p in paragraflar:
        birimler += cumleler(p) if len(p) > ENCOK else [p]
    parcalar, cur = [], ""
    for b in birimler:
        if cur and len(cur) + len(b) + 1 > HEDEF and len(cur) >= 200:   # kısa parça (soru satırı) tek kalmasın
            parcalar.append(cur)
            cur = b
        else:
            cur = f"{cur}\n{b}" if cur else b
    if cur:
        if parcalar and len(cur) < 200:                         # kuyruk kırıntısı önceki parçaya
            parcalar[-1] += "\n" + cur
        else:
            parcalar.append(cur)
    return parcalar


def main() -> None:
    belgeler = []
    for f in sorted(METIN.glob("*.jsonl")):
        belgeler += [json.loads(l) for l in open(f, encoding="utf-8")]
    yeni_kaynaklar = {b["kaynak"] for b in belgeler}
    sayac, out = collections.Counter(), []

    for b in belgeler:
        baslik = temiz_baslik(b["baslik"])
        if b["metin"].lstrip().startswith("| Sıra | İl"):
            sayac["dislandi:il_tablosu"] += 1
            continue
        if DISLA_BASLIK.match(baslik):
            sayac["dislandi:kurumsal"] += 1
            continue
        for i, p in enumerate(parcala(b["metin"]), 1):
            ilk = p.split("\n", 1)[0].strip().rstrip("?:. ").lower()
            govde = p if ilk == baslik.rstrip("?:. ").lower() else f"{baslik}\n{p}"
            out.append({"id": f"{b['belge_id']}-{i:02d}", "belge_id": b["belge_id"], "kaynak_ad": b["kaynak"],
                        "kaynak": KISA_KAYNAK.get(b["kaynak"], b["kurum"]), "baslik": baslik, "metin": govde,
                        "kaynak_url": b["url"], "alinma_tarihi": b["alinma"][:10], "lisans": b["lisans_durumu"],
                        "katman": b["katman"]})
            sayac[f"parca:{b['kaynak']}"] += 1
        sayac[f"belge:{b['kaynak']}"] += 1

    # v0'dan yeniden toplanmayanlar (ALO 191 yeni toplamada var)
    for l in open(V0, encoding="utf-8"):
        p = json.loads(l)
        if p["belge_id"].startswith("alo191") and "alo191" in yeni_kaynaklar:
            sayac["v0:alo191_yerine_yeni"] += 1
            continue
        out.append({"id": f"v0-{p['id']}", "belge_id": p["belge_id"], "kaynak_ad": "v0", "kaynak": p["kaynak"],
                    "baslik": p["belge_id"], "metin": p["metin"], "kaynak_url": p["kaynak_url"],
                    "alinma_tarihi": p["alinma_tarihi"], "lisans": p["lisans"], "katman": "A"})
        sayac["parca:v0"] += 1

    ids = [o["id"] for o in out]
    assert len(ids) == len(set(ids)), "yinelenen parça id"
    CIKTI.write_text("".join(json.dumps(o, ensure_ascii=False) + "\n" for o in out), encoding="utf-8")
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text("".join(json.dumps({k: o[k] for k in ("id", "belge_id", "kaynak_ad", "baslik", "kaynak_url",
                                                              "alinma_tarihi", "lisans")}
                                           | {"karakter": len(o["metin"]),
                                              "sha256": hashlib.sha256(o["metin"].encode()).hexdigest()},
                                           ensure_ascii=False) + "\n" for o in out), encoding="utf-8")
    uz = sorted(len(o["metin"]) for o in out)
    print(f"{len(out)} parça · {len({o['belge_id'] for o in out})} belge · karakter medyan {uz[len(uz) // 2]} · "
          f"en kısa {uz[0]} · en uzun {uz[-1]}")
    print(dict(sorted(sayac.items())))
    print("korpus sha256:", hashlib.sha256(CIKTI.read_bytes()).hexdigest()[:12])


if __name__ == "__main__":
    main()
