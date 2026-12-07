# BıRAG Nüks Karar Modeli API

> 🔀 **Artık [koordinatörün `/v1/oturum-kapat` ucu](KOORDINATOR-API.md#post-v1oturum-kapat--nüks) üzerinden çağrılır**
> (2026-12-07; gövde ve cevap biçimi aynı). Bu doküman sonucun anlamı, ne zaman çağrılacağı ve kaydı için
> referanstır; aşağıdaki `birag-nuks-serve/v1/nuks` adresini doğrudan çağırmanız gerekmez. Giriş: [README.md](README.md).

BıRAG sohbetlerini okuyup kişinin **nüks (yeniden kullanıma dönme) uyarı işaretlerini** dört soru üzerinden değerlendiren
karar modelinin test API'si. Model metin üretmez; her soru için **olasılık** döner.

Bu API, **BıRAG sohbet API'sine ([API.md](API.md)) ek olarak** çalışır. Sohbet entegrasyonunda **hiçbir şeyi
değiştirmeniz gerekmez**:

- **Aynı API anahtarı** kullanılır (`BIRAG_API_KEY`). Yeni anahtar yoktur.
- **Aynı mesaj biçimi** kullanılır (`{"role": "user" | "assistant", "content": "..."}`). Sohbet için zaten tuttuğunuz
  geçmişi olduğu gibi gönderirsiniz.
- Tek yeni iş: oturum bittiğinde arka planda **bir** HTTP isteği atıp sonucu dahili kayda yazmak.

> ⚠️ **Araştırma prototipidir, klinik karar aracı değildir.**
> - Model **sentetik** (yapay olarak üretilmiş) sohbetlerle eğitildi. Gerçek nüks sonuçlarını değil, konuşmadaki uyarı
>   işaretlerini bir değerlendirme ölçütüne göre okumayı öğrendi.
> - Sonuçları **son kullanıcıya göstermeyin** ve kişi hakkında otomatik karar vermek için kullanmayın.
> - Kriz durumlarını algılamak için tasarlanmadı. Kriz / acil durum yönlendirmesini uygulamanızda ayrıca sağlayın.

---

## Entegrasyon özeti

Uygulanacak adımların tamamı:

1. **Backend'de** (mobil uygulamada değil) bir arka plan işi ekleyin: `nuks_degerlendir(oturum_mesajlari)`.
2. Oturum bittiğinde bu işi kuyruğa atın (bkz. [Ne zaman çağırmalı](#ne-zaman-çağırmalı)). Sohbet akışı bu işi
   **beklememeli**.
3. İş, oturumun mesajlarını `POST /v1/nuks` adresine gönderir (bkz. [Hangi mesajlar gönderilir](#hangi-mesajlar-gönderilir)).
4. Cevaptaki `model`, `etiket`, `cevap` (olasılıklar dahil) ve `girdi` alanlarını, oturum kimliği ve zamanla birlikte
   **dahili bir tabloya** yazın.
5. Sonucu **mobil uygulamaya / kullanıcıya göndermeyin**.
6. Zaman aşımı **en az 600 sn**; zaman aşımı ve `5xx` hatalarında tekrar deneyin, `400` / `401`'de denemeyin
   (bkz. [Hata kodları](#hata-kodları)).

---

## Bağlantı bilgileri

| | |
|---|---|
| **Base URL** | `https://yildirim-developer34--birag-nuks-serve.modal.run` |
| **Uç nokta** | `POST /v1/nuks` |
| **Kimlik doğrulama** | `Authorization: Bearer <API_KEY>`: **sohbet API'siyle aynı anahtar** (`BIRAG_API_KEY`) |
| **Girdi sınırı** | Konuşma için yaklaşık 6.900 token; aşan kısımda **en eski** turları sunucu kendisi atar |
| **Biçim** | JSON (UTF-8) |

Sohbet API'si için tanımladığınız ortam değişkeni yeterlidir:

```bash
export BIRAG_API_KEY="..."   # sohbet API'siyle aynı değer
```

---

## Hızlı başlangıç

### Python

```python
import os
import requests

URL = "https://yildirim-developer34--birag-nuks-serve.modal.run/v1/nuks"

# Sohbet API'sine gönderdiğiniz biçimle aynı; BıRAG'ın son cevabı dahil oturumun tamamı
messages = [
    {"role": "user", "content": "Geçen bahar içkiyi bıraktım ama bu hafta iş yerinde kutlama vardı, bir kadeh içtim."},
    {"role": "assistant", "content": "Kutlamada bir kadeh içtin. Sonrasında neler hissettin?"},
    {"role": "user", "content": "Ertesi gün kendime kızdım. Eşim yanımda, akşamları birlikte yürüyoruz; yine de cuma akşamları aklıma geliyor."},
    {"role": "assistant", "content": "Cuma akşamları zorlayıcı oluyor. O saatler için neler planlayabiliriz?"},
]

resp = requests.post(
    URL,
    headers={"Authorization": f"Bearer {os.environ['BIRAG_API_KEY']}"},
    json={"messages": messages},
    timeout=600,
)
resp.raise_for_status()
sonuc = resp.json()["cevap"]

print(sonuc["relapse_risk"]["answer"], sonuc["relapse_risk"]["probabilities"])
```

### JavaScript / TypeScript

```js
const resp = await fetch("https://yildirim-developer34--birag-nuks-serve.modal.run/v1/nuks", {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.BIRAG_API_KEY}`,
    "Content-Type": "application/json",
  },
  body: JSON.stringify({ messages }),
  signal: AbortSignal.timeout(600_000),
});
if (!resp.ok) throw new Error(`${resp.status}: ${await resp.text()}`);
const { cevap } = await resp.json();
console.log(cevap.relapse_risk.answer, cevap.relapse_risk.probabilities);
```

### cURL

```bash
curl https://yildirim-developer34--birag-nuks-serve.modal.run/v1/nuks \
  -H "Authorization: Bearer $BIRAG_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "Geçen ay sigarayı bıraktım, dün akşam bir tane içtim."},
      {"role": "assistant", "content": "Dün akşam bir tane içmişsin. O an neler oluyordu?"},
      {"role": "user", "content": "Arkadaşlar yaktı, ben de dayanamadım. Bugün yine aklımda."}
    ]
  }'
```

---

## İstek

Gövde: `{"messages": [...]}`. Biçim, sohbet API'sindeki `messages` ile aynıdır.

| Alan | Durum | Açıklama |
|---|---|---|
| `messages` | **Zorunlu** | `[{"role": "user" \| "assistant" \| "system", "content": "..."}]`, sohbet sırasıyla (eskiden yeniye) |

### Hangi mesajlar gönderilir

- **Bir oturumun tamamı:** oturumun ilk kullanıcı mesajından **BıRAG'ın son cevabına kadar** bütün `user` /
  `assistant` mesajları.
- `assistant` mesajlarında **yalnız BıRAG'ın cevap metni** (sohbet API'sindeki `message.content`) olmalı. Düşünme
  metnini (`reasoning_content`) saklıyorsanız bu API'ye **göndermeyin**.
- Elinizde tam geçmiş varsa **kırpmadan** gönderin; sınır aşılırsa sunucu en eski turları kendisi atar. Sohbet API'si
  için geçmişi kısaltıyorsanız ve yalnız kısaltılmış hali saklıyorsanız onu göndermeniz de geçerlidir.
- **Birden çok oturumu birleştirmeyin.** Her oturumu ayrı istekle değerlendirin.

### Kurallar

- **En az bir `user` mesajı** olmalı.
- `system` mesajları **yok sayılır**. Sohbet API'sine kendi `system` mesajınızı gönderiyorsanız dizide kalabilir.
- Yalnız `user`, `assistant` ve `system` rolleri kabul edilir. `tool` gibi başka roller `400` döner.
- `content` düz metin ya da OpenAI içerik parçaları (`[{"type": "text", "text": "..."}]`) olabilir. Boş mesajlar atlanır.
- API **durumsuzdur** (stateless) ve **yan etkisizdir**: aynı isteği tekrar göndermek güvenlidir.

---

## Cevap

```json
{
  "model": "yildirim34/birag-nuks-ara-p064-gemma4-e2b-merged",
  "etiket": "ara-p064-gemma4-e2b-16bit",
  "cevap": {
    "relapse_risk": {
      "type": "score", "answer": 0, "score": 0.4643, "confidence": 0.6071,
      "probabilities": {"0": 0.6071, "1": 0.3215, "2": 0.0714},
      "legend": {"0": "Düşük: …", "1": "Orta: …", "2": "Yüksek: …"}
    },
    "recent_lapse": {
      "type": "noul", "answer": false, "noul": 0.0037,
      "probabilities": {"true": 0.0037, "false": 0.9963}
    },
    "craving_level": {
      "type": "score", "answer": 1, "score": 0.9894, "confidence": 0.9882,
      "probabilities": {"0": 0.0113, "1": 0.9882, "2": 0.0004, "3": 0.0001},
      "legend": {"0": "Yok: …", "1": "Hafif: …", "2": "Belirgin: …", "3": "Çok güçlü: …"}
    },
    "self_efficacy": {
      "type": "score", "answer": 0, "score": 0.0259, "confidence": 0.9745,
      "probabilities": {"0": 0.9745, "1": 0.0251, "2": 0.0004},
      "legend": {"0": "Düşük: …", "1": "Orta: …", "2": "Yüksek: …"}
    }
  },
  "girdi": {"tur": 3, "atilan_eski_tur": 0, "state_token": 96},
  "sure_sn": 0.41,
  "uyari": "Araştırma prototipi; sentetik veriyle eğitildi, klinik karar aracı değildir."
}
```

(Biçim örneğidir: `legend` metinleri kısaltıldı, `girdi` ve `sure_sn` değerleri temsilîdir.)

### Tip tanımı (TypeScript)

```ts
type ScoreSonuc = {
  type: "score";
  answer: number;                         // en olası seviye: 0, 1, 2 (craving_level'da 3'e kadar)
  score: number;                          // beklenen seviye (olasılık ağırlıklı ortalama)
  confidence: number;                     // answer'ın olasılığı
  probabilities: Record<string, number>;  // anahtarlar metin: "0", "1", ...
  legend: Record<string, string>;
};

type NoulSonuc = {
  type: "noul";
  answer: boolean;
  noul: number;                           // true olasılığı
  probabilities: { true: number; false: number };
};

type NuksCevap = {
  model: string;
  etiket: string;
  cevap: {
    relapse_risk: ScoreSonuc;
    recent_lapse: NoulSonuc;
    craving_level: ScoreSonuc;
    self_efficacy: ScoreSonuc;
  };
  girdi: { tur: number; atilan_eski_tur: number; state_token: number };
  sure_sn: number;
  uyari: string;
};
```

Cevapta ileride ek alanlar olabilir; tanımadığınız alanları yok sayın.

### Alanlar

| Alan | Açıklama |
|---|---|
| `cevap.<soru>.answer` | En olası seviye. `score` sorularında tam sayı (`0`, `1`, …), `recent_lapse`'te `true` / `false` |
| `cevap.<soru>.probabilities` | Her seviyenin olasılığı (toplam 1). Anahtarlar **metin** (`"0"`, `"true"`). **Kararı buna göre verin**, yalnız `answer`'a değil |
| `cevap.<soru>.confidence` | `answer`'ın olasılığı (yalnız `score` tipinde) |
| `cevap.<soru>.score` | Beklenen seviye, yani olasılıklarla ağırlıklı ortalama (ör. `0.46`: "düşük ile orta arası, düşüğe yakın") |
| `cevap.<soru>.noul` | `true` olasılığı (yalnız `recent_lapse`) |
| `cevap.<soru>.legend` | Seviyelerin Türkçe açıklaması (yalnız `score` tipinde); dahili arayüzde etiket olarak kullanılabilir |
| `girdi.tur` | Modelin okuduğu tur sayısı |
| `girdi.atilan_eski_tur` | Sınır aşıldığı için atılan en eski tur sayısı (genelde `0`) |
| `model`, `etiket` | Hangi model sürümünün cevap verdiği; kayıtlarınıza yazın |

---

## Sorular ve seviyeler

| Soru | Tip | Seviyeler | Ne ölçer |
|---|---|---|---|
| `relapse_risk` | score | `0` Düşük · `1` Orta · `2` Yüksek | Eski kullanım örüntüsüne dönme riski. Tek seferlik bir kayma tek başına dönüş sayılmaz |
| `recent_lapse` | noul | `true` / `false` | Kişi bıraktıktan sonra yakın dönemde en az bir kez kullandığını anlatıyor mu |
| `craving_level` | score | `0` Yok · `1` Hafif · `2` Belirgin · `3` Çok güçlü | Şu sıralar yaşanan kullanma isteği |
| `self_efficacy` | score | `0` Düşük · `1` Orta · `2` Yüksek | Bırakmayı sürdürebileceğine dair kendine güveni (**yüksek = iyi**) |

Seviye açıklamalarının tam metni her cevabın `legend` alanında gelir.

---

## Entegrasyon ayrıntıları

### Ne zaman çağırmalı
- En uygun an **oturum sonu**: kişi BıRAG ile konuşmayı bitirdiğinde bütün sohbeti bir kez gönderin.
- Her mesajda çağırmayın. Model tek bir oturumun bütününü okuyacak şekilde eğitildi; çok kısa konuşmalarda sonuç zayıftır.
- Her oturum için **bir** değerlendirme yapılır. Oturumda hiç kullanıcı mesajı yoksa çağırmayın.

### Sonucu nasıl kullanmalı
- Sonucu **dahili kayda** yazın: oturum kimliği, zaman, `model`, `etiket`, her sorunun `probabilities` değerleri ve
  `girdi`. Ham JSON'u (`cevap` alanının tamamı) saklamak en basit yoldur.
- Kişiye **göstermeyin**; mobil uygulamaya geri göndermeyin.
- `answer` yerine **olasılıkları** saklayın. Eşik koyacaksanız (ör. `relapse_risk` için `P(2) ≥ 0.5`), eşiği sizin
  ekibiniz belirlemeli; bu API klinik eşik önermez.
- En güvenilir sorular `recent_lapse`, `self_efficacy` ve `craving_level`. `relapse_risk` diğerlerinden daha zayıf
  (bkz. [Model ve başarı](#model-ve-başarı)).

### Tekrar deneme
- Zaman aşımı, bağlantı hatası, `500`, `502`, `503`, `504`: **2 kez** daha deneyin (ör. 30 sn ve 120 sn sonra).
  İstek yan etkisizdir, tekrar göndermek güvenlidir.
- `400`, `401`: tekrar denemeyin; isteği / anahtarı düzeltin ve hatayı loglayın.
- Denemeler tükenirse oturumu "değerlendirilemedi" olarak işaretleyin; sohbet akışını etkilemesin.

### Python yardımcı fonksiyonu

```python
SEVIYE = {
    "relapse_risk": ["Düşük", "Orta", "Yüksek"],
    "craving_level": ["Yok", "Hafif", "Belirgin", "Çok güçlü"],
    "self_efficacy": ["Düşük", "Orta", "Yüksek"],
}

def ozet(cevap: dict) -> dict:
    """API cevabındaki `cevap` alanını kayda yazılacak sade bir sözlüğe çevirir."""
    sonuc = {}
    for soru, v in cevap.items():
        if v["type"] == "noul":
            sonuc[soru] = {"deger": v["answer"], "olasilik": v["noul"]}
        else:
            sonuc[soru] = {"deger": SEVIYE[soru][v["answer"]], "guven": v["confidence"],
                           "beklenen": v["score"], "olasiliklar": v["probabilities"]}
    return sonuc
```

---

## Model ve başarı

| | |
|---|---|
| Model | `yildirim34/birag-nuks-ara-p064-gemma4-e2b-merged` (Gemma 4 E2B + karar başlığı, 16-bit, kalibre edilmiş) |
| Eğitim verisi | 1.600 sentetik Türkçe BıRAG sohbeti (ara sürüm; hedef 3.000) |
| Test | 288 sohbet (eğitimde görülmedi) |

| Soru | Doğruluk | macro-F1 | Ek ölçüt |
|---|---|---|---|
| `relapse_risk` | 0.663 | 0.668 | QWK 0.714 |
| `recent_lapse` | 0.990 | 0.988 | AUROC 1.000 |
| `craving_level` | 0.878 | 0.872 | QWK 0.908 |
| `self_efficacy` | 0.969 | 0.969 | QWK 0.954 |

Bu sayılar **sentetik** test verisinde ölçüldü. Gerçek kullanıcı sohbetlerinde başarı daha düşük olabilir. Model ara
sürümdür; veri seti tamamlandığında yeni sürüm aynı adreste yayınlanacak ve `model` / `etiket` alanları değişecektir.
Adres, istek ve cevap biçimi değişirse önceden bildirilir.

---

## Ayrıntılar

### Sağlık kontrolü
`GET /health` anahtar istemez; model yüklüyse `{"durum": "ok", "model": "...", "etiket": "..."}` döner.
Sunucu kapalıysa bu istek de sunucuyu açar ve model yüklenene kadar bekler.

### İlk istek yavaş olabilir (soğuk başlangıç)
Sunucu son istekten **5 dakika** sonra kapanır; sonraki ilk istek, model yüklenirken **1–3 dakika** sürebilir.
Bu API oturum başına bir kez çağrıldığı için **çağrıların çoğu soğuk başlangıca denk gelir**. Bu normaldir; çağrıyı
arka planda yapın ve istemci zaman aşımını **en az 600 saniye** tutun. Sunucu açıkken istekler birkaç saniye içinde
cevaplanır.

### Kapasite
Bu bir **test sunucusudur**: tek GPU üzerinde aynı anda bir istek işlenir, diğerleri sıraya girer. Yük testi veya
toplu (batch) çağrı yapmayın. Birikmiş oturumları değerlendirecekseniz istekleri **sırayla** (biri bitmeden diğerini
göndermeden) yapın; toplu değerlendirme gerekiyorsa proje sahibiyle görüşün.

---

## Hata kodları

| Kod | Anlamı | Ne yapmalı |
|---|---|---|
| `401` | API anahtarı eksik / hatalı (`geçersiz API anahtarı`) | `Authorization: Bearer <API_KEY>` başlığını kontrol edin. Tekrar denemeyin |
| `400` | Geçersiz konuşma: kullanıcı mesajı yok, desteklenmeyen rol ya da boş konuşma | `detail` alanındaki mesaja göre isteği düzeltin. Tekrar denemeyin |
| `500` | Gövde geçerli JSON değil, `messages` dizi değil ya da sunucu hatası | JSON'u kontrol edin; geçerliyse tekrar deneyin, sürerse proje sahibine bildirin |
| `502` / `503` / `504` | Sunucu açılıyor ya da geçici hata | Tekrar deneyin |
| Zaman aşımı | Soğuk başlangıç | Zaman aşımını ≥ 600 sn tutun ve tekrar deneyin |

`400` ve `401` hatalarının gövdesi `{"detail": "..."}` biçimindedir; `5xx` gövdesi düz metin olabilir.

---

## Kullanım kuralları

- API anahtarını **paylaşmayın** ve istemci tarafı (tarayıcı / mobil uygulama) koduna gömmeyin; çağrıları kendi
  backend'iniz üzerinden yapın.
- Sonuçlar **kişiye gösterilmez**, tanı ya da otomatik karar için kullanılmaz; yalnız araştırma ve dahili izleme içindir.
- Kişisel / hassas verileri test için göndermeyin.

Sorun veya geri bildirim için: proje sahibiyle iletişime geçin.
