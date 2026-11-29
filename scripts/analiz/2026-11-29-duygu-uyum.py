"""Duygu etiketçileri arası uyum (D-T3 pilot, D-T4 test).

Aynı partiyi etiketleyen iki etiketçinin çıktısını denetler ve karşılaştırır: eksik / fazla / geçersiz
satır, sınıf dağılımı, yüzde uyum, Cohen κ (`cohen1960kappa`), karışıklık matrisi, `emin: false`
oranı ve uyuşmazlık listesi (metinle birlikte). Kaynak (`birag-v0.2.1` / `nuks`) kırılımı havuzdan
okunur — etiketçiler bunu görmedi.

    uv run python scripts/analiz/2026-11-29-duygu-uyum.py pilot-01 sonnet haiku
    uv run python scripts/analiz/2026-11-29-duygu-uyum.py pilot-01 sonnet haiku opus   # üçlü: ikili κ,
        # Fleiss κ (`fleiss1971measuring`), çoğunluk oyu, oy birliği olmayanların listesi
"""
import collections
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
ETIKET = KOK / "data/duygu/etiket"
SINIF = ("pozitif", "notr", "negatif")


def oku(etiketci: str, parti: str, beklenen: list[str]) -> dict:
    yol = ETIKET / etiketci / f"{parti}.jsonl"
    satirlar, hatalar = {}, []
    for i, l in enumerate(open(yol, encoding="utf-8"), 1):
        if not l.strip():
            continue
        try:
            r = json.loads(l)
        except json.JSONDecodeError:
            hatalar.append(f"satır {i}: JSON değil")
            continue
        if r.get("etiket") not in SINIF or not isinstance(r.get("emin"), bool):
            hatalar.append(f"satır {i}: geçersiz etiket / emin: {l.strip()[:80]}")
            continue
        if r["id"] in satirlar:
            hatalar.append(f"satır {i}: yinelenen id {r['id']}")
        satirlar[r["id"]] = r
    eksik = [i for i in beklenen if i not in satirlar]
    fazla = [i for i in satirlar if i not in set(beklenen)]
    if hatalar or eksik or fazla:
        print(f"⛔ {etiketci}/{parti}: {len(hatalar)} hata · {len(eksik)} eksik · {len(fazla)} fazla")
        for h in hatalar[:10]:
            print("   ", h)
    return satirlar


def kappa(a: list[str], b: list[str]) -> float:
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = collections.Counter(a), collections.Counter(b)
    pe = sum(ca[s] * cb[s] for s in SINIF) / n ** 2
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def main(parti: str, e1: str, e2: str) -> None:
    girdi = [json.loads(l) for l in open(ETIKET / "girdi" / f"{parti}.jsonl", encoding="utf-8")]
    ids = [g["id"] for g in girdi]
    metin = {g["id"]: g["metin"] for g in girdi}
    kaynak = {}
    for l in open(KOK / "data/duygu/havuz.jsonl", encoding="utf-8"):
        r = json.loads(l)
        kaynak[r["id"]] = r["kaynak"]

    a, b = oku(e1, parti, ids), oku(e2, parti, ids)
    ortak = [i for i in ids if i in a and i in b]
    la, lb = [a[i]["etiket"] for i in ortak], [b[i]["etiket"] for i in ortak]
    n = len(ortak)

    print(f"\n## {parti}: {e1} ↔ {e2} · {n} ortak mesaj\n")
    for ad, s, l in ((e1, a, la), (e2, b, lb)):
        c = collections.Counter(l)
        emin_degil = sum(not s[i]["emin"] for i in ortak)
        print(f"{ad:>8}: " + " · ".join(f"{k} {c[k]}" for k in SINIF) + f" · emin değil {emin_degil}")
    uyum = sum(x == y for x, y in zip(la, lb))
    print(f"\nuyum: {uyum}/{n} = %{100 * uyum / n:.1f} · Cohen κ = {kappa(la, lb):.3f}")
    for k in ("birag-v0.2.1", "nuks"):
        alt = [j for j, i in enumerate(ortak) if kaynak.get(i) == k]
        if alt:
            x, y = [la[j] for j in alt], [lb[j] for j in alt]
            print(f"  {k:>13}: %{100 * sum(p == q for p, q in zip(x, y)) / len(alt):.1f} · κ {kappa(x, y):.3f} (n={len(alt)})")
    ikisi_emin = [j for j, i in enumerate(ortak) if a[i]["emin"] and b[i]["emin"]]
    if ikisi_emin:
        print(f"  ikisi de emin: %{100 * sum(la[j] == lb[j] for j in ikisi_emin) / len(ikisi_emin):.1f} (n={len(ikisi_emin)})")

    print(f"\nkarışıklık (satır {e1}, sütun {e2}):")
    print(" " * 9 + "".join(f"{s:>9}" for s in SINIF))
    m = collections.Counter(zip(la, lb))
    for s in SINIF:
        print(f"{s:>9}" + "".join(f"{m[(s, t)]:>9}" for t in SINIF))

    print("\nuyuşmazlıklar:")
    for i in ortak:
        if a[i]["etiket"] != b[i]["etiket"]:
            print(f"- [{kaynak.get(i, '?')[:5]}] {i} · {e1}={a[i]['etiket']}{'' if a[i]['emin'] else '?'} "
                  f"({a[i].get('gerekce', '')}) · {e2}={b[i]['etiket']}{'' if b[i]['emin'] else '?'} "
                  f"({b[i].get('gerekce', '')})\n    «{metin[i][:300]}»")


