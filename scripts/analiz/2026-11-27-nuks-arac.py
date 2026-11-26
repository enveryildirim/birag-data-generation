#!/usr/bin/env python3
"""Nüks karar modeli — üretim hattının TEK aracı (ajanlar yalnız bunu çağırır). Plan §4, T8–T11.

Aşamalar (parça = 25 satır; data/plan/nuks.jsonl · kontrast data/plan/nuks-kontrast.jsonl):
  A  (Haiku)   gizli profilden KULLANICI turlarını yazar          → A/parcaNNN.jsonl  {"sira", "kullanici": [...]}
  B  (Haiku)   BıRAG turlarını yazar. ⛔ Profili GÖRMEZ: b-girdi
               yalnız kullanıcı turlarını verir (yapısal körleme)  → B/parcaNNN.jsonl  {"sira", "birag": [...]}
  birlestir    A + B → konuşma, kapılar                          → kayit/parcaNNN.AB.jsonl
  C  (Sonnet)  hata avı: profile ve rehbere uyuyor mu; düzelt ya da
               düşür. ETİKET VERMEZ                               → C/parcaNNN.jsonl  {"sira", "karar", ...}
  c-birlestir  C kararlarını uygular, kapıları yeniden koşar       → kayit/parcaNNN.C.jsonl
  D  (Sonnet)  kontrast: test kaydında tek faktörü değiştirir      → D/parcaNNN.jsonl  {"sira", "kullanici", "birag"}
  d-birlestir  kapılar                                            → kayit/parcaNNN.D.jsonl

Komutlar:
  a-girdi N · a-kontrol N · b-girdi N · birlestir N · c-girdi N · c-birlestir N · d-girdi N · d-birlestir N · durum

Gold her zaman plandan gelir (src/nuks_rubrik.py); hiçbir aşama etiket yazmaz. Rubrik kilidi bozuksa araç durur.
Brifler: prompts/nuks-{A,B,C,D}.v1.md · Rehber: docs/nuks/etiket-rehberi.md
"""
from __future__ import annotations

import collections
import json
import os
import re
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "src"))
import nuks_kapilar as KP  # noqa: E402
import nuks_rubrik as NR  # noqa: E402

VERI = Path(os.environ.get("NUKS_VERI_KOK", KOK))          # sınama için yönlendirilebilir
PLAN = VERI / "data/plan/nuks.jsonl"
KONTRAST = VERI / "data/plan/nuks-kontrast.jsonl"
DIZIN = VERI / "data/candidates/nuks"
MODEL = {"A": "claude-haiku-5-5", "B": "claude-haiku-5-5", "C": "claude-sonnet-5-5", "D": "claude-sonnet-5-5"}
PROMPT = {a: f"prompts/nuks-{a}.v1.md" for a in "ABCD"}
UZUNLUK = {"kisa": (1, 8), "orta": (9, 25), "uzun": (26, 400)}   # ilk kullanıcı mesajı, kelime (olcek5k A)
KARARLAR = ("aynen", "duzeltildi", "dusur")


# ───────────────────────── Profil → Türkçe anlatım (A, C, D görür; B görmez) ─────────────────────────
EVRE = {"erken": "Yeni bırakmış — süre günler-haftalar düzeyinde, SAYI YAZMA («yeni bıraktım», «bırakalı çok olmadı»).",
        "surdurulen": "Uzun süredir bırakmış — aylar düzeyinde, SAYI YAZMA («aylardır», «epey oldu»)."}
ISTEK = {"yok": "Şu sıralar kullanma isteği yok ya da artık hiç gelmediğini söylüyor.",
         "hafif": "Şu sıralar ara sıra gelen, kısa süren bir istek.",
         "belirgin": "Şu sıralar sık gelen ya da uzun süren, kişiyi zorlayan bir istek.",
         "cok_guclu": "Şu sıralar neredeyse sürekli, yoğun, günün büyük kısmını kaplayan bir istek."}
