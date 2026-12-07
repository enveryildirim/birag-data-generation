# BıRAG Duygu Analizi API

> 🔀 **Uygulamanın bu API'yi çağırması gerekmez:** [koordinatör](KOORDINATOR-API.md) her kullanıcı mesajında
> çağırır ve sonucu `birag.duygu` alanında döner. Bu doküman etiketlerin anlamı ve ruh hali takibi için
> referanstır. Giriş: [README.md](README.md).

Kullanıcının yazdığı bir mesajın **duygu tonunu** `pozitif` · `notr` · `negatif` olarak sınıflar ve üç sınıfın
olasılığını döner. Ruh hali takibinin girdisidir (öneri formu İP4: duygu analizi ajanı).

Bu API, [sohbet API'si](API.md) ve [nüks API'si](NUKS-API.md) ile aynı düzendedir:

- **Aynı API anahtarı** (`BIRAG_API_KEY`), aynı `Authorization: Bearer` başlığı.
- Sohbet için tuttuğunuz `messages` dizisini olduğu gibi gönderebilirsiniz; **son kullanıcı mesajı** sınıflanır.

> ⚠️ **Araştırma prototipidir.**
> - Etiket, mesajı yazanın **o anki duygu tonudur**; risk değildir. *«Üç aydır içmiyorum, gurur duyuyorum;
>   düğünde bir kadeh içsem bir şey olmaz»* `pozitif` çıkar — risk nüks API'sinin işidir.
> - Kriz algılamak için tasarlanmadı. Kriz / acil durum yönlendirmesini uygulamanızda ayrıca sağlayın.
> - Model sentetik mesajlarla, LLM etiketleriyle eğitildi. Klinik bir ölçek değildir.

---

## Entegrasyon özeti

1. Koordinatör, **her kullanıcı mesajında** bu uca bir istek atar (LangGraph'ta sabit bir düğüm; LLM'in
   «çağırayım mı» kararına bırakılmaz).
2. Sonucu (`etiket`, `olasiliklar`, zaman, oturum kimliği) ruh hali tablosuna yazın.
3. Günlük / haftalık eğilim ve oturum giriş–çıkış duygu durumu bu kayıtlardan **backend'de** hesaplanır
   (örn. günlük ortalama olasılık). Model ayrıca bir şey yapmaz.
4. Zaman aşımı 5 sn; `5xx` ve zaman aşımında bir kez yeniden deneyin, `400` / `401`'de denemeyin. API cevap
   vermezse sohbet akışı **durmamalı**; o mesajın duygu kaydı boş kalır.

---

## Bağlantı

| | |
|---|---|
| **Base URL** | `https://yildirim-developer34--birag-duygu-serve.us-east.modal.run` |
| **Uç nokta** | `POST /v1/duygu` · sağlık: `GET /health` |
| **Kimlik** | `Authorization: Bearer <BIRAG_API_KEY>` |
| **Girdi sınırı** | mesaj başına 256 token (uzun kısım kesilir); toplu istekte en çok 64 metin |
| **Biçim** | JSON (UTF-8) |

## İstek biçimleri

```json
{"metin": "Bugün işten sonra yürüyüşe çıktım, kafam hafifledi."}
```

```json
{"messages": [
  {"role": "user", "content": "Akşamları canım hâlâ çekiyor."},
  {"role": "assistant", "content": "Akşamlar zorlayıcı oluyor. O saatlerde neler yapıyorsun?"},
  {"role": "user", "content": "Balkona çıkıp on dakika yürüyorum, her seferinde işe yarıyor."}
]}
```

```json
{"metinler": ["iyiyim", "yine uyuyamadım", "toplantı saat üçte"]}
```

## Cevap

```json
{
  "etiket": "pozitif",
  "olasiliklar": {"pozitif": 0.91, "notr": 0.07, "negatif": 0.02},
  "model": "yildirim34/birag-duygu-berturk",
  "sure_ms": 38.2
}
```

Toplu istekte: `{"sonuclar": [{"etiket": …, "olasiliklar": {…}}, …], "model": …, "sure_ms": …}`.

## Hata kodları

| Kod | Anlamı | Yeniden dene |
|---|---|---|
| 400 | gövde hatalı (boş metin, 64'ten fazla metin, kullanıcı mesajı yok) | hayır |
| 401 | API anahtarı geçersiz | hayır |
| 5xx / zaman aşımı | sunucu hatası ya da soğuk açılış | bir kez |

## Python örneği

```python
import os, requests

URL = "https://yildirim-developer34--birag-duygu-serve.us-east.modal.run/v1/duygu"

def duygu(metin: str) -> dict | None:
    try:
        r = requests.post(URL, json={"metin": metin}, timeout=5,
                          headers={"Authorization": f"Bearer {os.environ['BIRAG_API_KEY']}"})
        r.raise_for_status()
        return r.json()
    except requests.RequestException:
        return None   # sohbet akışı durmaz; duygu kaydı boş kalır
```

## Etiket tanımı

Ayrıntı: [docs/duygu/etiket-rehberi.md](../../docs/duygu/etiket-rehberi.md) (v2, dondurulmuş). Kısaca:
`pozitif` yazanın olumlu bir duygu ya da değerlendirme ifade etmesi (gurur, rahatlama, umut, zor anı
atlatacağına güven, işe yarayan baş etme); `negatif` olumsuz duygu, sıkıntı ya da kaygı; `notr` duygu
işaretinin **yokluğu** (bilgi sorusu, olgu, plan). Karışık mesajda baskın duygu seçilir.
