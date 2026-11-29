# BıRAG Nüks Karar Modeli API

BıRAG sohbetlerini okuyup kişinin **nüks (yeniden kullanıma dönme) uyarı işaretlerini** dört soru üzerinden değerlendiren
karar modelinin test API'si. Model metin üretmez; her soru için **olasılık** döner.

Sohbet modeliyle ([API.md](API.md)) birlikte kullanılmak üzere tasarlandı: BıRAG'a gönderdiğiniz `messages` dizisinin
**aynısını** bu API'ye gönderirsiniz.

> ⚠️ **Araştırma prototipidir, klinik karar aracı değildir.**
> - Model **sentetik** (yapay olarak üretilmiş) sohbetlerle eğitildi. Gerçek nüks sonuçlarını değil, konuşmadaki uyarı
>   işaretlerini bir değerlendirme ölçütüne göre okumayı öğrendi.
> - Sonuçları **son kullanıcıya göstermeyin** ve kişi hakkında otomatik karar vermek için kullanmayın.
> - Kriz durumlarını algılamak için tasarlanmadı. Kriz / acil durum yönlendirmesini uygulamanızda ayrıca sağlayın.

---

## Bağlantı bilgileri

| | |
|---|---|
| **Base URL** | `https://yildirim-developer34--birag-nuks-serve.modal.run` |
| **Uç nokta** | `POST /v1/nuks` |
| **Kimlik doğrulama** | `Authorization: Bearer <API_KEY>` (anahtar size ayrıca iletilir) |
| **Girdi sınırı** | Konuşma için yaklaşık 6.900 token; aşan kısımda **en eski** turlar otomatik atılır |
| **Biçim** | JSON (UTF-8) |

API anahtarını kodun içine yazmayın, ortam değişkeninde tutun:

```bash
export BIRAG_NUKS_KEY="..."
```

---

## Hızlı başlangıç

### Python