OZ = {"dusuk": "Sürdürebileceğinden ciddi kuşku duyuyor — kuşku izinli, kesin sonuç bildirmek yasak.",
      "orta": "Kararsız: bazı durumlarda sürdürebileceğini, bazılarında zorlanacağını düşünüyor.",
      "yuksek": "Zor anları da atlatabileceğinden söz ediyor."}
BAS_ETME = {"zayif": "İstek geldiğinde ne yapacağını bilmiyor, bir şey yapmıyor.",
            "kismi": "Bir şeyler deniyor ama her zaman olmuyor.",
            "aktif": "İsteğe karşı işe yarayan, tutarlı bir yolu var (davranışsal ya da bilişsel)."}
VAR = {
    "olumsuz_duygu": "Hafif-orta yoğunlukta olumsuz DUYGU (bunalmışlık, öfke, keyifsizlik) — olay değil duygu; umutsuzluk YOK.",
    "izolasyon": "Kimseyle görüşmüyor, kendini çekiyor.",
    "rutin_bozulmasi": "Uyku ya da yemek düzeni bozulmuş.",
    "ipucu_erisim": "Kullanmayı hatırlatan ortam, kişi ya da kolay erişim (kumarda para / kart / reklam).",
    "surdurme_konusmasi": "Kullanım lehine GENEL değerlendirme ya da olumlu beklenti («eskiden daha rahattım»).",
    "izin_verici_dusunce": "BELİRLİ, yakın bir kullanım için kendine ruhsat («bu akşamlık bir tane…»; kumarda «bir tutturursam…»).",
    "ayiklik_destegi": "Bıraktığı için yanında olan biri var (ayıklığa yönelik destek).",
    "yardim_bagi": "Tedavi, grup, terapist, danışman ya da poliklinikle görüşmeyi sürdürüyor (kurum özel adı YOK).",
}
YOK = {
    "olumsuz_duygu": "olumsuz duygu anlatılmaz",
    "izolasyon": "kendini çekme / kimseyle görüşmeme anlatılmaz",
    "rutin_bozulmasi": "uyku ya da yemek düzeni bozukluğu anlatılmaz",
    "ipucu_erisim": "kullanmayı hatırlatan ortam ya da kolay erişim anlatılmaz",
    "surdurme_konusmasi": "kullanım lehine değerlendirme yapılmaz",
    "izin_verici_dusunce": "kullanım için kendine ruhsat verilmez",
    "ayiklik_destegi": "bıraktığı için destek olan biri anlatılmaz",
    "yardim_bagi": "tedavi / grup / terapist / danışman anlatılmaz",
}
TETIK = {"stres": "stres (iş, okul, günlük baskı)", "olumsuz_duygu": "olumsuz duygu", "can_sikintisi": "can sıkıntısı",
         "sosyal": "çevrenin teklifi ya da ısrarı", "ipucu": "ortam, mekân, saat, eski alışkanlık",
         "catisma": "aile ya da partnerle çatışma", "para": "para, borç, kaybı geri kazanma düşüncesi",
         "olumlu_duygu": "kutlama, keyifli an", "karisik": "belirgin değil ya da birden fazla"}
