"""Duygu analizi ajanı — mesaj havuzu ve bölmeler (D-T2).

İki kaynaktaki KULLANICI mesajlarını toplar, tekilleştirir ve sohbet düzeyinde bölmelere ayırır:

- `datasets/v0.2.1/train.jsonl` — BıRAG sohbet verisi (düzgün yazım; RAG dilimleri bilgi sorusu ağırlıklı)
- `data/candidates/nuks/kayit/parca001..072.C.jsonl` — nüks sohbetleri (diakritiksiz, gündelik yazım).
  Parça 73–80 alınmaz: C aşaması tamamlanmadı.

Bölmeler (aynı sohbetin bütün mesajları AYNI bölmeye düşer — stil / bağlam sızıntısı yok):

- `test`   — 300 mesaj, locked; rehber dondurulmadan etiketlenmez
- `pilot`  — 100 mesaj, rehberin sınanması
- `egitim` — 3.000 mesaj, etiketlenecek eğitim + dev havuzu
- `pilot2` — 100 mesaj, rehber v2'nin TAZE sınaması (v2 kuralları pilot-01 okunarak yazıldı);
  ana bölmeden SONRA `yedek`ten ayrı bir rng ile alınır — öteki bölmeler ve partiler değişmez
- `yedek`  — geri kalanı; gerekirse eğitim havuzu buradan büyütülür

RAG dilimlerinde kullanıcı mesajına gömülü `<context …>…</context>` pasajı çıkarılır: uygulamada
duygu ajanına yalnız kullanıcının kendi yazdığı metin gider. Her bölmede iki kaynak yarı yarıya. Etiketçiye giden dosyalarda yalnız opak `id` + `metin` vardır
(kaynak, senaryo, bağımlılık türü yok — kör etiketleme).

    uv run python scripts/analiz/2026-11-29-duygu-havuz.py
"""
import collections
import hashlib
import json
import random
import re
import unicodedata
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
BIRAG = KOK / "datasets/v0.2.1/train.jsonl"
NUKS = KOK / "data/candidates/nuks/kayit"
NUKS_SON_PARCA = 72
CIKTI = KOK / "data/duygu"
TOHUM = 20261129
BOYUT = {"test": 300, "pilot": 100, "egitim": 3000}
PILOT2 = 100
PARTI = 100  # etiketçi alt ajan başına mesaj
BAGLAM = re.compile(r"<context[^>]*>.*?</context>\s*", re.S)
UZUN_SINIR = 1500  # karakter; BERT girdisi 512 token, üstü havuza alınmaz


def opak_id(*parca: str) -> str:
    return hashlib.sha1("|".join(parca).encode()).hexdigest()[:12]


