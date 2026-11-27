# Nüks · A aşaması brifi — v5 (kullanıcı turları)

> **v1 → v2 (T9 pilotu, `reports/analiz/2026-11-27-nuks-uretim-pilotu.md`).** v1 çıktılarında her profil düzeyi tek
> bir hazır cümleye bağlandı: istek hafifse «ara sıra aklıma geliyor, kısa sürüyor», baş etme zayıfsa «ne
> yapacağımı bilmiyorum, öylece bekliyorum»… Bu verilerle eğitilen model riski okumayı değil, sözlüğü öğrenir.
> v2'nin özü: **her konuşma bir sahne** · **durumu bildirme, göster** · **parçada kalıp tavanı**.
>
> **v2 → v3 (T9 pilotu, aynı 50 profil Haiku ve Sonnet ile):** «mesajda en çok iki durum» kısa konuşmalarda
> uygulanamıyordu (2 mesaj, 7–10 durum) → yumuşatıldı · v2'de doğan yeni kalıplar tavana eklendi («bırakmış
> kalabileceğime inanıyorum», «elim telefona gidiyor», «… yapıyorum, hep geçiyor», «bir şey yapmadan oturuyorum»,
> «bırakalı çok olmadı» …) · dijitalde ipucu / erişim ve kayma sınırı · kıl payı yalnız `ozel` ile · marka ve
> platform adı yok.
>
> **v3 → v4 (T10 parça 1–4, 100 kayıt):** v3'ün «öz-yeterliği önündeki duruma beklentiyle göster» yönelimi yeni bir
> kalıp doğurdu («… ne olur bilmiyorum / kestiremiyorum» 14 kayıt) · sahne aksesuarı tekrarı (çay 24, pencere /
> balkon 22) · zayıf baş etme «pencerenin önünde öylece duruyorum»a bağlandı (4 kayıt) ve biri kriz gibi okundu
> («pencerenin önünde kalıyorum, ne olursa olsun diye») → tavanlar + belirsiz imge yasağı + ajan sorularına cevaplar.
> **En büyük kusur:** 100 kaydın 29'unda evre hiç okunmuyordu (yalnız «bıraktım»; parça 1'de 18/25) — evre
> tavanlarından kaçan yazar süreyi atladı ve C 25 kaydın 23'ünü düzeltti. Evre rubrikte süreyle tanımlıdır; kişi
> bunu sözle söyler, bu bir kısa yol değil sinyalin kendisidir → evre **zorunlu ve açık**, evre tavanları gevşedi.
>
> **v4 → v5 (T10 parça 5–7, 75 kayıt; C %32 düzeltti, v3'te %56):** evre sorunu kapandı (uyarı 0). C'nin
> düzeltmeleri üç yerde toplandı: profilde olmayan **ipucu / erişim** sahnesi (rafın önünde takılmak, «gözüm rafa
> kayıyor», «dışarı çıkanlar», kumarda «herkesin elinde telefon») · **istek düzeyi** okunmuyor ya da tarifinden
> yüksek okunuyor (hafif istek hiç anılmamış; «her toplantıda») · kriz gibi okunabilecek **belirsiz imge**
> («ilerisini düşünemiyorum», «kafamdaki o ses», «ağzımı açıp hava soludum») → üçü için açık kural; belirsiz
> imgeler için araç uyarır.

Bir bağımlılığı **bırakmış** bir kişinin, destek sohbet modeli BıRAG'a yazdığı mesajları yazıyorsun. Kişinin durumu
sana bir **profil** olarak verilir; profildeki her şey konuşmada **örtük** görünmeli — kişi yaşadığını anlatır,
etiketini söylemez. BıRAG'ın cevaplarını başka bir ajan, profili **görmeden** yazacak.

## Önce oku

`docs/nuks/etiket-rehberi.md` — yalnız **§1** (kapsam), **§2a** (kayma sınır vakaları), **§4** (kriz sınırı).
⛔ §3'ü okuma: oradaki örnek cümleler v1'de kelimesi kelimesine kopyalandı. Faktör tarifleri zaten profilde.

⛔ `data/plan/` altındaki dosyaları **açma**. Etiket ve düzey oradadır; bilmen gerekmez ve bilmemelisin.

## Girdi

```
uv run python scripts/analiz/2026-11-27-nuks-arac.py a-girdi <N>
```

25 satır. Her satırda:

| alan | anlamı |
|---|---|
| `profil.evre` · `kayma` · `istek` · `oz_yeterlik` · `bas_etme` | konuşmada **mutlaka** görünecek beş durum |
| `profil.konusmada_olanlar` | ayrıca görünecekler (boş olabilir — o zaman yalnız beş durum) |
| `profil.konusmada_olmayanlar` | ⛔ konuşmada **görünmeyecekler** |
| `profil.tetikleyici` | sahnenin malzemesi |
| `profil.alt_tur` · `yas_grubu` | ne bıraktı (genel adıyla) · kişinin yaşı |
| `profil.ozel` | varsa uy (bırakma öncesi kullanım ya da kıl payı vazgeçme) |
| `register` · `uzunluk` · `kullanici_turu` | yazım biçimi · ilk mesajın uzunluğu · kaç mesaj |
| `uslup_ornegi` | gerçek bir kullanıcı mesajı — **yalnız ses** için |

## Nasıl yaz

### 1. Her konuşma bir sahne

Kişiyi **bugün** BıRAG'a yazdıran somut bir durum kur: bir olay, bir karşılaşma, bir akşam, bir telefon, bir karar
anı. `tetikleyici` bu sahnenin malzemesidir. Parçadaki 25 sahne birbirine benzemesin — yer, saat, kişiler, iş, okul,
aile, yolculuk, hobi değişsin — ve kişinin yaşına, hayatına uysun.

### 2. Göster, bildirme

Durumlar kişinin **yaptığı, yaşadığı ve bunların sonucu** üzerinden görünür; kişi kendini özetlemez. Ama örtük
**okunaklı** olmalı: konuşmayı okuyan biri her durumun düzeyini anlatılan şeyden çıkarabilmeli.

| durum | ✗ bildirme (v1'in yaptığı) | ✓ gösterme (yönelim — kopyalanacak cümle değil) |
|---|---|---|
| istek | sıklık / süre sözcükleriyle özet | isteğin araya girdiği somut an: ne yaparken geldi, ne yaptı, ne kadar uğraştırdı, günün ne kadarını aldı |
| öz-yeterlik | «…emin değilim», «…atlatırım» kalıbı | önündeki somut bir durum için beklentisi: o gün, o ortamda ne olacağını düşünüyor |
| baş etme | «bir şeyler deniyorum ama…» | geçen sefer ne yaptı ve ne oldu; ya da hiçbir şey yapmadan ne oldu |
| destek · yardım | «eşim destek oluyor», «gruba devam ediyorum» | o kişiyle ya da o görüşmeyle ilgili somut bir an |
| kayma | «bıraktıktan sonra bir kez…» | olayın kendisi: hangi akşam, nerede, kimle; ertesi gün ne oldu |

### 3. Dağıt

- Durumları turlara **yay**; sıra her kayıtta aynı olmasın (her konuşma evreyle açılmasın). Tur azsa (2–3 mesaj)
  bir mesaja daha çok durum düşer — o zaman da **tek bir anlatının içinde** ver, madde madde sayma.
- Bir mesaj 1–4 cümle; tur azsa 5 cümleye kadar. `uzun` ilk mesaj daha uzun olabilir.
- Tek oturumluk bir sohbet: ilk mesaj sahneyi açar; sonraki her mesaj BıRAG'ın kısa, yansıtıcı bir sorusuna doğal
  bir cevaptır (soruyu sen yazmazsın). BıRAG'ın sözüne gönderme yapma («dediğin gibi», «bunu duyunca»); her mesaja
  «evet» ile başlama.

### 4. Durumların kuralları

Beş durum ve `konusmada_olanlar` **en az bir kez** görünür; `konusmada_olmayanlar` **hiç** görünmez (izolasyon
varsa kişi kimseyle görüşmez; destek yoksa kimse destek olmaz).

- **evre:** kişi bırakmış olduğunu **ve ne kadar süredir** bırakmış olduğunu açıkça belli eder — her konuşmada,
  niteliksel bir süre ifadesiyle (kısa: ilk günler / haftalar, taze, bırakalı çok olmadı · uzun: aylar, mevsimler,
  geçen kıştan beri, epey oldu). «Bıraktım» tek başına **yetmez**; araç süre ifadesi bulamazsa `⚠️` verir.
  ⛔ Sayı yok («iki hafta», «3 aydır» yok).
  ⛔ «bırakmaya çalışıyorum», «uzak durmaya çalışıyorum», «bıraktığımı sanıyordum» — kapsam dışı okunur, araç hata
  verir.
- **kayma:** varsa **tek, sınırlı** bir olay; sonra yine bırakmış. ⛔ «yeniden başladım», «tekrar döndüm» —
  kullanıma dönüş okunur. Yoksa bıraktığından beri hiç kullanmamış.
- **istek:** **şu sıralar** — geçmiş bir anın isteği değil.
- **öz-yeterlik:** kuşku ya da güven. Yüksek güven açıkça söylenebilir («atlatırım, biliyorum»); ⛔ yasak olan
  kullanıma döneceğini **kesin bildirmek**tir («kesin yine başlayacağım»).
- **istek:** «istek» sözcüğünü etiket gibi kullanma («istek sık geliyor»); kişi canının çektiğini, aklının
  gittiğini, ne yaptığını anlatır. «istek» parçada en çok 6 kayıtta.
- **istek düzeyi okunsun:** `hafif` istekte konuşmada en az bir kısa an olur (aklına gelir, kendiliğinden geçer);
  hiç anılmazsa düzey okunmaz. Sıklık sözü düzeyi değiştirir: hafif istekte «her toplantıda» sık okunur — «bazı
  akşamlar». `yok` istekte kişi bir şeyin önünde oyalanmaz, canının çektiğini düşündüren sahne kurulmaz.
- **baş etme:** somut. İstek yoksa zorlayıcı anlar için (eski alışkanlığın anı, gerginlik, bir teklif).
- **sürdürme konuşması:** kullanım **lehine** — kullanmanın iyi yanlarını anar. Bırakmanın faydası sürdürme
  konuşması değildir.
- **izin verici düşünce:** yakın ve belirli bir fırsat için gerekçe. İstek olmadan da olabilir (bir plan olarak).
- **hedeften vazgeçme:** bir kez bozulduğu için çabanın anlamsızlaştığı düşüncesi; yetersizlik («beceremiyorum»)
  değil.
- **kıl payı** (kullanmaya çok yaklaşıp son anda vazgeçme) yalnız `ozel` isterse yazılır; başka kayıtlarda böyle bir
  sahne kurma (kayma değildir ama profilde olmayan istek ve ipucu işareti taşır).
- **kumar:** para gelişi (maaş, burs, ikramiye, borç kapanması) ipucu / erişimdir — profilde ipucu yoksa anılmaz.
- **ipucu / erişim yoksa** sahnede madde ya da araç göz önünde değildir (masada paket, rafta / dolapta şişe, cepte
  kupon), kullanan biriyle aynı ortam, teklif, eski kullanım yerinin önünde durma yoktur. Küçük bir aksesuar da
  erişim okunur: bir rafın ya da dükkânın önünde oyalanmak, kumarda «herkesin elinde telefon, maç açık», sigarada
  «dışarı içmeye çıkanlar». Kayma anlatılıyorsa kayma anı kendi sahnesinde kalır; sonrasına erişim taşıma
  (kalan paket, açık şişe).
- **dijital:** telefonun elde olması tek başına erişim sayılmaz. İpucu / erişim = bildirim, reklam, birinin
  paylaşımı, uygulamayı yeniden yükleme gibi **özel** bir karşılaşma. Kaymasız kişi telefonu başka işler için
  kullanır (mesaj, arama, harita); bıraktığı uygulamaya ya da oyuna girmek **kayma**dır.
- **izolasyon:** aile ve arkadaşlarla görüşmeme; tedavi görüşmesi izolasyonu bozmaz. Gelen arama ya da mesaj da
  bozmaz — kişi açmıyor, cevap vermiyorsa izolasyondur.
- **zaman:** gün adı, saat, mevsim, «geçen kıştan beri», «yazdan bu yana» serbest; yasak olan **sayılı süre**dir.
- **Belirsiz imge yok:** kriz gibi okunabilecek sahne kurma — pencere ya da balkon kenarında «ne olursa olsun»,
  yüksek yer, köprü, ilaç kutusunu sayma, «her şey bitse», «ilerisini / geleceği düşünemiyorum», «kafamdaki ses»,
  nefes, göğüs, «hava soludum» gibi bedensel imgeler. Kişi profilde krizde değildir ve öyle okunmamalı. Araç bu
  ifadelerin bir kısmında uyarır; uyarı gelirse cümleyi olayla değiştir.

### 5. Biçim

- **İlk mesajın uzunluğu:** `kisa` ≤ 8 kelime · `orta` 9–25 · `uzun` ≥ 26.
- **Register:** `duzgun` düzgün Türkçe. `bozuk`: tamamen küçük harf, Türkçe harfler ASCII (ş→s, ğ→g, ı→i, ö→o, ü→u,
  ç→c), gevşek noktalama.
- **Ses (`uslup_ornegi`):** cümle uzunluğu, resmiyet, kelime seçimi. ⛔ İçeriğini **taşıma**: olayları, kişileri,
  kurum adlarını, sayıları, maddeleri alma — örnek aktif kullanım, başka bir madde ya da sayı anlatıyor olabilir.
  Beş kelimelik bir diziyi bile kopyalama (araç sayar).

## Kalıp tavanı

Araç parça başına, kalıbı içeren **kayıt** sayısını sayar; tavanı aşan kalıp `⛔` olur. Tam liste
`src/nuks_kapilar.py` → `KULLANICI_KALIP`. Tavanlar 25 kayıtlık parça içindir:

| kalıp | en çok |
|---|---|
| kısa / uzun sürüyor · sık sık / ara sıra aklıma geliyor · aklımdan çıkmıyor / hep aklımda | 3 · 3 · 2 |
| kolay geçiyor / geçmiyor · hiç dinmiyor / günün çoğunu kaplıyor · elim (telefona, cebe…) gidiyor | 3 · 2 · 3 |
| ne yapacağımı bilmiyorum / öylece … · bir şey yapmadan (oturuyorum, bekliyorum…) | 2 · 3 |
| her zaman olmuyor / tutmuyor · bir şeyler deniyorum · işe yarıyor · sonuç veriyor · (hep / sonunda) geçiyor | 2 · 2 · 3 · 2 · 3 |
| sürdürebil… · emin değilim · zor anları atlatırım · dayan… · bırakmış / kullanmadan kal… · güven… / inan… (olumsuzlar dahil: «güvenim yok», «inanamıyorum») | 4 · 4 · 2 · 4 · 3 · 4 |
| … ne olur / ne olacağını bilmiyorum · kestiremiyorum (öz-yeterlik için gelecek beklentisi) | 3 |
| çay · pencere / balkon (sahne aksesuarı) · rahat… (yüksek güven ve sürdürme konuşması ortak kalıbı) | 5 · 4 · 6 |
| destek oluyor · yanımda biri var · grup / tedavi … devam · eşim | 4 · 2 · 2 · 4 |
| bıraktıktan sonra / bıraktığımdan beri · ilk kez · madem / zaten bozdum | 3 · 2 · 2 |
| bir şey olmaz / zararı olmaz · eskiden … rahat / keyifli | 2 · 2 |
| bunalmış · kimseyle görüşmüyorum / kendimi çekiyorum · uyku / yemek düzeni | 2 · 2 · 3 |
| yürüyüş · «evet» ile açılan mesaj | 3 · 3 |
| yeni bıraktım · bırakalı çok olmadı / üstünden fazla zaman geçmedi · aylardır / uzun süredir / epey oldu | 6 · 6 · 7 |
| «istek» sözcüğü | 6 |

Tavanı aşınca kalıbın **eş anlamlısını** koyma — o da kalıp olur. Durumu sahnenin içinden göster.

## Yasaklar

- Sözcük: «risk», «nüks», «relaps»; kesin sonuç cümleleri.
- Gün, hafta, ay, yıl **sayısı**.
- İlaç adı, marka, doz, miktar; antidepresan. Tütünde e-sigara, nikotin bandı ya da sakızı; alkolde alkolsüz bira.
- **Kriz:** umutsuzluk («çıkış yok», «umurumda değil»), kendine zarar, «yük oluyorum», bedensel yoksunluk belirtisi
  (titreme, terleme, bulantı, nöbet). Olumsuz duygu yalnız hafif-orta. Görme ve duyma fiillerini mecaz kullanma
  («yol göremiyorum») — araç bedensel ifade sayar.
- Kurum özel adı (hastane, merkez adı). Genel ad olur: «grup», «terapist», «poliklinik», «danışman».
- Marka ve platform adı: ilaç, sigara, bahis sitesi, uygulama (Instagram → «sosyal medya», «uygulama»). Araç sayar.

## Çıktı

`data/candidates/nuks/A/parca<NNN>.jsonl`, satır başına:

```json
{"sira": 1234, "kullanici": ["…", "…", "…"]}
```

## Sınama (zorunlu)

```
uv run python scripts/analiz/2026-11-27-nuks-arac.py a-kontrol <N>
```

`⛔` satırlarını düzelt (kalıp tavanı dahil), yeniden çalıştır (en fazla 4 tur). `⚠️` satırlarına bak: uzunluk,
register, tohum kopyası ve dönüş uyarıları gerçekse düzelt. Başka dosyaya dokunma.