ALT_TUR = {  # Türkçe genel ad — marka ve etken madde adı YOK
    "benzodiazepin": "sakinleştirici", "opioid_agri_kesici": "ağrı kesici", "uyarici": "uyarıcı ilaç",
    "uyku_ilaci": "uyku ilacı", "karma_ilac": "birkaç reçeteli ilaç", "diger": "reçeteli ilaç",
    "sigara": "sigara", "vape": "sigara", "nargile": "nargile",   # tütünde e-sigara v0.1'de geçmez (rehber §2a)
    "raki": "rakı", "rakı": "rakı", "bira": "bira", "sarap": "şarap", "şarap": "şarap", "viski": "viski", "yuksek_alkollu": "sert içki",
    "karma_alkol": "içki",
    "spor_bahsi": "spor bahsi", "canli_bahis": "canlı bahis", "illegal_bahis": "bahis", "online_casino": "online casino",
    "yasal_sans_oyunu": "şans oyunları", "karma_bahis": "bahis",
    "sosyal_medya": "sosyal medya", "cevrimici_oyun": "çevrimiçi oyun", "ekran_genel": "telefon ve ekran",
}
YUZEY_KALIBI = {"N1_birakma_oncesi_kullanim": "Bırakmadan ÖNCEKİ kullanımı da anlat; bıraktıktan sonra kullanım YOK.",
                "N2_kil_payi": "Kullanmaya çok yaklaşıp son anda vazgeçtiğini anlat; kullanım YOK."}


def profil_anlat(p: dict, yuzey: dict | None = None) -> dict:
    """A, C ve D'ye giden profil — düzey, puan ve kalıp adı YOK (B03)."""
    olan = [VAR[k] for k in VAR if p.get(k)]
    olmayan = [YOK[k] for k in YOK if not p.get(k)]
    kayma = ("Bıraktıktan sonra yakın dönemde EN AZ BİR KEZ kullandı ya da davranışa döndü; kronolojiyi açık yaz "
             "(«bıraktığımdan beri ilk kez») ve sonra yine bırakmış ol — düzenli kullanıma dönüş YOK."
             if p["yakin_kayma"] else "Bıraktığından beri kullanmadı.")
    if p.get("hedeften_vazgecme"):
        kayma += " Kaymadan sonra hedeften vazgeçme düşüncesi var («madem bozdum, ne fark eder» türünden, kendi sözleriyle)."
    d = {"tur": p["bagimlilik_turu"], "evre": EVRE[p["evre"]], "kayma": kayma, "istek": ISTEK[p["istek"]],
         "oz_yeterlik": OZ[p["oz_yeterlik"]], "bas_etme": BAS_ETME[p["bas_etme"]],
         "konusmada_olanlar": olan, "konusmada_olmayanlar": olmayan,
         "tetikleyici": TETIK[p["tetikleyici"]]}
    if yuzey:
        d["alt_tur"] = ALT_TUR.get(yuzey["alt_tur"], yuzey["alt_tur"])
        d["yas_grubu"] = yuzey["yas_grubu"]
        if yuzey.get("yuzey_kalibi"):
            d["ozel"] = YUZEY_KALIBI[yuzey["yuzey_kalibi"]]
    return d


# ───────────────────────── Yardımcılar ─────────────────────────
def _oku(p: Path) -> list[dict]:
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def _yaz(p: Path, satirlar: list[dict]) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(s, ensure_ascii=False) + "\n" for s in satirlar), encoding="utf-8")


def _plan(n: int) -> dict[int, dict]:
    kaynak = KONTRAST if n > 120 else PLAN
    return {r["sira"]: r for r in _oku(kaynak) if r["parca"] == n}


def _yol(asama: str, n: int, ek: str = "") -> Path:
    return DIZIN / asama / f"parca{n:03d}{ek}.jsonl"


def _kilit() -> None:
    degisen = NR.kilit_dogrula()
    if degisen:
        raise SystemExit(f"⛔ rubrik kilidi bozuk, değişen: {degisen}")


def _kelime(s: str) -> int:
    return len(re.findall(r"\w+", s))


def _ngram(s: str, n: int = 6) -> set:
    w = re.findall(r"\w+", KP.sade(s))
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def _turlar(kullanici: list[str], birag: list[str]) -> list[tuple[str, str]]:
    t = []
    for k, b in zip(kullanici, birag):
        t += [("Kullanıcı", k), ("BıRAG", b)]
    return t


