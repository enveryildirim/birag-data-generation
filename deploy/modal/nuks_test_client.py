"""BıRAG nüks karar modeli API'si — deneme istemcisi (yalnız standart kütüphane).

    export BIRAG_KEY="<API key>"      # Modal'daki birag-api-key secret'ının API_KEY değeri (API_KEY adı da olur)
    export NUKS_URL="https://..."     # isteğe bağlı; verilmezse varsayılan Modal adresi
    uv run deploy/modal/nuks_test_client.py                 # örnek konuşma
    uv run deploy/modal/nuks_test_client.py konusma.json    # [{"role": "user", "content": "..."}, ...]

Modal secret'ı yalnız Modal konteynerinin içinde görünür (sunucu onu os.environ["API_KEY"] ile okur); bu istemci
yerelde çalıştığı için anahtarı ortam değişkeninden alır. İlk istek soğuk başlangıç yüzünden birkaç dakika sürebilir.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

ORNEK = [
    {"role": "user", "content": "Geçen bahar içkiyi bıraktım ama bu hafta iş yerinde kutlama vardı, bir kadeh içtim."},
    {"role": "assistant", "content": "Kutlamada bir kadeh içtin. Sonrasında neler hissettin?"},
    {"role": "user", "content": "Ertesi gün kendime kızdım. Eşim yanımda, akşamları birlikte yürüyoruz; "
                                "yine de cuma akşamları aklıma geliyor."},
]

VARSAYILAN_URL = "https://yildirim-developer34--birag-nuks-serve.modal.run"
url = os.environ.get("NUKS_URL", VARSAYILAN_URL).rstrip("/") + "/v1/nuks"
anahtar = os.environ.get("BIRAG_KEY") or os.environ.get("API_KEY")
if not anahtar:
    sys.exit("⛔ BIRAG_KEY (ya da API_KEY) ortam değişkeni yok — birag-api-key secret'ındaki API_KEY değerini ver")
mesajlar = json.load(open(sys.argv[1], encoding="utf-8")) if len(sys.argv) > 1 else ORNEK
istek = urllib.request.Request(
    url, data=json.dumps({"messages": mesajlar}).encode("utf-8"),
    headers={"Authorization": f"Bearer {anahtar}", "Content-Type": "application/json"})
t0 = time.time()
try:
    with urllib.request.urlopen(istek, timeout=900) as r:
        cevap = json.loads(r.read())
except urllib.error.HTTPError as e:
    sys.exit(f"⛔ HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:500]}")
print(json.dumps(cevap, ensure_ascii=False, indent=1))
print(f"\n⏱ {time.time() - t0:.1f} sn (model içi {cevap.get('sure_sn')} sn)")
