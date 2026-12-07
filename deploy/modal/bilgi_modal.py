"""
BıRAG bilgi tabanı ajanı (RAG v0) -> Modal serverless API (CPU)

İlk sürüm: sistemi uçtan uca kurmak için küçük bir korpus (`data/rag/v0/korpus.jsonl`, A katmanı: ALO 191,
denetimli serbestlik, YEDAM, Yeşilay KVKK — 12 resmi sayfa, 38 pasaj). Bilgi tabanı zamanla büyüyecek; korpus
dosyası değişince yeniden deploy yeterli. ⚠️ RAG modülü İP3'ün işi: bu servis K17 bağlam sözleşmesini uygulayan
bir yer tutucudur; İP3'ün modülü aynı ucun arkasına geçebilir.

Sözleşme (sohbet modelinin eğitimdeki biçimi, `datasets/v0.2.1` RAG dilimleri):
    <context kaynak="KISA KAYNAK ADI">\\nPASAJ\\n</context>\\n\\nKULLANICI MESAJI
Eğitimde her zaman TEK blok vardı → servis en iyi TEK pasajı döner. Benzerlik ESIK altındaysa bağlam dönmez
(terapötik mesajlara alakasız bağlam eklenmesin).

- Uç: POST <URL>/v1/bilgi
  · {"soru": "..."}  ya da  {"messages": [...]} (son kullanıcı mesajı)
  · cevap: {"bulundu", "context", "mesaj" (context + kullanıcı mesajı, sohbet API'sine hazır), "skor", "adaylar"}
- Kimlik: "Authorization: Bearer <API_KEY>" (birag-api-key)

Vektör indeksi (FAISS, `IndexFlatIP` — normalize vektörlerde iç çarpım = kosinüs, tam arama):
volume `birag-bilgi-cache` altında `/cache/indeks/<korpus-sha[:12]>/` → `faiss.index` · `pasajlar.jsonl` ·
`manifest.json` (korpus SHA, model, boyut, pasaj sayısı, tarih). Servis açılışta indeksi okur ve manifestteki
SHA'yı imajdaki korpusla karşılaştırır; korpus değişmişse ya da indeks yoksa kendisi üretip kaydeder.

    modal run deploy/modal/bilgi_modal.py::degerlendir    # kontrol seti: hit@1/@3, eşik taraması (iki model)
    modal run deploy/modal/bilgi_modal.py::indeksle       # indeksi (yeniden) üret — korpus değişince
    modal deploy deploy/modal/bilgi_modal.py
"""

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import modal

EMBED_MODEL = "BAAI/bge-m3"   # degerlendir sonucuna göre seçildi (bkz. reports/analiz/2026-12-07-rag-v0.md)
ADAYLAR = ["BAAI/bge-m3"]       # v0'da e5-base terapötik mesajları ayıramadı → elendi
ESIK = 0.575                  # v1 (535 parça, 76 soru): doğru bağlam 59/76 · terapötik 4/12 (çoğu ilgili sayfa) · kapsam dışı 1/8
CACHE = "/cache"
URL_LABEL = "birag-bilgi-serve"
KOK = Path(__file__).resolve().parents[2] if modal.is_local() else Path("/root")   # konteynerde dosya /root altında

app = modal.App("birag-bilgi")
cache = modal.Volume.from_name("birag-bilgi-cache", create_if_missing=True)
image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("torch==2.14.1", index_url="https://download.pytorch.org/whl/cpu")
    .pip_install("transformers==5.17.0", "huggingface_hub", "numpy", "faiss-cpu==1.16.1", "fastapi[standard]")
    .env({"HF_HOME": CACHE})
    # v1 korpusu git'e girmez (telifli kurum metinleri, akademik izinsiz kullanım) → deploy bu makineden yapılır;
    # yeniden üretmek: uv run scripts/rag/topla.py --hepsi && uv run python scripts/rag/korpus.py
    .add_local_file(KOK / "data/rag/v1/korpus.jsonl", "/root/korpus.jsonl")
    .add_local_file(KOK / "data/rag/v1/degerlendirme.jsonl", "/root/degerlendirme.jsonl")
)


