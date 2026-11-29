"""
BıRAG nüks karar modeli (FastDecisionModel, birleşik 16-bit) -> Modal serverless API (PyTorch + Unsloth, NVIDIA L4)

Sohbet modelinden (birag_modal.py, llama.cpp + GGUF) farkı: Gemma backbone'lu karar modelinin GGUF dışa aktarımı yok
(T1), head'i de llama.cpp taşımaz. Bu yüzden model Unsloth ile PyTorch'ta yüklenir ve `FastDecisionModel.predict`
çağrılır. Model metin üretmez; 4 soruya olasılık döner (relapse_risk · recent_lapse · craving_level · self_efficacy).

    istemci ──> FastAPI (Modal web adresi) ──> FastDecisionModel.predict (aynı süreç, GPU)

- Uç: POST <URL>/v1/nuks  · gövde {"messages": [...]} (OpenAI biçimi) ya da {"state": "Kullanıcı: …\\nBıRAG: …"}
- Kimlik: "Authorization: Bearer <API_KEY>" (sohbet API'siyle aynı Modal secret'ı: birag-api-key)
- Sorular modelle birlikte gelir: defterin model klasörüne yazdığı `nuks-servis.json` (eğitimdeki metinlerin aynısı).
- İstek yoksa GPU kapanır (scale-to-zero).

Bir kerelik hazırlık:
    modal secret create huggingface HF_TOKEN=<okuma yetkili token>     # depo ÖZEL; token koda yazılmaz
Adımlar (proje klasöründe):
    1. PAKETLER'i defterin son hücresinin yazdırdığı sürümlerle güncelle (eğitimle aynı Unsloth sürümü şart)
    2. modal run deploy/modal/nuks_modal.py::download     # modeli volume'a indirir (HF_REPO değişince yeniden)
    3. modal deploy deploy/modal/nuks_modal.py            # API'yi yayınlar
    4. uv run deploy/modal/nuks_test_client.py            # deneme isteği
"""

import json
import os
from pathlib import Path

import modal

HF_REPO = "yildirim34/birag-nuks-ara-p056-gemma4-e4b-merged"   # defterdeki HF_REPO_MERGED (özel depo)
MODEL_DIR = "/models"
MODEL_YOLU = f"{MODEL_DIR}/{HF_REPO.split('/')[-1]}"
GPU = "L4"              # 24 GB; E4B 16-bit çıkarımına yeter (T7 eğitim tepesi 17.9 GB)
YUKLE_4BIT = False      # D7 sonucuna göre True (bitsandbytes 4-bit) yapılabilir — kalibrasyon yeniden ölçülmeli
IDLE_SECONDS = 300
URL_LABEL = "birag-nuks-serve"   # -> https://<kullanici>--birag-nuks-serve.modal.run
STATE_TOKEN_BUTCE = 6900          # max_len 8192 − soru metinleri ve şablon (~1.060 token, T7) − pay

# Eğitim koşusundaki sürümler (defter SONUC["surumler"]). Şimdilik T7 sürümleri; eğitimden sonra güncelle.
PAKETLER = {
    "unsloth": "2026.11.12",
    "unsloth_zoo": "2026.11.12",
    "transformers": "5.17.0",
    "torch": "2.14.1",
    "peft": "0.21.2",
    "trl": "1.15.0",
}

app = modal.App("birag-nuks")
models = modal.Volume.from_name("birag-nuks-models", create_if_missing=True)

download_image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("huggingface_hub")
    .env({"HF_XET_HIGH_PERFORMANCE": "1"})
)

server_image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("build-essential", "git")   # triton çekirdek derlemesi C derleyicisi ister
    .pip_install(*[f"{p}=={v}" for p, v in PAKETLER.items()], "fastapi[standard]")
    .add_local_file(Path(__file__).parent / "nuks_durum.py", "/root/nuks_durum.py")
)


@app.function(image=download_image, volumes={MODEL_DIR: models},
              secrets=[modal.Secret.from_name("huggingface")], timeout=60 * 60)
def download():
    from huggingface_hub import snapshot_download

    path = snapshot_download(repo_id=HF_REPO, local_dir=MODEL_YOLU, token=os.environ["HF_TOKEN"])
    models.commit()
    servis = Path(path) / "nuks-servis.json"
    if not servis.exists():
        raise SystemExit("⛔ nuks-servis.json yok — model defterin 8. hücresiyle kaydedilmeli")
    print(f"Model hazır: {path}\n", servis.read_text(encoding="utf-8")[:600])


@app.cls(
    image=server_image,
    gpu=GPU,
    volumes={MODEL_DIR: models},
    secrets=[modal.Secret.from_name("birag-api-key")],
    scaledown_window=IDLE_SECONDS,
    timeout=10 * 60,
    max_containers=1,   # test amaçlı: aynı anda en fazla 1 GPU
)
class NuksModel:
    @modal.enter()
    def yukle(self):
        from unsloth import FastDecisionModel

        self.servis = json.loads(Path(MODEL_YOLU, "nuks-servis.json").read_text(encoding="utf-8"))
        self.model, self.tokenizer = FastDecisionModel.from_pretrained(
            model_name=MODEL_YOLU, max_seq_length=self.servis.get("max_seq", 8192), load_in_4bit=YUKLE_4BIT)
        FastDecisionModel.for_inference(self.model)
        self.FDM = FastDecisionModel
        self.tk = getattr(self.tokenizer, "tokenizer", self.tokenizer)
        print("model hazır:", {k: self.servis.get(k) for k in ("etiket", "model", "veri")})

    def say(self, metin: str) -> int:
        return len(self.tk(metin, add_special_tokens=False)["input_ids"])

    @modal.asgi_app(label=URL_LABEL)
    def api(self):
        import time

        from fastapi import FastAPI, HTTPException, Request

        import nuks_durum as ND

        web = FastAPI(title="BıRAG nüks karar modeli")

        def yetki(req: Request):
            if req.headers.get("authorization") != f"Bearer {os.environ['API_KEY']}":
                raise HTTPException(401, "geçersiz API anahtarı")

        @web.get("/health")
        def health():
            return {"durum": "ok", "model": HF_REPO, "etiket": self.servis.get("etiket")}

        @web.post("/v1/nuks")
        async def nuks(req: Request):
            yetki(req)
            govde = await req.json()
            try:
                if govde.get("state"):
                    turlar = ND.state_coz(govde["state"])
                else:
                    turlar = ND.turlar_kur(govde.get("messages") or [])
            except ValueError as e:
                raise HTTPException(400, str(e))
            if not turlar:
                raise HTTPException(400, "boş konuşma")
            state, atilan = ND.kirp(turlar, self.say, STATE_TOKEN_BUTCE)
            t0 = time.time()
            cevap = self.FDM.predict(self.model, self.tokenizer, state, self.servis["questions"])
            return {
                "model": HF_REPO,
                "etiket": self.servis.get("etiket"),
                "cevap": ND.jsonable(cevap),
                "girdi": {"tur": len(turlar) - atilan, "atilan_eski_tur": atilan, "state_token": self.say(state)},
                "sure_sn": round(time.time() - t0, 3),
                "uyari": "Araştırma prototipi; sentetik veriyle eğitildi, klinik karar aracı değildir.",
            }

        return web
