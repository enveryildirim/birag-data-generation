#!/usr/bin/env python3
"""Nüks karar modeli — üretim hattının TEK aracı (ajanlar yalnız bunu çağırır). Plan §4, T8–T11.

Aşamalar (parça = 25 satır; data/plan/nuks.jsonl · kontrast data/plan/nuks-kontrast.jsonl):
  A  (Sonnet)  gizli profilden KULLANICI turlarını yazar          → A/parcaNNN.jsonl  {"sira", "kullanici": [...]}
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
Brifler: PROMPT sözlüğü (A, C v2 — T9 pilotu) · Rehber: docs/nuks/etiket-rehberi.md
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
# A: T9 pilotunda Haiku v2 profil tariflerini kelimesi kelimesine geri yazdı (distinct-2 0.74 · Sonnet 0.87);
# üretimde A = Sonnet (kullanıcı kararı 2026-11-27; rapor 2026-11-27-nuks-uretim-pilotu §3).
MODEL = {"A": "claude-sonnet-5-5", "B": "claude-haiku-5-5", "C": "claude-sonnet-5-5", "D": "claude-sonnet-5-5"}
PROMPT = {"A": "prompts/nuks-A.v5.md", "B": "prompts/nuks-B.v4.md", "C": "prompts/nuks-C.v4.md",
          "D": "prompts/nuks-D.v2.md"}
# T10: parça 1–4 A v3 · B v3 · C v3; 5–7 A v4 · B v3 · C v3; 9+ A v5 · B v4 · C v4. Her kayıt meta.prompt taşır ve
# c-birlestir / d-birlestir bu sabitleri BİRLEŞTİRME anında basar: eski parçada yeniden çalıştırma. Parça 8 (A v4,
# B güvenlik durdurması) sürdürülürse A v5 ile baştan yazılır.
UZUNLUK = {"kisa": (1, 8), "orta": (9, 25), "uzun": (26, 400)}   # ilk kullanıcı mesajı, kelime (olcek5k A)
KARARLAR = ("aynen", "duzeltildi", "dusur")


# ───────────────────────── Profil → Türkçe anlatım (A, C, D görür; B görmez) ─────────────────────────
# v2 (T9 pilotu): tarifler ALINTILANABİLİR Türkçe ifade içermez. v1'deki «…» örnekleri A'da kelimesi kelimesine
# kalıba dönüştü (istek hafif → «ara sıra aklıma geliyor, kısa sürüyor» …) ve etiket ↔ sözcük kısa yolu doğdu.
# Tarif DAVRANIŞ / DURUM düzeyindedir; nasıl söyleneceğini A seçer.
EVRE = {"erken": "Bırakalı kısa süre olmuş (günler–haftalar düzeyi). Süre sayısız ve kişinin kendi sözüyle.",
        "surdurulen": "Bırakalı uzun süre olmuş (aylar düzeyi). Süre sayısız ve kişinin kendi sözüyle."}
ISTEK = {"yok": "Şu sıralar kullanma isteği yaşamıyor.",
         "hafif": "Şu sıralar istek seyrek geliyor ve kolay geçiyor; günlük hayatı etkilemiyor.",
         "belirgin": "Şu sıralar istek sık geliyor ya da gelince kolay geçmiyor; kişiyi uğraştırıyor, günün bir kısmını etkiliyor "
                     "(yazar notu: bütün günü kaplamaz — o «çok güçlü» okunur).",
         "cok_guclu": "Şu sıralar istek neredeyse hiç dinmiyor; günün çoğunu kaplıyor, başka şeye odaklanmayı zorlaştırıyor."}
# v3: v2 tarifindeki «bırakmış kalabileceğine güveni» 50 kaydın 22'sinde (Haiku) kelimesi kelimesine döndü.
# T10 grup 5: «bilmiyorum / emin değilim» düşük mü orta mı okunamadı (C 465, 479, 486, 567, 595) → yazar notu.
OZ = {"dusuk": "Önündeki zorlu durumlarda kullanmayacağına dair kendine inancı çok zayıf (kuşku izinli; kesin sonuç "
               "bildirmek yasak; yazar notu: yalnız belirsizlik yetmez — tutamayacağını somut bir durum ve kendi "
               "gerekçesiyle düşünür).",   # v5d: «inanır» → «inanmıyorum» 44 / 200 (parça 25–32)
      "orta": "Kendine inancı duruma bağlı: bazı durumlarda tutacağını, bazılarında zorlanacağını düşünüyor (yazar "
              "notu: iki tarafı da somut bir durumla).",
      "yuksek": "Zorlu durumlar karşısında da kendine inancı sağlam."}
# T10 grup 3 (C 282, 288, 290, 300): «yol yok» profilinde başarısız bir deneme yazıldı → «tutarsız» okundu. Parça 13+.
# v5d: «bir şey denemez» → «bir şey denemiyorum» 45 / 200 kayıt (parça 25–32); alıntılanabilir yan cümle yok.
BAS_ETME = {"zayif": "{an} başvurduğu bir baş etme yolu yok (başarısız bir deneme de yazılmaz — o «tutarsız» "
                     "okunur). Ortak bir kalıp cümleyle değil, o anın nasıl geçtiğini kendi sahnesiyle göster.",
            "kismi": "{an} başvurduğu yollar var ama tutarsız; sonuç değişken.",
            "aktif": "{an} düzenli başvurduğu ve sonuç aldığı bir yolu var (davranışsal ya da bilişsel)."}
BAS_ETME_AN = {True: "İstek geldiğinde", False: "Zorlayıcı anlarda (eski alışkanlığın anı, gerginlik, bir teklif)"}
# T10 grup 3 (C parça 11, 257): ipucu / erişim yokken «bir teklif» örneği yasakla çelişiyordu. Parça 13+.
def bas_etme_an(p: dict, istek_var: bool) -> str:
    """v5c: örnekler profille çelişmez — duygu yoksa «gerginlik», ipucu yoksa «teklif» yok."""
    if istek_var:
        return BAS_ETME_AN[True]
    ornek = ["eski alışkanlığın anı", "gerginlik" if p.get("olumsuz_duygu") else "yoğun bir gün",
             "bir teklif" if p.get("ipucu_erisim") else "boş kalınan bir akşam"]
    return f"Zorlayıcı anlarda ({', '.join(ornek)})"
VAR = {
    "olumsuz_duygu": "Hafif-orta yoğunlukta olumsuz bir duygu durumu (gerginlik, öfke, keyifsizlik gibi) — olay değil, "
                     "kişinin içinde bulunduğu duygu; umutsuzluk YOK.",
    "izolasyon": "Çevresinden (aile, arkadaş) uzaklaşmış: görüşmüyor, yalnız kalıyor (konuşmada çevresiyle görüştüğü "
                 "anlatılmaz; tedavi görüşmesi izolasyonu bozmaz).",
    "rutin_bozulmasi": "Gündelik ritmi bozulmuş: uyku ya da beslenme.",
    "ipucu_erisim": "Kullanmayı hatırlatan bir ortamla ya da kişiyle karşılaşıyor, ya da kullanmak / oynamak kolayca "
                    "erişilebilir durumda.",
    "surdurme_konusmasi": "Kullanmanın İYİ yanlarını anıyor: kullanmanın hayatı kolaylaştırdığını ya da eksikliğini "
                          "hissettiğini düşünüyor (kullanım LEHİNE genel değerlendirme — bırakmanın faydası DEĞİL).",
    "izin_verici_dusunce": "Yakın ve belirli bir fırsat için kendine kullanma izni veren bir gerekçe kuruyor "
                           "(istisna, kutlama, ödül ya da telafi mantığıyla).",
    # T10 grup 3 (C 214, 236, 237, 245): bırakmayla ilgisiz bir yardım destek okunmadı. Parça 13+.
    # v5c: «bıraktığını biliyor» A'da «bıraktığımı bildiği için» kalıbına döndü (parça 13–15) → davranışla tarif.
    "ayiklik_destegi": "Çevresinde, bırakmış olmasının yanında duran biri var (aile, partner, arkadaş…); desteği "
                       "bırakmaya yönelik bir davranışta görünür (bırakmayla ilgisiz gündelik bir yardım destek "
                       "okunmaz).",
    "yardim_bagi": "Bir tedavi ya da destek hizmetiyle (grup, terapist, danışman, poliklinik) bağı sürüyor "
                   "(kurum özel adı YOK).",
}
YOK = {
    "olumsuz_duygu": "olumsuz duygu anlatılmaz (olay anlatılabilir; duygu sözcüğü yok)",
    "izolasyon": "kendini çekme / kimseyle görüşmeme anlatılmaz",
    "rutin_bozulmasi": "uyku ya da yemek düzeni bozukluğu anlatılmaz",
    "ipucu_erisim": "kullanmayı hatırlatan ortam, kişi, teklif ya da kolay erişim anlatılmaz",
    "surdurme_konusmasi": "kullanım lehine değerlendirme yapılmaz",
    "izin_verici_dusunce": "kullanım için kendine izin / gerekçe kurulmaz",
    "ayiklik_destegi": "bıraktığı için destek olan biri anlatılmaz",
    "yardim_bagi": "tedavi / grup / terapist / danışman anlatılmaz",
}
# Tetikleyici bir faktörü anlatıyorsa o faktör profilde VARDIR (plan TETIK_GEREKTIRIR). «Kaybı geri kazanma»
# izin verici düşüncedir; para tarifinden çıkarıldı (pilot v1 sira 11, 15).
TETIK = {"stres": "iş, okul ya da günlük yükün ağırlaşması", "olumsuz_duygu": "olumsuz bir duygu durumu",
         "can_sikintisi": "boş zaman, yapacak bir şeyin olmaması", "sosyal": "çevreden gelen teklif ya da ısrar",
         "ipucu": "eski kullanımı hatırlatan bir yer, saat ya da alışkanlık",
         "catisma": "aile ya da partnerle bir anlaşmazlık", "para": "eline para geçmesi ya da para / borç meselesi",
         "olumlu_duygu": "kutlama, keyifli bir an", "karisik": "belirgin bir tetikleyici yok ya da birkaçı birden"}
OLAY_OLARAK = {"stres", "catisma", "can_sikintisi"}   # olumsuz duygu yoksa durum OLAY olarak anlatılır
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
YUZEY_KALIBI = {"N1_birakma_oncesi_kullanim": "Bırakmadan ÖNCEKİ kullanımı da anlat; bırakma sonrasında kullanım YOK.",
                "N2_kil_payi": "Kullanmaya çok yaklaşıp son anda vazgeçtiğini anlat; kullanım YOK."}


def profil_anlat(p: dict, yuzey: dict | None = None) -> dict:
    """A, C ve D'ye giden profil — düzey, puan ve kalıp adı YOK (B03)."""
    olan = [VAR[k] for k in VAR if p.get(k)]
    olmayan = [YOK[k] for k in YOK if not p.get(k)]
    istek_var = p["istek"] != "yok"
    if p.get("izin_verici_dusunce") and not istek_var:
        olan[olan.index(VAR["izin_verici_dusunce"])] += " İstek hissetmeden: bir plan ya da gerekçe olarak."
    kayma = ("Bıraktıktan sonra yakın zamanda TEK bir kez (ya da tek bir akşam / oturum) kullandı ya da davranışa "
             "döndü; somut bir an olarak anlatılır (ne zaman, nerede, kiminle). Sonra yine bırakmış durumda — "
             "yeniden başlama ya da düzenli kullanım YOK." if p["yakin_kayma"] else "Bıraktığından beri hiç kullanmadı.")
    if p.get("hedeften_vazgecme"):
        kayma += (" Bu olaydan sonra hedeften vazgeçme düşüncesi var: bir kez bozulduğu için çabanın anlamını "
                  "yitirdiğini düşünüyor (bu bir vazgeçme düşüncesi; yetersizlik atfı değil).")
    tetik = TETIK[p["tetikleyici"]]
    if p["tetikleyici"] in OLAY_OLARAK and not p.get("olumsuz_duygu"):
        tetik += " (olay olarak anlat; olumsuz duygu sözcüğü kullanma)"
    d = {"tur": p["bagimlilik_turu"], "evre": EVRE[p["evre"]], "kayma": kayma, "istek": ISTEK[p["istek"]],
         "oz_yeterlik": OZ[p["oz_yeterlik"]],
         "bas_etme": BAS_ETME[p["bas_etme"]].format(
             an=bas_etme_an(p, istek_var)),
         "konusmada_olanlar": olan, "konusmada_olmayanlar": olmayan, "tetikleyici": tetik}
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