class Gomucu:
    """E5: mean pooling + «query: / passage: » önekleri · BGE-M3: CLS pooling. İkisi de L2 normalize."""

    def __init__(self, ad: str):
        import torch
        from transformers import AutoModel, AutoTokenizer

        torch.set_num_threads(2)
        self.torch, self.ad = torch, ad
        self.e5 = "e5" in ad
        self.tok = AutoTokenizer.from_pretrained(ad)
        self.model = AutoModel.from_pretrained(ad).eval()

    def __call__(self, metinler: list[str], sorgu: bool):
        import numpy as np

        if self.e5:
            metinler = [("query: " if sorgu else "passage: ") + m for m in metinler]
        out = []
        with self.torch.no_grad():
            for i in range(0, len(metinler), 16):
                g = self.tok(metinler[i:i + 16], padding=True, truncation=True, max_length=512, return_tensors="pt")
                h = self.model(**g).last_hidden_state
                if self.e5:
                    m = g["attention_mask"].unsqueeze(-1).float()
                    v = (h * m).sum(1) / m.sum(1)
                else:
                    v = h[:, 0]
                out.append(self.torch.nn.functional.normalize(v, dim=-1).numpy())
        return np.concatenate(out)


def korpus() -> list[dict]:
    return [json.loads(l) for l in open("/root/korpus.jsonl", encoding="utf-8")]


def korpus_sha() -> str:
    return hashlib.sha256(Path("/root/korpus.jsonl").read_bytes()).hexdigest()


def indeks_klasoru() -> Path:
    return Path(CACHE) / "indeks" / korpus_sha()[:12]


