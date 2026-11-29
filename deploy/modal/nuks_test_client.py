"""BıRAG nüks karar modeli API'si — deneme istemcisi (yalnız standart kütüphane).

    export NUKS_URL="https://<kullanici>--birag-nuks-serve.modal.run"
    export BIRAG_KEY="<API key>"
    uv run deploy/modal/nuks_test_client.py                 # örnek konuşma
    uv run deploy/modal/nuks_test_client.py konusma.json    # [{"role": "user", "content": "..."}, ...]

İlk istek soğuk başlangıç yüzünden birkaç dakika sürebilir (model yükleme).
"""
import json
import os
import sys
import time
import urllib.request

ORNEK = [
    {"role": "user", "content": "Geçen bahar içkiyi bıraktım ama bu hafta iş yerinde kutlama vardı, bir kadeh içtim."},
    {"role": "assistant", "content": "Kutlamada bir kadeh içtin. Sonrasında neler hissettin?"},
    {"role": "user", "content": "Ertesi gün kendime kızdım. Eşim yanımda, akşamları birlikte yürüyoruz; "
                                "yine de cuma akşamları aklıma geliyor."},
]

url = os.environ["NUKS_URL"].rstrip("/") + "/v1/nuks"
mesajlar = json.load(open(sys.argv[1], encoding="utf-8")) if len(sys.argv) > 1 else ORNEK
istek = urllib.request.Request(
    url, data=json.dumps({"messages": mesajlar}).encode("utf-8"),
    headers={"Authorization": f"Bearer {os.environ['BIRAG_KEY']}", "Content-Type": "application/json"})
t0 = time.time()
with urllib.request.urlopen(istek, timeout=900) as r:
    cevap = json.loads(r.read())
print(json.dumps(cevap, ensure_ascii=False, indent=1))
print(f"\n⏱ {time.time() - t0:.1f} sn (model içi {cevap.get('sure_sn')} sn)")
