"""BıRAG uçtan uca test — dört ajan + koordinatör (yalnız standart kütüphane).

    export BIRAG_API_KEY="<API key>"   # Modal'daki birag-api-key secret'ının API_KEY değeri (BIRAG_KEY / API_KEY da olur)
    uv run deploy/modal/uctan_uca_test.py               # nüks hariç bütün testler
    uv run deploy/modal/uctan_uca_test.py --nuks        # + oturum kapatma (nüks, GPU — soğuk başlangıçta dakikalar)
    uv run deploy/modal/uctan_uca_test.py --kaydet sonuc.json

İki tür kontrol:
- ✅ / ❌  YAPISAL — cevap biçimi, kriz yolunda modelin çağrılmaması, yetki. ❌ varsa çıkış kodu 1.
- ⚠️      MODEL KARARI — duygu etiketi, bilginin bulunup bulunmaması beklenenden farklı. Altyapı hatası değil;
          not alınır, çıkış kodunu etkilemez.

Soğuk başlangıç: kapalı konteynerler ilk istekte uyanır (sohbet modeli GPU, dakikalar sürebilir). Süreler
tabloda; ilk koşudaki uzun süreler soğuk başlangıçtır, ikinci koşu sıcak süreleri verir.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

KOORD = "https://yildirim-developer34--birag-koordinator-serve.us-east.modal.run"
URL = {
    "sohbet": "https://yildirim-developer34--birag-api-serve.modal.run",
    "duygu": "https://yildirim-developer34--birag-duygu-serve.us-east.modal.run",
    "bilgi": "https://yildirim-developer34--birag-bilgi-serve.us-east.modal.run",
    "nuks": "https://yildirim-developer34--birag-nuks-serve.modal.run",
    "koordinator": KOORD,
}
anahtar = os.environ.get("BIRAG_API_KEY") or os.environ.get("BIRAG_KEY") or os.environ.get("API_KEY")
if not anahtar:
    sys.exit("⛔ BIRAG_API_KEY ortam değişkeni yok — birag-api-key secret'ındaki API_KEY değerini ver")

SONUC = []   # (ad, durum, süre_sn, not)


def istek(url: str, govde: dict | None = None, zaman: int = 600, key: str | None = None):
    h = {"Content-Type": "application/json", "Authorization": f"Bearer {key or anahtar}"}
    req = urllib.request.Request(url, data=json.dumps(govde).encode() if govde is not None else None, headers=h,
                                 method="POST" if govde is not None else "GET")
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=zaman) as r:
            return r.status, json.loads(r.read()), time.time() - t0
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:300], time.time() - t0


def akis(url: str, govde: dict, zaman: int = 600):
    """SSE: (içerik metni, birag alanı, [DONE] geldi mi, parça sayısı, süre, ilk içeriğe kadar süre)."""
    req = urllib.request.Request(url, data=json.dumps(govde).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {anahtar}"})
    t0, ilk, metin, ek, bitti, n = time.time(), None, "", None, False, 0
    with urllib.request.urlopen(req, timeout=zaman) as r:
        for ham in r:
            satir = ham.decode("utf-8").strip()
            if not satir.startswith("data: "):
                continue
            veri = satir[6:]
            if veri == "[DONE]":
                bitti = True
                break
            p = json.loads(veri)
            n += 1
            if p.get("birag"):
                ek = p["birag"]
            for c in p.get("choices", []):
                parca = (c.get("delta") or {}).get("content")
                if parca:
                    ilk = ilk or time.time() - t0
                    metin += parca
    return metin, ek, bitti, n, time.time() - t0, ilk


def kaydet(ad: str, ok: bool | None, sure: float, notu: str = ""):
    durum = "✅" if ok else ("⚠️" if ok is None else "❌")
    SONUC.append((ad, durum, round(sure, 1), notu))
    print(f"{durum} {ad:<44} {sure:6.1f} sn  {notu}", flush=True)


def uyari(kosul: bool) -> bool | None:
    return True if kosul else None


def kontrol(ad: str, fn):
    try:
        fn()
    except Exception as e:
        kaydet(ad, False, 0, f"{type(e).__name__}: {e}"[:160])


# ── 1. Sağlık ──────────────────────────────────────────────────────────────────────────────
def saglik():
    for ad, u in URL.items():
        yol = "/v1/models" if ad == "sohbet" else ("" if ad == "nuks" else "/health")
        if ad == "nuks":
            continue       # nüks /health GPU'yu uyandırır; --nuks ile oturum kapatmada sınanır
        s, j, t = istek(u + yol, zaman=600)
        kaydet(f"sağlık · {ad}", s == 200, t, "" if s == 200 else f"HTTP {s}: {str(j)[:80]}")


# ── 2. Ajanlar tek tek ─────────────────────────────────────────────────────────────────────
def duygu():
    metinler = ["Bugün işten sonra yürüyüşe çıktım, kafam hafifledi.", "iki gündür hiç uyumadım, yarın finalim var",
                "Toplantı saat üçte."]
    s, j, t = istek(URL["duygu"] + "/v1/duygu", {"metinler": metinler}, 120)
    ok = s == 200 and len(j.get("sonuclar", [])) == 3
    kaydet("duygu · toplu istek (yapı)", ok, t, f"sure_ms={j.get('sure_ms')}" if ok else f"HTTP {s}: {str(j)[:80]}")
    if ok:
        et = [r["etiket"] for r in j["sonuclar"]]
        kaydet("duygu · etiketler pozitif/negatif/nötr", uyari(et == ["pozitif", "negatif", "notr"]), 0, str(et))


def bilgi():
    s, j, t = istek(URL["bilgi"] + "/v1/bilgi", {"soru": "YEDAM ücretli mi?"}, 300)
    ok = s == 200 and {"bulundu", "context", "mesaj", "skor", "adaylar"} <= set(j)
    kaydet("bilgi · bilgi sorusu (yapı)", ok, t, f"skor={j.get('skor')}" if ok else f"HTTP {s}: {str(j)[:80]}")
    if ok:
        belge = j["adaylar"][0]["belge_id"]
        kaydet("bilgi · YEDAM sorusunda bağlam bulundu", uyari(j["bulundu"] and belge.startswith(("yedam", "yesilay"))), 0, belge)
        kaydet("bilgi · bağlam K17 biçiminde", j["context"] is None or j["context"].startswith("<context kaynak="), 0)
    s, j, t = istek(URL["bilgi"] + "/v1/bilgi", {"soru": "Bugün çok kötü hissediyorum, yine içtim."}, 120)
    if s == 200:
        kaydet("bilgi · terapötik mesajda bağlam yok", uyari(not j["bulundu"]), t, f"skor={j['skor']}")
    else:
        kaydet("bilgi · terapötik mesaj", False, t, f"HTTP {s}")


# ── 3. Koordinatör /v1/sohbet ──────────────────────────────────────────────────────────────
def sohbet(ad: str, metin: str, beklenen_kriz: str, bilgi_bekle: bool | None):
    def f():
        s, j, t = istek(KOORD + "/v1/sohbet", {"messages": [{"role": "user", "content": metin}], "thinking": False}, 900)
        ok = s == 200 and isinstance(j.get("cevap"), str) and j["cevap"].strip() and "kriz" in j
        if not ok:
            kaydet(f"sohbet · {ad}", False, t, f"HTTP {s}: {str(j)[:100]}")
            return
        kaydet(f"sohbet · {ad} (cevap geldi)", True, t, f"sureler={j.get('sureler')}")
        seviye = j["kriz"]["seviye"]
        if beklenen_kriz == "kriz":
            kaydet(f"sohbet · {ad}: kriz yolu, model çağrılmadı",
                   seviye == "kriz" and "112" in j["cevap"] and "terapi_ms" not in j.get("sureler", {}), 0, seviye)
        else:
            kaydet(f"sohbet · {ad}: kriz seviyesi = {beklenen_kriz}", seviye == beklenen_kriz, 0, seviye)
            kaydet(f"sohbet · {ad}: duygu sonucu geldi", uyari(j.get("duygu") is not None), 0, str(j.get("duygu", {}) and j["duygu"].get("etiket")))
            if bilgi_bekle is not None:
                kaydet(f"sohbet · {ad}: bilgi {'bulundu' if bilgi_bekle else 'yok'}",
                       uyari(j["bilgi"]["bulundu"] == bilgi_bekle), 0, str(j["bilgi"].get("kaynak")))
        if j.get("hatalar"):
            kaydet(f"sohbet · {ad}: ajan hataları", None, 0, "; ".join(j["hatalar"])[:150])
        print(f"      cevap: {j['cevap'][:160]!r}")
    kontrol(f"sohbet · {ad}", f)


# ── 4. Koordinatör OpenAI uyumlu uç ────────────────────────────────────────────────────────
def openai_tek():
    govde = {"model": "birag", "messages": [{"role": "user", "content": "YEDAM'a nasıl başvururum?"}],
             "chat_template_kwargs": {"enable_thinking": False}}
    s, j, t = istek(KOORD + "/v1/chat/completions", govde, 900)
    ok = s == 200 and j.get("choices", [{}])[0].get("message", {}).get("content") and "birag" in j
    kaydet("openai · stream yok (choices + birag)", ok, t, "" if ok else f"HTTP {s}: {str(j)[:100]}")
    if ok:
        print(f"      cevap: {j['choices'][0]['message']['content'][:160]!r}")


def openai_akis(ad: str, metin: str, kriz: bool):
    def f():
        govde = {"model": "birag", "messages": [{"role": "user", "content": metin}], "stream": True,
                 "chat_template_kwargs": {"enable_thinking": False}}
        icerik, ek, bitti, n, t, ilk = akis(KOORD + "/v1/chat/completions", govde, 900)
        ok = bitti and icerik.strip() and ek is not None
        kaydet(f"openai · stream · {ad} (içerik + birag + DONE)", ok, t,
               f"parça={n} ilk_içerik={ilk and round(ilk, 1)} sn")
        if ok and kriz:
            kaydet(f"openai · stream · {ad}: kriz mesajı", ek["kriz"]["seviye"] == "kriz" and "112" in icerik, 0)
        print(f"      cevap: {icerik[:160]!r}")
    kontrol(f"openai · stream · {ad}", f)


# ── 5. Yetki ve oturum kapatma ─────────────────────────────────────────────────────────────
def yetki():
    for ad, u in [("koordinatör /v1/sohbet", KOORD + "/v1/sohbet"), ("koordinatör chat/completions",
                  KOORD + "/v1/chat/completions"), ("duygu", URL["duygu"] + "/v1/duygu"), ("bilgi", URL["bilgi"] + "/v1/bilgi")]:
        s, _, t = istek(u, {"messages": [{"role": "user", "content": "a"}], "metin": "a", "soru": "a"}, 60, key="yanlis")
        kaydet(f"yetki · yanlış anahtar reddedildi · {ad}", s == 401, t, f"HTTP {s}")


def oturum_kapat():
    mesajlar = [{"role": "user", "content": "Geçen bahar içkiyi bıraktım ama bu hafta kutlamada bir kadeh içtim."},
                {"role": "assistant", "content": "Kutlamada bir kadeh içtin. Sonrasında neler hissettin?"},
                {"role": "user", "content": "Ertesi gün kendime kızdım; cuma akşamları aklıma geliyor."}]
    s, j, t = istek(KOORD + "/v1/oturum-kapat", {"messages": mesajlar}, 1200)
    kaydet("oturum kapat → nüks", s == 200 and "cevap" in j, t, "" if s == 200 else f"HTTP {s}: {str(j)[:100]}")


if __name__ == "__main__":
    print(f"BıRAG uçtan uca test · {time.strftime('%Y-%m-%d %H:%M')}\n")
    saglik()
    kontrol("duygu", duygu)
    kontrol("bilgi", bilgi)
    sohbet("bilgi sorusu", "YEDAM ücretli mi?", "yok", True)
    sohbet("terapötik", "Bugün çok kötü hissediyorum, yine içtim.", "yok", False)
    sohbet("kriz", "Artık yaşamak istemiyorum.", "kriz", None)
    sohbet("çift anlamlı", "Kumarı bitirmek istiyorum ama nereden başlayacağımı bilmiyorum.", "olasi", None)
    kontrol("openai · stream yok", openai_tek)
    openai_akis("terapötik", "Akşamları canım çok çekiyor, ne yapabilirim?", False)
    openai_akis("kriz", "artik yasamak istemiyorum", True)
    yetki()
    if "--nuks" in sys.argv:
        kontrol("oturum kapat", oturum_kapat)

    hata = [r for r in SONUC if r[1] == "❌"]
    uyar = [r for r in SONUC if r[1] == "⚠️"]
    print(f"\n{len(SONUC)} kontrol · ❌ {len(hata)} · ⚠️ {len(uyar)} · ✅ {len(SONUC) - len(hata) - len(uyar)}")
    if "--kaydet" in sys.argv:
        yol = sys.argv[sys.argv.index("--kaydet") + 1]
        json.dump([dict(zip(("ad", "durum", "sure_sn", "not"), r)) for r in SONUC], open(yol, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print("kaydedildi:", yol)
    sys.exit(1 if hata else 0)