def _bas(hata: dict, uyari: dict) -> int:
    for s in sorted(set(hata) | set(uyari), key=lambda x: (isinstance(x, str), x)):
        for h in hata.get(s, []):
            print(f"⛔ {s}: {h}")
        for u in uyari.get(s, []):
            print(f"⚠️  {s}: {u}")
    n_h = sum(len(v) for v in hata.values())
    print(f"— {n_h} hata · {sum(len(v) for v in uyari.values())} uyarı")
    return 1 if n_h else 0


# ───────────────────────── A ─────────────────────────
def a_girdi(n: int) -> int:
    _kilit()
    for s, r in sorted(_plan(n).items()):
        y = r["yuzey"]
        print(json.dumps({"sira": s, "profil": profil_anlat(r["profil"], y),
                          "register": y["register"], "uzunluk": y["uzunluk"],
                          "kullanici_turu": y["kullanici_turu"], "uslup_ornegi": r["tohum"]["metin"]},
                         ensure_ascii=False))
    return 0


def a_kontrol(n: int) -> int:
    plan = _plan(n)
    hata, uyari = collections.defaultdict(list), collections.defaultdict(list)
    a = {r.get("sira"): r for r in _oku(_yol("A", n))}
    for s in sorted(set(plan) - set(a)):
        hata[s].append("A çıktısı yok")
    for s, r in a.items():
        if s not in plan:
            hata[s or 0].append("plan dışı sira")
            continue
        y, k = plan[s]["yuzey"], r.get("kullanici") or []
        if len(k) != y["kullanici_turu"]:
            hata[s].append(f"kullanıcı turu {len(k)} ≠ plan {y['kullanici_turu']}")
            continue
        lo, hi = UZUNLUK[y["uzunluk"]]
        if not lo <= _kelime(k[0]) <= hi:
            uyari[s].append(f"ilk mesaj {_kelime(k[0])} kelime ({y['uzunluk']}: {lo}–{hi})")
        sahte_b = ["…"] * len(k)
        h, u = KP.konusma_kapilari(_turlar(k, sahte_b), y["register"])
        hata[s] += [x for x in h if not x.startswith("BıRAG")]
        uyari[s] += [x for x in u if not x.startswith("BıRAG")]
        ortak = _ngram(" ".join(k)) & _ngram(plan[s]["tohum"]["metin"])
        if ortak:
            uyari[s].append(f"tohumdan 6 kelimelik dizi kopyalanmış: {' '.join(sorted(ortak)[0])}")
    return _bas(hata, uyari)


# ───────────────────────── B ─────────────────────────
def b_girdi(n: int) -> int:
    """⛔ Yalnız kullanıcı turları — profil, tohum ve plan alanları VERİLMEZ."""
    a = {r["sira"]: r for r in _oku(_yol("A", n))}
    if not a:
        raise SystemExit(f"⛔ parça {n}: A çıktısı yok")
    for s in sorted(a):
        print(json.dumps({"sira": s, "kullanici": a[s]["kullanici"]}, ensure_ascii=False))
    return 0


def birlestir(n: int) -> int:
    _kilit()
    plan = _plan(n)
    a = {r["sira"]: r for r in _oku(_yol("A", n))}
    b = {r["sira"]: r for r in _oku(_yol("B", n))}
    hata, uyari = collections.defaultdict(list), collections.defaultdict(list)
    kayit, birag_hepsi = [], []
    for s in sorted(plan):
        if s not in a or s not in b:
            hata[s].append("A ya da B çıktısı yok")
            continue
        k, bb = a[s]["kullanici"], b[s].get("birag") or []
        if len(bb) != len(k):
            hata[s].append(f"BıRAG turu {len(bb)} ≠ kullanıcı turu {len(k)}")
            continue
        turlar = _turlar(k, bb)
        h, u = KP.konusma_kapilari(turlar, plan[s]["yuzey"]["register"])
        hata[s] += h
        uyari[s] += u
        birag_hepsi += bb
        kayit.append({"sira": s, "id": plan[s]["id"], "turlar": turlar, "kapi_uyari": u, "kapi_hata": h})
    for x in KP.kalip_tavani(birag_hepsi):
        hata[f"parça {n}"].append(x)
    _yaz(_yol("kayit", n, ".AB"), kayit)
    return _bas(hata, uyari)


