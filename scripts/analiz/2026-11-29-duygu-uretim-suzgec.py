"""Duygu ajanı — üretilen mesajların kör süzgeci (D-T5b).

Üretici (Sonnet) hedef etiketi bilerek yazar; süzgeç, mesajı hedefi BİLMEDEN dondurulmuş rehberle
etiketleyen eğitim etiketçisidir (Sonnet, `prompts/duygu-etiket.v2.md`). Kör etiket hedefle örtüşmeyen
mesaj eğitime girmez. Böylece üretilen verinin etiket anlamı doğal havuzun eğitim etiketleriyle aynı kalır.

    # 1) kör girdi: üretim partilerini opak id'lerle, karıştırarak etiketçi girdisine çevirir
    uv run python scripts/analiz/2026-11-29-duygu-uretim-suzgec.py girdi u-01 u-02
    # 2) sonuç: kör etiketleri hedefle karşılaştırır, kabul listesini yazar
    uv run python scripts/analiz/2026-11-29-duygu-uretim-suzgec.py sonuc u-01 u-02

Girdi adı partilerden türetilir (`uretim-u01-u02`). Eşleme `data/duygu/uretim/id-esleme.jsonl`'da
(etiketçi görmez). Kabul: `data/duygu/uretim/kabul.jsonl` (yalnız `sonuc`'a verilen partiler için yeniden
yazılır; önceki partilerin satırları korunur).
"""
import collections
import hashlib
import json
import random
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
URETIM = KOK / "data/duygu/uretim"
ETIKET = KOK / "data/duygu/etiket"
ESLEME = URETIM / "id-esleme.jsonl"
KABUL = URETIM / "kabul.jsonl"
ETIKETCI = "sonnet"


def girdi_adi(partiler: list[str]) -> str:
    return "uretim-" + "-".join(p.replace("u-", "u") for p in partiler)


def plan_hedefi(partiler: list[str]) -> dict:
    """uid → (hedef, plan satırı); çiftte uid -a / -b."""
    h = {}
    for p in partiler:
        for l in open(URETIM / "plan" / f"{p}.jsonl", encoding="utf-8"):
            s = json.loads(l)
            if s["tip"] == "cift":
                h[s["uid"] + "-a"] = (s["hedef_a"], s)
                h[s["uid"] + "-b"] = (s["hedef_b"], s)
            else:
                h[s["uid"]] = (s["hedef"], s)
    return h


def uretilenler(partiler: list[str]) -> list[dict]:
    satirlar = []
    for p in partiler:
        for l in open(URETIM / "cikti" / f"{p}.jsonl", encoding="utf-8"):
            if l.strip():
                satirlar.append(json.loads(l))
    return satirlar


def girdi(partiler: list[str]) -> None:
    hedef = plan_hedefi(partiler)
    msj = uretilenler(partiler)
    uidler = [m["uid"] for m in msj]
    eksik = sorted(set(hedef) - set(uidler))
    fazla = sorted(set(uidler) - set(hedef))
    assert not fazla and len(uidler) == len(set(uidler)), f"⛔ fazla/yinelenen uid: {fazla}"
    if eksik:
        print(f"⚠️ üretilmemiş uid: {eksik}")
    esleme = {}
    if ESLEME.exists():
        for l in open(ESLEME, encoding="utf-8"):
            r = json.loads(l)
            esleme[r["uid"]] = r["id"]
    for m in msj:
        esleme[m["uid"]] = hashlib.sha1(f"uretim|{m['uid']}".encode()).hexdigest()[:12]
    ESLEME.write_text("".join(json.dumps({"uid": u, "id": i}, ensure_ascii=False) + "\n"
                              for u, i in sorted(esleme.items())), encoding="utf-8")
    rng = random.Random(hashlib.sha1("|".join(partiler).encode()).hexdigest())
    rng.shuffle(msj)
    ad = girdi_adi(partiler)
    (ETIKET / "girdi" / f"{ad}.jsonl").write_text(
        "".join(json.dumps({"id": esleme[m["uid"]], "metin": m["metin"]}, ensure_ascii=False) + "\n"
                for m in msj), encoding="utf-8")
    print(f"{ad}: {len(msj)} mesaj → data/duygu/etiket/girdi/{ad}.jsonl")


def sonuc(partiler: list[str]) -> None:
    hedef = plan_hedefi(partiler)
    msj = {m["uid"]: m for m in uretilenler(partiler)}
    id_uid = {}
    for l in open(ESLEME, encoding="utf-8"):
        r = json.loads(l)
        id_uid[r["id"]] = r["uid"]
    ad = girdi_adi(partiler)
    kor = {}
    for l in open(ETIKET / ETIKETCI / f"{ad}.jsonl", encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            kor[id_uid[r["id"]]] = r
    eksik = [u for u in msj if u not in kor]
    assert not eksik, f"⛔ kör etiketi olmayan {len(eksik)} mesaj"

    sayac = collections.defaultdict(lambda: [0, 0])
    kabul, red = [], []
    for u, m in msj.items():
        h, s = hedef[u]
        k = kor[u]["etiket"]
        tut = k == h
        anahtarlar = [f"tip={s['tip']}", f"hedef={h}", f"yazim={s['yazim']}"]
        if s["tip"] == "cift":
            anahtarlar.append(f"cift={s['hedef_a']}→{s['hedef_b']} {s['kural']}")
        if s.get("isaret") and h == "pozitif":
            anahtarlar.append(f"pozitif/{s['isaret']}")
        if s.get("risk_ipucu"):
            anahtarlar.append("risk_ipucu")
        for a in ["toplam", *anahtarlar]:
            sayac[a][0] += tut
            sayac[a][1] += 1
        kayit = {"uid": u, "id": kor[u]["id"], "metin": m["metin"], "hedef": h, "kor_etiket": k,
                 "emin": kor[u]["emin"], "tip": s["tip"], "yazim": s["yazim"]}
        (kabul if tut else red).append(kayit)

    print(f"## {ad}: kör etiket = hedef\n")
    for a, (t, n) in sorted(sayac.items(), key=lambda x: (x[0] != "toplam", x[0])):
        print(f"  {a:<32} {t:>4}/{n:<4} %{100 * t / n:.0f}")
    ciftler = collections.defaultdict(dict)
    for r in kabul + red:
        if r["tip"] == "cift":
            ciftler[r["uid"][:-2]][r["uid"][-1]] = r["hedef"] == r["kor_etiket"]
    if ciftler:
        print(f"\n  çiftin iki üyesi de tuttu: {sum(all(v.values()) for v in ciftler.values())}/{len(ciftler)}")
    print("\nreddedilenler:")
    for r in red:
        print(f"- {r['uid']} hedef={r['hedef']} kör={r['kor_etiket']}{'' if r['emin'] else '?'} «{r['metin'][:200]}»")

    onceki = []
    if KABUL.exists():
        onceki = [json.loads(l) for l in open(KABUL, encoding="utf-8")
                  if json.loads(l)["uid"].split("-")[0] not in {p.replace("-", "") for p in partiler}]
    KABUL.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in onceki + kabul), encoding="utf-8")
    print(f"\nkabul: +{len(kabul)} (toplam {len(onceki) + len(kabul)}) → {KABUL.relative_to(KOK)}")


if __name__ == "__main__":
    {"girdi": girdi, "sonuc": sonuc}[sys.argv[1]](sys.argv[2:])