```python
import os
import requests

URL = "https://yildirim-developer34--birag-nuks-serve.modal.run/v1/nuks"

messages = [
    {"role": "user", "content": "Geçen bahar içkiyi bıraktım ama bu hafta iş yerinde kutlama vardı, bir kadeh içtim."},
    {"role": "assistant", "content": "Kutlamada bir kadeh içtin. Sonrasında neler hissettin?"},
    {"role": "user", "content": "Ertesi gün kendime kızdım. Eşim yanımda, akşamları birlikte yürüyoruz; yine de cuma akşamları aklıma geliyor."},
]

resp = requests.post(
    URL,
    headers={"Authorization": f"Bearer {os.environ['BIRAG_NUKS_KEY']}"},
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
    Authorization: `Bearer ${process.env.BIRAG_NUKS_KEY}`,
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
  -H "Authorization: Bearer $BIRAG_NUKS_KEY" \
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

Gövdede **`messages`** gönderin. Biçim OpenAI / BıRAG sohbet API'siyle aynıdır.

| Alan | Durum | Açıklama |
|---|---|---|
| `messages` | **Zorunlu** | `[{"role": "user" \| "assistant" \| "system", "content": "..."}]` — sohbet sırasıyla |
| `state` | Alternatif | `messages` yerine hazır metin: `"Kullanıcı: …\nBıRAG: …"` (her tur yeni satırda) |

Kurallar:
- **En az bir `user` mesajı** olmalı.
- `system` mesajları **yok sayılır**. BıRAG'ın sistem promptunu göndermeniz gerekmez, gönderirseniz de zararı yok.
- Yalnız `user`, `assistant` ve `system` rolleri kabul edilir. `tool` gibi başka roller `400` döner.
- `content` düz metin ya da OpenAI içerik parçaları (`[{"type": "text", "text": "..."}]`) olabilir. Boş mesajlar atlanır.
- API **durumsuzdur** (stateless): her istekte o ana kadarki sohbetin tamamını gönderin.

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

### Alanlar

| Alan | Açıklama |
|---|---|
| `cevap.<soru>.answer` | En olası seviye. `score` sorularında tam sayı (`0`, `1`, …), `recent_lapse`'te `true` / `false` |
| `cevap.<soru>.probabilities` | Her seviyenin olasılığı (toplam 1). **Kararı buna göre verin**, yalnız `answer`'a değil |
| `cevap.<soru>.confidence` | `answer`'ın olasılığı (yalnız `score` tipinde) |
| `cevap.<soru>.score` | Beklenen seviye, yani olasılıklarla ağırlıklı ortalama (ör. `0.46`: "düşük ile orta arası, düşüğe yakın") |
| `cevap.<soru>.noul` | `true` olasılığı (yalnız `recent_lapse`) |
| `cevap.<soru>.legend` | Seviyelerin Türkçe açıklaması; arayüzde etiket olarak kullanılabilir |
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

## Entegrasyon önerileri

### Ne zaman çağırmalı
- En uygun an **oturum sonu**: kişi BıRAG ile konuşmayı bitirdiğinde bütün sohbeti bir kez gönderin.
- Her mesajda çağırmayın. Model tek bir oturumun bütününü okuyacak şekilde eğitildi; çok kısa konuşmalarda sonuç zayıftır.
- Çağrıyı kullanıcının beklemediği arka planda yapın (kuyruk / iş). Cevap sohbet akışını bekletmemeli.

### Sonucu nasıl kullanmalı
- Sonucu **dahili kayda** yazın (`model`, `etiket`, zaman ve `probabilities` ile birlikte). Kişiye göstermeyin.
- `answer` yerine **olasılıkları** saklayın. Eşik koyacaksanız (ör. `relapse_risk` için `P(2) ≥ 0.5`), eşiği sizin
  ekibiniz belirlemeli; bu API klinik eşik önermez.
- En güvenilir sorular `recent_lapse`, `self_efficacy` ve `craving_level`. `relapse_risk` diğerlerinden daha zayıf
  (aşağıdaki tabloya bakın).

### Uzun sohbetler
Konuşma sınırı aşarsa sunucu **en eski** turları atar ve `girdi.atilan_eski_tur` ile bildirir. Modelin eğitildiği
konuşmalar tek oturumluk ve kısadır; birden çok oturumu art arda birleştirip göndermeyin, her oturumu ayrı değerlendirin.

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
sürümdür; veri seti tamamlandığında yeni sürüm yayınlanacak ve `model` / `etiket` alanları değişecektir.

---

## Ayrıntılar

### Sağlık kontrolü
`GET /health` anahtar istemez; model yüklüyse `{"durum": "ok", "model": "...", "etiket": "..."}` döner.

### İlk istek yavaş olabilir (soğuk başlangıç)
Sunucu kullanılmadığında 5 dakika sonra kapanır. Uzun aradan sonraki ilk istek, model yüklenirken **1–3 dakika**
sürebilir; sunucu açıkken sonraki istekler hızlıdır. İstemci zaman aşımını **en az 600 saniye** yapın.

### Kapasite
Bu bir **test sunucusudur**: tek GPU üzerinde aynı anda bir istek işlenir, diğerleri sıraya girer. Yük testi veya
toplu (batch) çağrı yapmayın; toplu değerlendirme gerekiyorsa proje sahibiyle görüşün.

---

## Hata kodları

| Kod | Anlamı | Ne yapmalı |
|---|---|---|
| `401` | API anahtarı eksik / hatalı (`geçersiz API anahtarı`) | `Authorization: Bearer <API_KEY>` başlığını kontrol edin |
| `400` | Geçersiz konuşma: kullanıcı mesajı yok, desteklenmeyen rol, boş konuşma ya da `state` biçimi hatalı | `detail` alanındaki mesaja göre isteği düzeltin |
| `500` | Gövde geçerli JSON değil ya da sunucu hatası | JSON'u kontrol edin; sürerse proje sahibine bildirin |
| Zaman aşımı | Soğuk başlangıç | Zaman aşımını artırın (≥ 600 sn) ve tekrar deneyin |

---

## Kullanım kuralları

- API anahtarını **paylaşmayın** ve istemci tarafı (tarayıcı / mobil uygulama) koduna gömmeyin; çağrıları kendi
  backend'iniz üzerinden yapın.
- Sonuçlar **kişiye gösterilmez**, tanı ya da otomatik karar için kullanılmaz; yalnız araştırma ve dahili izleme içindir.
- Kişisel / hassas verileri test için göndermeyin.

Sorun veya geri bildirim için: proje sahibiyle iletişime geçin.