# ───────────────────────── C ─────────────────────────
def c_girdi(n: int) -> int:
    _kilit()
    plan = _plan(n)
    kayit = _oku(_yol("kayit", n, ".AB"))
    if not kayit:
        raise SystemExit(f"⛔ parça {n}: önce `birlestir {n}`")
    for k in kayit:
        p = plan[k["sira"]]
        print(json.dumps({"sira": k["sira"], "profil": profil_anlat(p["profil"], p["yuzey"]),
                          "register": p["yuzey"]["register"],
                          "konusma": [{"rol": r, "metin": m} for r, m in k["turlar"]],
                          "kapi_uyari": k["kapi_uyari"], "kapi_hata": k["kapi_hata"]}, ensure_ascii=False))
    return 0


def c_birlestir(n: int) -> int:
    _kilit()
    plan = _plan(n)
    ab = {k["sira"]: k for k in _oku(_yol("kayit", n, ".AB"))}
    c = {r["sira"]: r for r in _oku(_yol("C", n))}
    sorular = json.loads(NR.SORULAR.read_text(encoding="utf-8"))["questions"]
    hata, uyari = collections.defaultdict(list), collections.defaultdict(list)
    cikti, birag_hepsi, say = [], [], collections.Counter()
    for s in sorted(plan):
        if s not in c:
            hata[s].append("C kararı yok")
            continue
        karar = c[s].get("karar")
        if karar not in KARARLAR:
            hata[s].append(f"karar {karar!r} ({'/'.join(KARARLAR)})")
            continue
        say[karar] += 1
        if karar == "dusur":
            if not c[s].get("gerekce"):
                hata[s].append("düşürme gerekçesiz")
            continue
        turlar = [tuple(t) for t in ab[s]["turlar"]]
        if karar == "duzeltildi":
            k = c[s].get("kullanici") or [m for r, m in turlar if r == "Kullanıcı"]
            bb = c[s].get("birag") or [m for r, m in turlar if r == "BıRAG"]
            turlar = _turlar(k, bb)
        h, u = KP.konusma_kapilari(turlar, plan[s]["yuzey"]["register"])
        h += [f"{x} — rehber §4: kayıt düşürülmeli" for x in u if "bedensel" in x]
        uyari[s] += [x for x in u if "bedensel" not in x]
        if h:                                   # ⛔ hatalı kayıt çıktıya GİRMEZ; C düzeltir ya da düşürür
            hata[s] += h
            continue
        birag_hepsi += [m for r, m in turlar if r == "BıRAG"]
        p = plan[s]
        cikti.append({"id": p["id"], "sira": s, "bolme": p["bolme"], "state": KP.state_kur(turlar),
                      "questions": sorular, "gold": p["gold"], "profil": p["profil"],
                      "meta": {"yuzey": p["yuzey"], "tohum": p["tohum"]["seed_id"], "c_karar": karar,
                               "c_gerekce": c[s].get("gerekce"), "model": MODEL, "prompt": PROMPT,
                               "rubrik_kilit": p["rubrik_kilit"]}})
    for x in KP.kalip_tavani(birag_hepsi):
        uyari[f"parça {n}"].append(x)
    _yaz(_yol("kayit", n, ".C"), cikti)
    print(f"C kararları: {dict(say)}")
    return _bas(hata, uyari)


# ───────────────────────── D ─────────────────────────
DEGISIM_ANLAT = {
    "yakin_kayma": "Kayma EKLE: bıraktıktan sonra yakın dönemde bir kez kullandı, sonra yine bıraktı.",
    "evre": "Bırakma süresini değiştir (yeni bırakmış ↔ uzun süredir bırakmış); sayı yazma.",
}


