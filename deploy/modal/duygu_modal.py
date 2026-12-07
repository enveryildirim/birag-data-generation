"""
BıRAG duygu analizi ajanı (BERTurk, 3 sınıf) -> Modal serverless API (PyTorch, **CPU**)

Kullanıcı mesajını `pozitif` · `notr` · `negatif` diye sınıflar ve üç olasılığı döner. Model küçük (~110M), GPU
gerekmez; form hedefi ajan yanıtı < 1 sn. Defter: `notebooks/duygu-berturk-egitim.ipynb`.

- Uç: POST <URL>/v1/duygu
  · {"metin": "..."}                       → tek mesaj
  · {"metinler": ["...", "..."]}           → toplu (en çok 64)
  · {"messages": [{"role": "user", ...}]}  → sohbet API'siyle aynı biçim; SON kullanıcı mesajı sınıflanır
- Kimlik: "Authorization: Bearer <API_KEY>" (sohbet ve nüks API'leriyle aynı Modal secret'ı: birag-api-key)
- Soğuk açılış birkaç saniye sürer; canlı akışta < 1 sn için MIN_KONTEYNER = 1 (sürekli açık, ücretli).

Adımlar (proje klasöründe):
    1. Defterin 6. hücresiyle modeli HF'ye gönder; HF_REPO'yu doldur
    2. modal deploy deploy/modal/duygu_modal.py
    3. curl -H "Authorization: Bearer $BIRAG_API_KEY" -H "Content-Type: application/json" \\
            -d '{"metin": "Bugün çok iyi geçti"}' https://yildirim-developer34--birag-duygu-serve.us-east.modal.run/v1/duygu
"""

import os
from pathlib import Path

import modal

HF_REPO = "yildirim34/birag-duygu-berturk"   # duygu-v0.1.1 ile eğitilen model (test acc 0,897)
HF_SECRET = False       # depo özelse True + `modal secret create huggingface HF_TOKEN=...`
MODEL_DIR = "/models"
MAX_LEN = 256           # defterle aynı
TOPLU_SINIR = 64
IDLE_SECONDS = 600
MIN_KONTEYNER = 0       # canlı akışta soğuk açılışı önlemek için 1
URL_LABEL = "birag-duygu-serve"
ETIKETLER = ["pozitif", "notr", "negatif"]

app = modal.App("birag-duygu")
models = modal.Volume.from_name("birag-duygu-models", create_if_missing=True)
image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("torch==2.14.1", index_url="https://download.pytorch.org/whl/cpu")
    .pip_install("transformers==5.17.0", "huggingface_hub", "fastapi[standard]")
)
HF_SECRETS = [modal.Secret.from_name("huggingface")] if HF_SECRET else []


def _model_yolu() -> Path:
    if not HF_REPO:
        raise SystemExit("⛔ HF_REPO boş — defterle eğitilen modelin deposunu yaz")
    return Path(MODEL_DIR) / HF_REPO.split("/")[-1]


@app.cls(
    image=image,
    cpu=2.0,
    memory=2048,
    volumes={MODEL_DIR: models},
    secrets=[modal.Secret.from_name("birag-api-key"), *HF_SECRETS],
    scaledown_window=IDLE_SECONDS,
    min_containers=MIN_KONTEYNER,
    timeout=60,
)
class DuyguModel:
    @modal.enter()
    def yukle(self):
        import torch
        from huggingface_hub import snapshot_download
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        yol = _model_yolu()
        if not (yol / "config.json").exists():
            snapshot_download(repo_id=HF_REPO, local_dir=yol, token=os.environ.get("HF_TOKEN"))
            models.commit()
        torch.set_num_threads(2)
        self.torch = torch
        self.tok = AutoTokenizer.from_pretrained(yol)
        self.model = AutoModelForSequenceClassification.from_pretrained(yol).eval()
        assert [self.model.config.id2label[i] for i in range(3)] == ETIKETLER, self.model.config.id2label

    def sinifla(self, metinler: list[str]) -> list[dict]:
        with self.torch.no_grad():
            g = self.tok(metinler, truncation=True, max_length=MAX_LEN, padding=True, return_tensors="pt")
            olas = self.torch.softmax(self.model(**g).logits, -1).tolist()
        return [{"etiket": ETIKETLER[max(range(3), key=o.__getitem__)],
                 "olasiliklar": {e: round(p, 4) for e, p in zip(ETIKETLER, o)}} for o in olas]

    @modal.asgi_app(label=URL_LABEL)
    def api(self):
        import time

        from fastapi import FastAPI, HTTPException, Request

        web = FastAPI(title="BıRAG duygu analizi")

        def yetki(req: Request):
            if req.headers.get("authorization") != f"Bearer {os.environ['API_KEY']}":
                raise HTTPException(401, "geçersiz API anahtarı")

        @web.get("/health")
        def health():
            return {"durum": "ok", "model": HF_REPO}

        @web.post("/v1/duygu")
        async def duygu(req: Request):
            yetki(req)
            govde = await req.json()
            if isinstance(govde.get("metinler"), list):
                metinler, toplu = govde["metinler"], True
            elif isinstance(govde.get("metin"), str):
                metinler, toplu = [govde["metin"]], False
            elif isinstance(govde.get("messages"), list):
                kullanici = [m.get("content", "") for m in govde["messages"] if m.get("role") == "user"]
                if not kullanici:
                    raise HTTPException(400, "messages içinde kullanıcı mesajı yok")
                metinler, toplu = [kullanici[-1]], False
            else:
                raise HTTPException(400, "gövde 'metin', 'metinler' ya da 'messages' içermeli")
            metinler = [str(m).strip() for m in metinler]
            if not metinler or any(not m for m in metinler):
                raise HTTPException(400, "boş metin")
            if len(metinler) > TOPLU_SINIR:
                raise HTTPException(400, f"en çok {TOPLU_SINIR} metin")
            t0 = time.perf_counter()
            sonuc = self.sinifla(metinler)
            ek = {"model": HF_REPO, "sure_ms": round((time.perf_counter() - t0) * 1000, 1)}
            return {"sonuclar": sonuc, **ek} if toplu else {**sonuc[0], **ek}

        return web
