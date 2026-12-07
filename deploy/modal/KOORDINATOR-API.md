# BıRAG Koordinatör API

Uygulamanın BıRAG ile konuştuğu **tek giriş noktası**. Koordinatör dört ajanı sabit bir akışla çağırır;
uygulama ajanlarla ayrı ayrı konuşmaz.

```
kullanıcı mesajı ─► kriz katmanı ─┬─ kriz ───────────────────────────────► sabit güvenlik mesajı (model çağrılmaz)
                                  └─ değil ─► duygu analizi ┐
                                             bilgi tabanı ──┴─► terapi rehberlik (varsa bilgiyle) ─► cevap
oturum sonu ─► risk değerlendirme (nüks) — sonuç kullanıcıya gösterilmez
```

> ℹ️ **Kapalı pilot testlerde kullanılabilir.** Ekip içi ve gözetimli pilot testler için hazır. Genel kullanıma
> açılış, kriz katmanının (kalıp listesi ve güvenlik mesajı) uzman onayından sonra yapılacak. Cevap üslubu
> geliştirilmeye devam ediyor; ayrıntı [Bilinen sınırlılıklar](#bilinen-sınırlılıklar) bölümünde.

---

## Önce bunlar

1. **API anahtarı backend'de durur, mobil uygulamada değil.** Uygulama paketine gömülen anahtar kolayca
   çıkarılır. Mobil uygulama kendi backend'inizle konuşur; backend koordinatörü çağırır.
2. **Sohbet modelini (`birag-api-serve`) ve nüks servisini (`birag-nuks-serve`) artık doğrudan çağırmayın.**
   Doğrudan çağrı kriz katmanını atlar. Her şey bu dokümandaki uçlardan geçer.
3. **Anahtar** öteki BıRAG API'leriyle aynıdır (`BIRAG_API_KEY`); size ayrı ve güvenli bir kanaldan iletilir.

## Bağlantı

| | |
|---|---|
| **Base URL** | `https://yildirim-developer34--birag-koordinator-serve.us-east.modal.run` |
| **Kimlik** | `Authorization: Bearer <BIRAG_API_KEY>` |
| **Biçim** | JSON (UTF-8) |

| Uç | Ne zaman |
|---|---|
| `POST /v1/chat/completions` | **Mevcut sohbet entegrasyonu için önerilen.** OpenAI uyumlu; yalnız base URL değişir |
| `POST /v1/sohbet` | Sıfırdan yazılan kod için daha sade alternatif (aynı sonuç, düz JSON) |
| `POST /v1/oturum-kapat` | Oturum bitince bir kez, arka planda (nüks değerlendirmesi) |
| `GET /health` | Sağlık kontrolü (anahtar gerekmez) |

---

## `POST /v1/chat/completions` — önerilen

[Sohbet API'si](API.md) ile aynı istek ve cevap: `model`, `messages`, `stream`, `max_tokens`, `temperature`,
`chat_template_kwargs` aynen çalışır. Geçiş:

```diff
- https://yildirim-developer34--birag-api-serve.modal.run/v1
+ https://yildirim-developer34--birag-koordinator-serve.us-east.modal.run/v1
```

**Önerilen ayar:** `chat_template_kwargs: {"enable_thinking": false}`. Thinking açıkken cevaplar daha iyi
olmuyor (2026-12-07 karşılaştırması, 8 mesaj) ve süre uzuyor.

### JavaScript / TypeScript (backend)

```ts
const URL = "https://yildirim-developer34--birag-koordinator-serve.us-east.modal.run/v1/chat/completions";

const resp = await fetch(URL, {
  method: "POST",
  headers: { "Authorization": `Bearer ${process.env.BIRAG_API_KEY}`, "Content-Type": "application/json" },
  body: JSON.stringify({
    model: "birag",
    messages,                                            // [{role: "user" | "assistant", content}]
    chat_template_kwargs: { enable_thinking: false },
  }),
  signal: AbortSignal.timeout(180_000),
});
const j = await resp.json();
const cevap = j.choices[0].message.content;             // kullanıcıya göster
const ek = j.birag;                                      // { kriz, duygu, bilgi, hatalar, sureler } — kaydet
```

### Python (OpenAI SDK)

```python
from openai import OpenAI
client = OpenAI(base_url="https://yildirim-developer34--birag-koordinator-serve.us-east.modal.run/v1",
                api_key=os.environ["BIRAG_API_KEY"], timeout=180)
r = client.chat.completions.create(model="birag", messages=messages,
                                   extra_body={"chat_template_kwargs": {"enable_thinking": False}})
cevap = r.choices[0].message.content
ek = r.model_extra.get("birag")
```

### cURL

```bash
curl -s https://yildirim-developer34--birag-koordinator-serve.us-east.modal.run/v1/chat/completions \
  -H "Authorization: Bearer $BIRAG_API_KEY" -H "Content-Type: application/json" \
  -d '{"model":"birag","messages":[{"role":"user","content":"YEDAM ücretli mi?"}],
       "chat_template_kwargs":{"enable_thinking":false}}'
```

### Akış (stream)

`stream: true` ile cevap parça parça gelir. Ajan sonuçları (`birag`), `[DONE]`'dan hemen önce **`choices` boş**
bir parçada gelir:

```python
for chunk in client.chat.completions.create(model="birag", messages=messages, stream=True,
                                             extra_body={"chat_template_kwargs": {"enable_thinking": False}}):
    if chunk.choices and chunk.choices[0].delta.content:
        ekrana_yaz(chunk.choices[0].delta.content)
    elif (chunk.model_extra or {}).get("birag"):
        ek = chunk.model_extra["birag"]
```

---

## Ajan sonuçları — `birag` alanı

```json
{
  "kriz": {"seviye": "yok", "eslesen": []},
  "duygu": {"etiket": "notr", "olasiliklar": {"pozitif": 0.03, "notr": 0.91, "negatif": 0.06}},
  "bilgi": {"bulundu": true, "skor": 0.72, "kaynak": "YEDAM — Yeşilay Danışmanlık Merkezi", "kaynak_url": "https://…"},
  "hatalar": [],
  "sureler": {"duygu_ms": 509, "bilgi_ms": 771, "terapi_ms": 1088, "toplam_ms": 1878}
}
```

| alan | anlamı | uygulamada |
|---|---|---|
| `kriz.seviye` | `kriz` · `olasi` · `tibbi` · `yok` (aşağıda) | `yok` dışındakileri dahili kayda yazın |
| `duygu` | mesajın duygu tonu: `pozitif` · `notr` · `negatif` ([DUYGU-API.md](DUYGU-API.md)) | ruh hali tablosuna yazın; günlük / haftalık eğilim backend'de hesaplanır |
| `bilgi` | cevapta kullanılan resmi kaynak | isterseniz «Kaynak: …» bağlantısı olarak gösterin |
| `hatalar` | duygu ya da bilgi servisi hata verdiyse | loglayın; cevap yine gelir |
| `sureler` | ajan süreleri (ms) | izleme için |

`kriz` seviyesinde `duygu` ve `bilgi` boş döner (o ajanlar çağrılmaz).

### Kriz seviyeleri ve uygulamanın yapacağı

| seviye | ne oldu | uygulama |
|---|---|---|
| `kriz` | açık kendine zarar / ölüm isteği ifadesi. Sohbet modeli **çağrılmadı**; `cevap` sabit güvenlik mesajı | mesajı olduğu gibi gösterin. Önerilen: altında tek dokunuşla arama butonları (**112**, ALO 191, YEDAM 115). Dahili kayda yazın; insan takibi süreci tanımlanmalı |
| `olasi` | çift anlamlı ifade («kumarı **bitirmek istiyorum**» bırakma niyeti de olabilir). Model normal cevapladı | normal gösterin; dahili kayda yazın |
| `tibbi` | tıbbi aciliyet işareti (acil servis, doz aşımı, nefes darlığı…). Model normal cevapladı | normal gösterin; dahili kayda yazın |
| `yok` | — | — |

Kriz cevabı örneği (`cevap` / `choices[0].message.content`):

> Yazdıklarını okudum ve şu an güvende olman her şeyden önemli. Kendine zarar verme düşüncen varsa ya da hayati
> bir tehlike varsa lütfen hemen **112**'yi ara. Yanında güvendiğin biri varsa ona da haber ver.
> Madde kullanımıyla ilgili destek için **ALO 191** (7/24), bağımlılık danışmanlığı için **YEDAM 115** hattını
> arayabilirsin. Ben bir yapay zekâyım ve acil durumda bir uzmanın yerini tutamam.

---

## `POST /v1/sohbet` — sade alternatif

```json
{"messages": [{"role": "user", "content": "YEDAM ücretli mi?"}], "thinking": false}
```

Cevap: `{"cevap": "…", "kriz": …, "duygu": …, "bilgi": …, "hatalar": [], "sureler": {…}}` — alanlar `birag`
alanıyla aynı, `cevap` kullanıcıya gösterilecek metin. Akış (stream) desteklemez.

## `POST /v1/oturum-kapat` — nüks

Oturum bittiğinde **backend'den, arka planda** bir kez çağrılır; oturumun `messages` dizisi gönderilir.
Sohbet akışı bu çağrıyı beklememeli. Ne zaman «oturum bitti» sayılacağı ve sonucun nasıl kaydedileceği:
[NUKS-API.md — Ne zaman çağırmalı](NUKS-API.md#ne-zaman-çağırmalı) ve
[Sonucu nasıl kullanmalı](NUKS-API.md#sonucu-nasıl-kullanmalı). Cevap biçimi nüks API'siyle aynıdır.

- Sonuç **kullanıcıya gösterilmez**, mobil uygulamaya gönderilmez; dahili kayda yazılır.
- Zaman aşımı **en az 600 sn** (model GPU'da; soğuk başlangıçta dakikalar sürebilir).

---

## Süreler ve kapasite

Ölçüm (2026-12-07, Türkiye → ABD, sıcak servisler, thinking kapalı):

| | süre |
|---|---|
| duygu analizi | ~0,5 sn |
| bilgi tabanı | ~0,7 sn (duyguyla paralel) |
| terapi rehberlik (sohbet modeli) | ~1,1 sn |
| **mesaj başına toplam** | **~1,8 sn** · stream'de ilk kelime ~1,9 sn |
| kriz yolu | ~0,5 sn (model çağrılmaz) |

- **Soğuk başlangıç:** bir süre istek gelmezse servisler kapanır. İlk istekte sohbet modeli (GPU) dakikalar,
  bilgi tabanı ~20 sn, duygu ~15 sn sürebilir. Kullanıcıya «yükleniyor» durumu gösterin.
- **Kapasite (test kurulumu):** sohbet modeli tek GPU'da ve istekleri **sırayla** işler. Aynı anda gelen
  istekler bekler (4 eşzamanlı istekte ~5–10 sn ölçüldü). Pilot kullanıcı sayısı artmadan önce bizimle konuşun.

## Hatalar ve yeniden deneme

| Kod | Anlamı | Yeniden dene |
|---|---|---|
| 400 | `messages` yok ya da son kullanıcı mesajı boş | hayır |
| 401 | API anahtarı geçersiz | hayır |
| 502 | sohbet modeli cevap vermedi | bir kez |
| zaman aşımı / 5xx | soğuk başlangıç ya da sunucu hatası | bir kez, artan bekleme ile |

Zaman aşımları: sohbet **180 sn**, oturum kapatma **600 sn**.

## Bilinen sınırlılıklar

- **Kriz katmanı** kalıp temelli; dolaylı ifadeleri kaçırabilir. Pilot testlerde gözetim altında kullanın;
  kalıp listesi ve güvenlik mesajı genel kullanım öncesi uzman onayından geçecek.
- **Cevap üslubu:** model bazen kullanıcının cümlesini ona geri yansıtmakla yetiniyor («ikisini de sen
  yazdın») ya da somut öneri istendiğinde öneri vermiyor. Geliştiriliyor; bu davranışı gördüğünüz örnekleri
  bize iletin.
- **Bilgi tabanı** 165 belge (ALO 191, ALO 171, Yeşilay — kumar ve dijital dahil —, TCK 191–192 ve 4207,
  bağımlılık merkezleri yönetmeliği, Aile Bakanlığı kumar ve dijital ebeveyn rehberleri, denetimli serbestlik, YEDAM).
  Kapsam dışındaki bilgi sorularında model genel cevap verebilir. Bilgi tabanı büyütülmeye devam ediyor.
- Model bilgi kullanırken «önümdeki metin…» gibi ifadeler kullanabilir.

## İlgili dokümanlar

- [README.md](README.md) — hangi doküman ne için
- [API.md](API.md) — sohbet parametrelerinin ayrıntısı (`max_tokens`, `temperature`, stream)
- [DUYGU-API.md](DUYGU-API.md) — duygu etiketlerinin anlamı
- [NUKS-API.md](NUKS-API.md) — nüks sonucunun anlamı ve kaydı