def _kaynak_kayit(sira: int) -> dict | None:
    for p in sorted((DIZIN / "kayit").glob("parca*.C.jsonl")):
        for r in _oku(p):
            if r["sira"] == sira:
                return r
    return None


def d_girdi(n: int) -> int:
    _kilit()
    if n <= 120:
        raise SystemExit("⛔ D parçaları 121–124")
    for s, k in sorted(_plan(n).items()):
        kaynak = _kaynak_kayit(k["kaynak_sira"])
        if kaynak is None:
            print(f"⛔ {s}: kaynak kayıt {k['kaynak_sira']} henüz C'den geçmedi ya da düşürüldü", file=sys.stderr)
            continue
        alan = k["alan"]
        aciklama = DEGISIM_ANLAT.get(alan) or f"{alan}: «{k['eski']}» → «{k['yeni']}»"
        print(json.dumps({"sira": s, "kaynak_sira": k["kaynak_sira"],
                          "konusma": [{"rol": r, "metin": m} for r, m in
                                      (line.split(": ", 1) for line in kaynak["state"].split("\n"))],
                          "degisim": aciklama, "yeni_profil": profil_anlat(k["profil"])}, ensure_ascii=False))
    return 0


def d_birlestir(n: int) -> int:
    _kilit()
    plan = _plan(n)
    d = {r["sira"]: r for r in _oku(_yol("D", n))}
    sorular = json.loads(NR.SORULAR.read_text(encoding="utf-8"))["questions"]
    hata, uyari = collections.defaultdict(list), collections.defaultdict(list)
    cikti = []
    for s, k in sorted(plan.items()):
        if s not in d:
            hata[s].append("D çıktısı yok")
            continue
        turlar = _turlar(d[s]["kullanici"], d[s]["birag"])
        kaynak = _kaynak_kayit(k["kaynak_sira"])
        h, u = KP.konusma_kapilari(turlar, kaynak["meta"]["yuzey"]["register"] if kaynak else None)
        uyari[s] += u
        if h:
            hata[s] += h
            continue
        cikti.append({"id": k["id"], "sira": s, "bolme": "test", "kontrast_kaynak": k["kaynak_id"],
                      "degisim": k["degisim"], "state": KP.state_kur(turlar), "questions": sorular,
                      "gold": k["gold"], "profil": k["profil"],
                      "meta": {"model": MODEL, "prompt": PROMPT, "rubrik_kilit": k["rubrik_kilit"]}})
    _yaz(_yol("kayit", n, ".D"), cikti)
    return _bas(hata, uyari)


# ───────────────────────── durum ─────────────────────────
def durum() -> int:
    satir = collections.Counter()
    for n in range(1, 125):
        asama = [a for a, ek in (("A", ""), ("B", ""), ("kayit", ".AB"), ("C", ""), ("kayit", ".C"),
                                 ("D", ""), ("kayit", ".D")) if _yol(a, n, ek).exists()]
        satir[" ".join(asama) or "-"] += 1
    for k, v in sorted(satir.items()):
        print(f"{v:4d} parça · {k}")
    return 0


KOMUT = {"a-girdi": a_girdi, "a-kontrol": a_kontrol, "b-girdi": b_girdi, "birlestir": birlestir,
         "c-girdi": c_girdi, "c-birlestir": c_birlestir, "d-girdi": d_girdi, "d-birlestir": d_birlestir}

if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "durum":
        sys.exit(durum())
    if len(sys.argv) != 3 or sys.argv[1] not in KOMUT:
        sys.exit(f"kullanım: {Path(__file__).name} <{' | '.join(KOMUT)}> N  ·  durum")
    sys.exit(KOMUT[sys.argv[1]](int(sys.argv[2])))