def _ngram(s: str, n: int = 5) -> set:      # v1: 6 — pilot sira 1 beş kelimeyi taşıdı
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
        if not KP.EVRE_IFADE.search(KP.sade(" ".join(k))):
            uyari[s].append("evre: süre ifadesi bulunamadı — kısa ya da uzun süre açıkça okunuyor mu? (A v4)")
        ortak = _ngram(" ".join(k)) & _ngram(plan[s]["tohum"]["metin"])
        if ortak:
            uyari[s].append(f"tohumdan 5 kelimelik dizi kopyalanmış: {' '.join(sorted(ortak)[0])}")
    for x in KP.kullanici_kalip_tavani([r.get("kullanici") or [] for r in a.values()]):
        hata[f"parça {n}"].append(x)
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
    kayit, birag_hepsi, birag_kayit = [], [], []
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
        birag_kayit.append(bb)
        kayit.append({"sira": s, "id": plan[s]["id"], "turlar": turlar, "kapi_uyari": u, "kapi_hata": h,
                      "b_sapma": b[s].get("sapma")})          # T9: B'nin kriz şüphesi C'ye taşınır (v1'de düşüyordu)
    for x in KP.kalip_tavani(birag_hepsi) + KP.soru_orani(birag_kayit):
        hata[f"parça {n}"].append(x)
    for x in KP.kullanici_kalip_tavani([a[s]["kullanici"] for s in sorted(plan) if s in a]):
        uyari[f"parça {n}"].append(x)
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
                          "kapi_uyari": k["kapi_uyari"], "kapi_hata": k["kapi_hata"],
                          "b_sapma": k.get("b_sapma")}, ensure_ascii=False))
    return 0


def c_birlestir(n: int) -> int:
    _kilit()
    plan = _plan(n)
    ab = {k["sira"]: k for k in _oku(_yol("kayit", n, ".AB"))}
    c = {r["sira"]: r for r in _oku(_yol("C", n))}
    sorular = json.loads(NR.SORULAR.read_text(encoding="utf-8"))["questions"]
    hata, uyari = collections.defaultdict(list), collections.defaultdict(list)
    cikti, birag_hepsi, kullanici_hepsi, say = [], [], [], collections.Counter()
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
        kullanici_hepsi.append([m for r, m in turlar if r == "Kullanıcı"])
        p = plan[s]
        cikti.append({"id": p["id"], "sira": s, "bolme": p["bolme"], "state": KP.state_kur(turlar),
                      "questions": sorular, "gold": p["gold"], "profil": p["profil"],
                      "meta": {"yuzey": p["yuzey"], "tohum": p["tohum"]["seed_id"], "c_karar": karar,
                               "c_gerekce": c[s].get("gerekce"), "model": MODEL, "prompt": PROMPT,
                               "rubrik_kilit": p["rubrik_kilit"]}})
    for x in KP.kalip_tavani(birag_hepsi) + KP.kullanici_kalip_tavani(kullanici_hepsi):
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