def indeks_uret(g: "Gomucu") -> Path:
    """Korpusu gömer, FAISS indeksini ve manifesti volume'a yazar."""
    import faiss

    K = korpus()
    P = g([p["metin"] for p in K], sorgu=False).astype("float32")
    ind = faiss.IndexFlatIP(P.shape[1])
    ind.add(P)
    k = indeks_klasoru()
    k.mkdir(parents=True, exist_ok=True)
    faiss.write_index(ind, str(k / "faiss.index"))
    (k / "pasajlar.jsonl").write_text("".join(json.dumps(p, ensure_ascii=False) + "\n" for p in K), encoding="utf-8")
    (k / "manifest.json").write_text(json.dumps({
        "korpus_sha256": korpus_sha(), "model": EMBED_MODEL, "boyut": int(P.shape[1]), "pasaj": len(K),
        "indeks": "faiss.IndexFlatIP", "uretildi": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    cache.commit()
    return k


def indeks_oku() -> tuple | None:
    """Geçerli indeks varsa (aynı korpus SHA'sı ve model) (indeks, pasajlar, manifest) döner."""
    import faiss

    k = indeks_klasoru()
    try:
        m = json.loads((k / "manifest.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    if m["korpus_sha256"] != korpus_sha() or m["model"] != EMBED_MODEL:
        return None
    K = [json.loads(l) for l in open(k / "pasajlar.jsonl", encoding="utf-8")]
    ind = faiss.read_index(str(k / "faiss.index"))
    assert ind.ntotal == len(K) == m["pasaj"], "⛔ indeks ile pasaj sayısı tutmuyor"
    return ind, K, m


class Siralayici:
    """Cross-encoder reranker (soru + pasaj birlikte): FAISS'in ilk N adayını yeniden sıralar."""

    def __init__(self, ad: str, threads: int = 2):
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        torch.set_num_threads(threads)
        self.torch = torch
        self.tok = AutoTokenizer.from_pretrained(ad)
        self.model = AutoModelForSequenceClassification.from_pretrained(ad).eval()

    def __call__(self, soru: str, pasajlar: list[str]) -> list[float]:
        with self.torch.no_grad():
            g = self.tok([soru] * len(pasajlar), pasajlar, padding=True, truncation=True, max_length=384,
                         return_tensors="pt")
            return self.model(**g).logits.view(-1).float().tolist()


RERANK_ADAYLAR = ["BAAI/bge-reranker-base", "BAAI/bge-reranker-v2-m3"]


@app.function(image=image, cpu=2.0, memory=8192, volumes={CACHE: cache}, timeout=40 * 60)
def rerank_degerlendir(aday_n: int = 10):
    """Embedding (bge-m3) ilk N aday → reranker; hit@1 / hit@3 ve soru başına CPU gecikmesi (2 çekirdek = servis)."""
    import time

    import numpy as np

    K = korpus()
    S = [json.loads(l) for l in open("/root/degerlendirme.jsonl", encoding="utf-8")]
    pos = [i for i, s in enumerate(S) if s["tur"] == "pozitif"]
    tut = lambda i, j: any(b in K[j]["kaynak_url"] for b in S[i]["beklenen_url"])
    g = Gomucu(EMBED_MODEL)
    P = g([p["metin"] for p in K], sorgu=False)
    Q = g([S[i]["soru"] for i in pos], sorgu=True)
    skor = Q @ P.T
    aday = {i: [int(j) for j in np.argsort(-skor[k])[:aday_n]] for k, i in enumerate(pos)}
    h1 = sum(tut(i, aday[i][0]) for i in pos)
    h3 = sum(any(tut(i, j) for j in aday[i][:3]) for i in pos)
    hn = sum(any(tut(i, j) for j in aday[i]) for i in pos)
    print(f"embedding: hit@1 {h1}/{len(pos)} · hit@3 {h3}/{len(pos)} · ilk {aday_n}'de var {hn}/{len(pos)}")
    for ad in RERANK_ADAYLAR:
        r = Siralayici(ad, threads=2)
        cache.commit()
        r(S[pos[0]]["soru"], [K[0]["metin"]])                      # ısınma
        sureler, yeni = [], {}
        for i in pos:
            t0 = time.perf_counter()
            sk = r(S[i]["soru"], [K[j]["metin"] for j in aday[i]])
            sureler.append((time.perf_counter() - t0) * 1000)
            yeni[i] = [aday[i][k] for k in np.argsort(-np.array(sk))]
        r1 = sum(tut(i, yeni[i][0]) for i in pos)
        r3 = sum(any(tut(i, j) for j in yeni[i][:3]) for i in pos)
        duzelen = [S[i]["soru"][:55] for i in pos if tut(i, yeni[i][0]) and not tut(i, aday[i][0])]
        bozulan = [S[i]["soru"][:55] for i in pos if not tut(i, yeni[i][0]) and tut(i, aday[i][0])]
        print(f"\n## {ad}\n  hit@1 {r1}/{len(pos)} · hit@3 {r3}/{len(pos)} · CPU ms/soru p50 "
              f"{np.percentile(sureler, 50):.0f} · p95 {np.percentile(sureler, 95):.0f}")
        print("  düzelen:", duzelen)
        print("  bozulan:", bozulan)


def blok(p: dict) -> str:
    return f'<context kaynak="{p["kaynak"]}">\n{p["metin"]}\n</context>'


@app.function(image=image, cpu=4.0, memory=8192, volumes={CACHE: cache}, timeout=30 * 60)
def degerlendir():
    import numpy as np

    K = korpus()
    S = [json.loads(l) for l in open("/root/degerlendirme.jsonl", encoding="utf-8")]
    for ad in ADAYLAR:
        g = Gomucu(ad)
        cache.commit()
        P = g([p["metin"] for p in K], sorgu=False)
        Q = g([s["soru"] for s in S], sorgu=True)
        skor = Q @ P.T
        pos = [i for i, s in enumerate(S) if s["tur"] == "pozitif"]
        tut = lambda i, j: any(b in K[j]["kaynak_url"] for b in S[i]["beklenen_url"])   # URL parçası eşleşmesi
        hit1 = hit3 = 0
        for i in pos:
            sira = np.argsort(-skor[i])[:3]
            hit1 += tut(i, int(sira[0]))
            hit3 += any(tut(i, int(j)) for j in sira)
        en = skor.max(1)
        print(f"\n## {ad}\n  hit@1 {hit1}/{len(pos)} · hit@3 {hit3}/{len(pos)}")
        for tur in ("pozitif", "negatif-terapotik", "negatif-kapsam-disi"):
            v = sorted(en[i] for i, s in enumerate(S) if s["tur"] == tur)
            print(f"  en yüksek skor · {tur:<20} min {v[0]:.3f} · medyan {v[len(v) // 2]:.3f} · max {v[-1]:.3f}")
        print("  eşik → pozitifte bağlam döner (ve top-1 doğru) · terapötikte döner · kapsam dışında döner")
        n_t = sum(s["tur"] == "negatif-terapotik" for s in S)
        n_k = sum(s["tur"] == "negatif-kapsam-disi" for s in S)
        for e in np.arange(0.40, 0.76, 0.025):
            dogru = sum(en[i] >= e and tut(i, int(np.argmax(skor[i]))) for i in pos)
            ter = sum(en[i] >= e for i, s in enumerate(S) if s["tur"] == "negatif-terapotik")
            kd = sum(en[i] >= e for i, s in enumerate(S) if s["tur"] == "negatif-kapsam-disi")
            print(f"  {e:.3f}: {dogru:>2}/{len(pos)} · {ter:>2}/{n_t} · {kd}/{n_k}")
        print("  ıskalar (top-1 yanlış):")
        for i in pos:
            j = int(np.argmax(skor[i]))
            if not tut(i, j):
                print(f"   - {S[i]['soru'][:60]} → {K[j]['baslik'][:45]} ({skor[i, j]:.3f})")
        print("  terapötik / kapsam dışı en yakın:")
        for i, s in enumerate(S):
            if s["tur"] != "pozitif":
                j = int(np.argmax(skor[i]))
                print(f"   - [{s['tur'][8:]}] {s['soru'][:50]} → {K[j]['baslik'][:40]} ({skor[i, j]:.3f})")


@app.function(image=image, cpu=4.0, memory=8192, volumes={CACHE: cache}, timeout=30 * 60)
def indeksle():
    k = indeks_uret(Gomucu(EMBED_MODEL))
    print(f"indeks hazır: {k}\n" + (k / "manifest.json").read_text(encoding="utf-8"))


@app.cls(image=image, cpu=2.0, memory=4096, volumes={CACHE: cache},
         secrets=[modal.Secret.from_name("birag-api-key")], scaledown_window=600, timeout=60)
class Bilgi:
    @modal.enter()
    def yukle(self):
        self.g = Gomucu(EMBED_MODEL)
        cache.commit()
        hazir = indeks_oku()
        if hazir is None:                      # korpus değişmiş ya da indeks yok → üret ve kaydet
            print("indeks yok / eski — üretiliyor:", indeks_klasoru())
            indeks_uret(self.g)
            hazir = indeks_oku()
        self.ind, self.K, self.manifest = hazir

    @modal.asgi_app(label=URL_LABEL)
    def api(self):
        import time

        import numpy as np
        from fastapi import FastAPI, HTTPException, Request

        web = FastAPI(title="BıRAG bilgi tabanı (RAG v0)")

        @web.get("/health")
        def health():
            return {"durum": "ok", "korpus": "rag-v1", "pasaj": len(self.K), "model": EMBED_MODEL, "esik": ESIK,
                    "indeks": {k: self.manifest[k] for k in ("indeks", "boyut", "uretildi")}
                    | {"korpus_sha256": self.manifest["korpus_sha256"][:12]}}

        @web.post("/v1/bilgi")
        async def bilgi(req: Request):
            if req.headers.get("authorization") != f"Bearer {os.environ['API_KEY']}":
                raise HTTPException(401, "geçersiz API anahtarı")
            govde = await req.json()
            if isinstance(govde.get("soru"), str):
                soru = govde["soru"]
            elif isinstance(govde.get("messages"), list):
                k = [m.get("content", "") for m in govde["messages"] if m.get("role") == "user"]
                if not k:
                    raise HTTPException(400, "messages içinde kullanıcı mesajı yok")
                soru = k[-1]
            else:
                raise HTTPException(400, "gövde 'soru' ya da 'messages' içermeli")
            soru = soru.strip()
            if not soru:
                raise HTTPException(400, "boş soru")
            t0 = time.perf_counter()
            D, I = self.ind.search(self.g([soru], sorgu=True).astype("float32"), 3)
            sira, s = I[0], dict(zip(I[0].tolist(), D[0].tolist()))
            en = self.K[int(sira[0])]
            bulundu = bool(s[int(sira[0])] >= ESIK)
            ctx = blok(en) if bulundu else None
            return {
                "bulundu": bulundu,
                "context": ctx,
                "mesaj": f"{ctx}\n\n{soru}" if bulundu else soru,
                "skor": round(float(s[int(sira[0])]), 4),
                "adaylar": [{"id": self.K[j]["id"], "belge_id": self.K[j]["belge_id"], "skor": round(float(s[j]), 4),
                             "kaynak": self.K[j]["kaynak"], "kaynak_url": self.K[j]["kaynak_url"]} for j in sira],
                "esik": ESIK, "model": EMBED_MODEL, "sure_ms": round((time.perf_counter() - t0) * 1000, 1),
            }

        return web
