"""Nüks ara eğitim dışa aktarımı (T10 sırasında, dondurma ÖNCESİ).

Parça 1..N'nin C-birleşik kayıtlarını (`data/candidates/nuks/kayit/parcaNNN.C.jsonl`) tek dosyaya toplar:
Unsloth'a giden `state` · `questions` · `gold` ve bölme için `id` · `bolme`. Profil ve meta dışarıda kalır (sızıntı yok).
Bu, T11'in dondurulmuş veri seti DEĞİLDİR: kapılar / TF-IDF denetimi / Data Card yok; ara eğitim ve öğrenme eğrisi
noktası için. Çıktı dosyası Colab'da Drive'dan okunur (`notebooks/nuks-ara-egitim.ipynb`).

    uv run python scripts/analiz/2026-11-28-nuks-ara-disa-aktar.py 40
"""
import collections
import hashlib
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
KAYIT = KOK / "data/candidates/nuks/kayit"
CIKTI = KOK / "data/nuks/ara"


def main(son: int) -> None:
    eksik = [n for n in range(1, son + 1) if not (KAYIT / f"parca{n:03d}.C.jsonl").exists()]
    if eksik:
        sys.exit(f"⛔ C-birleşik kaydı olmayan parça(lar): {eksik}")
    satirlar, surum = [], collections.Counter()
    for n in range(1, son + 1):
        for l in open(KAYIT / f"parca{n:03d}.C.jsonl", encoding="utf-8"):
            r = json.loads(l)
            satirlar.append({"id": r["id"], "bolme": r["bolme"], "state": r["state"],
                             "questions": r["questions"], "gold": r["gold"]})
            p = r.get("meta", {}).get("prompt", {})
            surum[" · ".join(f"{k} {Path(v).stem.split('.')[-1]}" for k, v in sorted(p.items()) if k in "ABC")] += 1
    ids = [r["id"] for r in satirlar]
    assert len(ids) == len(set(ids)), "yinelenen id"

    CIKTI.mkdir(parents=True, exist_ok=True)
    yol = CIKTI / f"nuks-ara-p{son:03d}.jsonl"
    metin = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in satirlar)
    yol.write_text(metin, encoding="utf-8")

    dagilim = collections.Counter((r["bolme"], r["gold"]["relapse_risk"]["label"]) for r in satirlar)
    manifest = {
        "dosya": yol.name, "parca": [1, son], "satir": len(satirlar),
        "sha256_16": hashlib.sha256(metin.encode()).hexdigest()[:16],
        "bolme": dict(collections.Counter(r["bolme"] for r in satirlar)),
        "bolme_x_relapse_risk": {f"{b}/{e}": c for (b, e), c in sorted(dagilim.items())},
        "brif_surumleri": dict(surum),
        "not": "Ara dışa aktarım (T10 sürerken). Dondurulmuş veri seti değil — T11 kapıları ve TF-IDF denetimi yok.",
    }
    (CIKTI / f"nuks-ara-p{son:03d}.manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(int(sys.argv[1]))