def anahtar(metin: str) -> str:
    """Tekilleştirme anahtarı: küçük harf, diakritiksiz, yalnız harf/rakam."""
    m = metin.replace("İ", "i").replace("I", "ı").lower()
    m = unicodedata.normalize("NFKD", m.replace("ı", "i"))
    m = "".join(c for c in m if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", m).strip()


def birag_mesajlari():
    for l in open(BIRAG, encoding="utf-8"):
        r = json.loads(l)
        sira = 0
        for m in r["messages"]:
            if m["role"] != "user":
                continue
            sira += 1
            yield {
                "id": opak_id("birag-v0.2.1", r["id"], str(sira)),
                "kaynak": "birag-v0.2.1",
                "sohbet": f"birag-v0.2.1/{r['id']}",
                "tur": sira,
                "metin": BAGLAM.sub("", m["content"]).strip(),
                "meta": {k: r.get(k) for k in ("slice", "scenario", "addiction_type", "age_group", "talk_type")}
                | {"baglam_cikarildi": "<context" in m["content"]},
            }


def nuks_mesajlari():
    for n in range(1, NUKS_SON_PARCA + 1):
        for l in open(NUKS / f"parca{n:03d}.C.jsonl", encoding="utf-8"):
            r = json.loads(l)
            sira = 0
            for satir in r["state"].split("\n"):
                if not satir.startswith("Kullanıcı: "):
                    continue
                sira += 1
                yield {
                    "id": opak_id("nuks", r["id"], str(sira)),
                    "kaynak": "nuks",
                    "sohbet": f"nuks/{r['id']}",
                    "tur": sira,
                    "metin": satir[len("Kullanıcı: "):].strip(),
                    "meta": {"parca": n, "nuks_bolme": r["bolme"]},
                }


def main() -> None:
    gorulen, havuz, sayac = set(), [], collections.Counter()
    for m in [*birag_mesajlari(), *nuks_mesajlari()]:
        sayac[(m["kaynak"], "ham")] += 1
        if not m["metin"]:
            sayac[(m["kaynak"], "bos")] += 1
            continue
        if len(m["metin"]) > UZUN_SINIR:
            sayac[(m["kaynak"], "uzun")] += 1
            continue
        k = anahtar(m["metin"])
        if k in gorulen:
            sayac[(m["kaynak"], "yinelenen")] += 1
            continue
        gorulen.add(k)
        havuz.append(m)
    ids = [m["id"] for m in havuz]
    assert len(ids) == len(set(ids)), "yinelenen opak id"

    # Sohbet düzeyinde bölme: kaynak başına sohbetler karıştırılır, bölmeler sırayla doldurulur.
    rng = random.Random(TOHUM)
    bolme_of = {}
    for kaynak in ("birag-v0.2.1", "nuks"):
        sohbetler = collections.defaultdict(list)
        for m in havuz:
            if m["kaynak"] == kaynak:
                sohbetler[m["sohbet"]].append(m)
        sira = sorted(sohbetler)
        rng.shuffle(sira)
        hedef = {b: n // 2 for b, n in BOYUT.items()}
        dolu = collections.Counter()
        for s in sira:
            msj = sohbetler[s]
            b = next((b for b in BOYUT if dolu[b] + len(msj) <= hedef[b]), None)
            if b is None:
                b = "yedek" if all(dolu[x] >= hedef[x] for x in BOYUT) else None
            if b is None:
                b = "yedek"  # sığmayan uzun sohbet; küçükler sonraki bölmeleri doldurmaya devam eder
            for m in msj:
                bolme_of[m["id"]] = b
            dolu[b] += len(msj)

    # pilot2: yedekten, ayrı rng (ana rng akışı değişmesin), sohbet düzeyinde, kaynak başına yarı yarıya.
    rng2 = random.Random(TOHUM + 2)
    for kaynak in ("birag-v0.2.1", "nuks"):
        sohbetler = collections.defaultdict(list)
        for m in havuz:
            if m["kaynak"] == kaynak and bolme_of[m["id"]] == "yedek":
                sohbetler[m["sohbet"]].append(m)
        sira = sorted(sohbetler)
        rng2.shuffle(sira)
        dolu = 0
        for s in sira:
            if dolu + len(sohbetler[s]) > PILOT2 // 2:
                continue
            for m in sohbetler[s]:
                bolme_of[m["id"]] = "pilot2"
            dolu += len(sohbetler[s])
            if dolu == PILOT2 // 2:
                break

    for m in havuz:
        m["bolme"] = bolme_of[m["id"]]

    CIKTI.mkdir(parents=True, exist_ok=True)
    (CIKTI / "havuz.jsonl").write_text(
        "".join(json.dumps(m, ensure_ascii=False) + "\n" for m in havuz), encoding="utf-8")

    # Kör etiketçi girdileri: bölme başına 100'lük partiler, sıra karıştırılmış.
    girdi = CIKTI / "etiket/girdi"
    girdi.mkdir(parents=True, exist_ok=True)
    partiler = {}
    for b in BOYUT:
        uyeler = [m for m in havuz if m["bolme"] == b]
        rng.shuffle(uyeler)
        for i in range(0, len(uyeler), PARTI):
            ad = f"{b}-{i // PARTI + 1:02d}"
            parca = uyeler[i:i + PARTI]
            (girdi / f"{ad}.jsonl").write_text(
                "".join(json.dumps({"id": m["id"], "metin": m["metin"]}, ensure_ascii=False) + "\n"
                        for m in parca), encoding="utf-8")
            partiler[ad] = len(parca)
    uyeler = [m for m in havuz if m["bolme"] == "pilot2"]
    rng2.shuffle(uyeler)
    (girdi / "pilot-02.jsonl").write_text(
        "".join(json.dumps({"id": m["id"], "metin": m["metin"]}, ensure_ascii=False) + "\n" for m in uyeler),
        encoding="utf-8")
    partiler["pilot-02"] = len(uyeler)

    dagilim = collections.Counter((m["bolme"], m["kaynak"]) for m in havuz)
    manifest = {
        "betik": "scripts/analiz/2026-11-29-duygu-havuz.py",
        "tohum": TOHUM,
        "girdiler": {
            str(BIRAG.relative_to(KOK)): hashlib.sha256(BIRAG.read_bytes()).hexdigest(),
            f"{NUKS.relative_to(KOK)}/parca001..{NUKS_SON_PARCA:03d}.C.jsonl": hashlib.sha256(
                b"".join((NUKS / f"parca{n:03d}.C.jsonl").read_bytes()
                         for n in range(1, NUKS_SON_PARCA + 1))).hexdigest(),
        },
        "ayiklama": {f"{k}/{n}": v for (k, n), v in sorted(sayac.items())},
        "havuz": len(havuz),
        "bolme": {f"{b}/{k}": v for (b, k), v in sorted(dagilim.items())},
        "partiler": partiler,
    }
    (CIKTI / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