def fleiss(tablo: list[list[str]]) -> float:
    n, k = len(tablo), len(tablo[0])
    p_i = []
    pj = collections.Counter()
    for satir in tablo:
        c = collections.Counter(satir)
        pj.update(c)
        p_i.append((sum(v * v for v in c.values()) - k) / (k * (k - 1)))
    pbar = sum(p_i) / n
    pe = sum((pj[s] / (n * k)) ** 2 for s in SINIF)
    return (pbar - pe) / (1 - pe) if pe < 1 else 1.0


def coklu(parti: str, etiketciler: list[str]) -> None:
    """`parti` virgülle birden çok parti olabilir: test-01,test-02,test-03."""
    partiler = parti.split(",")
    parti_ids = {p: [json.loads(l)["id"] for l in open(ETIKET / "girdi" / f"{p}.jsonl", encoding="utf-8")]
                 for p in partiler}
    girdi = [json.loads(l) for p in partiler for l in open(ETIKET / "girdi" / f"{p}.jsonl", encoding="utf-8")]
    ids = [g["id"] for g in girdi]
    metin = {g["id"]: g["metin"] for g in girdi}
    kaynak = {}
    for l in open(KOK / "data/duygu/havuz.jsonl", encoding="utf-8"):
        r = json.loads(l)
        kaynak[r["id"]] = r["kaynak"]
    L = {e: {k: v for p in partiler for k, v in oku(e, p, parti_ids[p]).items()} for e in etiketciler}
    ortak = [i for i in ids if all(i in L[e] for e in etiketciler)]
    n = len(ortak)
    print(f"\n## {parti}: {' · '.join(etiketciler)} · {n} ortak mesaj\n")
    for e in etiketciler:
        c = collections.Counter(L[e][i]["etiket"] for i in ortak)
        print(f"{e:>8}: " + " · ".join(f"{k} {c[k]}" for k in SINIF)
              + f" · emin değil {sum(not L[e][i]['emin'] for i in ortak)}")
    print("\nikili κ:")
    for x in range(len(etiketciler)):
        for y in range(x + 1, len(etiketciler)):
            a, b = etiketciler[x], etiketciler[y]
            la, lb = [L[a][i]["etiket"] for i in ortak], [L[b][i]["etiket"] for i in ortak]
            print(f"  {a}–{b}: %{100 * sum(p == q for p, q in zip(la, lb)) / n:.1f} · κ {kappa(la, lb):.3f}")
    tablo = [[L[e][i]["etiket"] for e in etiketciler] for i in ortak]
    dag = collections.Counter(len(set(t)) for t in tablo)
    print(f"\nFleiss κ = {fleiss(tablo):.3f} · oy birliği {dag[1]} · bölünmüş {dag[2]} · hepsi farklı {dag[3]}")
    for k in ("birag-v0.2.1", "nuks"):
        alt = [t for i, t in zip(ortak, tablo) if kaynak.get(i) == k]
        if alt:
            print(f"  {k:>13}: Fleiss κ {fleiss(alt):.3f} · oy birliği {sum(len(set(t)) == 1 for t in alt)}/{len(alt)}")
    cogunluk = {}
    for i, t in zip(ortak, tablo):
        s, v = collections.Counter(t).most_common(1)[0]
        cogunluk[i] = s if v * 2 > len(t) else None
    print("çoğunluk etiketi: " + " · ".join(
        f"{s} {sum(v == s for v in cogunluk.values())}" for s in SINIF)
          + f" · çoğunluk yok {sum(v is None for v in cogunluk.values())}")
    print("çoğunlukla aynı: " + " · ".join(
        f"{e} {sum(L[e][i]['etiket'] == cogunluk[i] for i in ortak)}" for e in etiketciler))
    print("\noy birliği olmayanlar:")
    for i, t in zip(ortak, tablo):
        if len(set(t)) > 1:
            print(f"- [{kaynak.get(i, '?')[:5]}] {i} · " + " · ".join(
                f"{e}={L[e][i]['etiket']}{'' if L[e][i]['emin'] else '?'}" for e in etiketciler)
                  + f"\n    «{metin[i][:300]}»\n    " + " | ".join(
                f"{e[0].upper()}: {L[e][i].get('gerekce', '')}" for e in etiketciler))


if __name__ == "__main__":
    if len(sys.argv) > 4:
        coklu(sys.argv[1], sys.argv[2:])
    else:
        main(*sys.argv[1:4])
