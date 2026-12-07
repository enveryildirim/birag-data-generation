"""RAG v0 korpusu — ilk sürüm (A katmanı, 12 resmi sayfa).

Strateji (2026-12-07, kullanıcı): önce sistemi uçtan uca kur, bilgi tabanını zamanla büyüt. v0 yalnız
`data/rag/a-katmani/chunks.jsonl` (A1+A2, 2026-09-15 çekildi, lisans: kamuya açık kurum sayfaları).

Düzeltme: eski parçalayıcı 700 karakterde sözcük ortasından kesmiş («avcılığına gönderilir.» 22 karakter).
Aynı belgede, küçük harfle / sözcük ortasından başlayan ya da 120 karakterden kısa parça bir öncekine eklenir.

Çıktı `data/rag/v0/korpus.jsonl`: `id` · `belge_id` · `kaynak` (bağlam etiketindeki kısa ad) · `metin` ·
`kaynak_url` · `alinma_tarihi`.

    uv run python scripts/analiz/2026-12-07-rag-v0-korpus.py
"""
import hashlib
import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
GIRDI = KOK / "data/rag/a-katmani/chunks.jsonl"
CIKTI = KOK / "data/rag/v0/korpus.jsonl"
KISA = 120


def kisa_kaynak(k: str) -> str:
    """«T.C. Sağlık Bakanlığı — ALO 191 — …» → ilk iki parça: bağlam etiketi kısa kalsın."""
    parcalar = [p.strip() for p in k.split("—")]
    return " — ".join(parcalar[:2])


def kirinti(onceki: dict | None, p: dict) -> bool:
    if onceki is None or onceki["belge_id"] != p["belge_id"]:
        return False
    m = p["metin"].lstrip()
    return len(m) < KISA or (m[:1].islower() and not onceki["metin"].rstrip().endswith((".", "?", "!", ":")))


def main() -> None:
    ham = [json.loads(l) for l in open(GIRDI, encoding="utf-8")]
    birlesik = []
    for p in ham:
        if kirinti(birlesik[-1] if birlesik else None, p):
            onceki = birlesik[-1]
            ek = p["metin"].strip()
            bitisik = not onceki["metin"].rstrip().endswith((".", "?", "!", ":"))
            onceki["metin"] = onceki["metin"].rstrip() + ("" if bitisik else "\n") + ek
            onceki["parcalar"].append(p["chunk_no"])
        else:
            birlesik.append({**p, "metin": p["metin"].strip(), "parcalar": [p["chunk_no"]]})
    out = []
    for i, p in enumerate(birlesik, 1):
        out.append({"id": f"v0-{i:03d}", "belge_id": p["belge_id"], "parcalar": p["parcalar"],
                    "kaynak": kisa_kaynak(p["kaynak"]), "metin": p["metin"], "kaynak_url": p["kaynak_url"],
                    "alinma_tarihi": p["alinma_tarihi"], "lisans": p["lisans"]})
    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    CIKTI.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out), encoding="utf-8")
    print(f"{len(ham)} ham parça → {len(out)} pasaj · {len({r['belge_id'] for r in out})} belge · "
          f"sha256 {hashlib.sha256(CIKTI.read_bytes()).hexdigest()[:16]}")
    for r in out:
        print(f"  {r['id']} {r['belge_id']:<36} {r['parcalar']} {len(r['metin']):>4} kr · {r['kaynak']}")


if __name__ == "__main__":
    main()
