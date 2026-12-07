# Kamu kurumları ve mevzuat kaynakları (BıRAG Türkçe RAG bilgi tabanı)

Araştırma tarihi: 7 Aralık 2026. Yaklaşık 20 araç çağrısıyla sınırlı bir tarama yapıldı. "Doğrulandı" yalnızca sayfayı WebFetch ile bu oturumda açabildiğim anlamına gelir. Diğer URL'ler arama sonucundan alındı ve **doğrulanmadı** olarak işaretlendi. Tarih bilgisi yalnızca sayfada görünüyorsa verildi. Sağlık Bakanlığı alt sitelerinde "son güncelleme" tarihi yok; footer'da yalnızca "2026" görünüyor.

---

## 1. Sağlık Bakanlığı: hastaya yönelik resmi sayfalar (ALO 191, ALO 171, AMATEM/ÇEMATEM, sigara bırakma poliklinikleri, MHRS)

### Takeaway
En değerli ve doğrudan "chunk"lanabilir kamu kaynağı Sağlık Bakanlığı'nın iki alt sitesi. **alo191.saglik.gov.tr** madde bağımlılığı için yaklaşık 40 kısa HTML SSS/rehber sayfası sunuyor. **alo171.saglik.gov.tr** tütün için yaklaşık 25 sayfa, il il poliklinik ve ilaç dağıtım merkezi sayfaları içeriyor. İki sitede de resmi, il bazında AMATEM/ÇEMATEM adres listesi bulunamadı. ALO 191'in "Tedavi Merkezleri" sayfası yalnızca 81 ilin adlarını düz metin olarak gösteriyor. Ücretsizlik ve gizlilik soruları bu sayfalarda yanıtlanmıyor; bu bir boşluk.

### Cited Findings

**A) ALO 191 sitesi: alo191.saglik.gov.tr (HTML, doğrulandı; footer 2026; kullanım şartı/telif notu yok, yalnız Aydınlatma Metni ve Çerez Politikası var)** — [alo191.saglik.gov.tr](https://alo191.saglik.gov.tr/)
- Proje zaten ALO 191 "nedir / kimlere / nasıl hizmet sunar" sayfalarına sahip. URL'leri teyit edildi:
  - https://alo191.saglik.gov.tr/TR-100479/alo-191-uyusturucu-ile-mucadele-danisma-ve-destek-hatti-nedir.html
  - https://alo191.saglik.gov.tr/TR-50313/alo-191-uyusturucu-ile-mucadele-danisma-ve-destek-hatti-kimlere-hizmet-sunar-.html
  - https://alo191.saglik.gov.tr/TR-50314/alo-191-uyusturucu-ile-mucadele-danisma-ve-destek-hatti-nasil-hizmetler-sunar.html
  - Kaynak: [alo191 ana sayfa menüsü](https://alo191.saglik.gov.tr/)
- **YENİ, alınması önerilen bölümler** (aynı site, SSS/rehber türünde, hepsi kısa HTML) — [alo191.saglik.gov.tr](https://alo191.saglik.gov.tr/):
  - **Bağımlılık (psikoeğitim, 9 sayfa):** Bağımlılık Nedir (`/TR-21183/bagimlilik-nedir.html`), Kronik beyin hastalığı (`/TR-21182/...`), Kimler Bağımlı Olabilir (`/TR-50290/...`), Ne Kadar Madde Kullanılınca Bağımlı Olunur (`/TR-50292/...`), Koruyucu Faktörler (`/TR-50298/...`), Riskli Dönemler (`/TR-50299/...`), Ergenlikte Riskli Faktörler (`/TR-50310/...`), Bağımlılık Biter Mi / Tedavisi Mümkün mü (`/TR-50293/bagimlilik-biter-mi-tedavisi-mumkun-mu.html`), Aşerme (`/TR-50297/aserme-nedir.html`), Madde Yoksunluğu (`/TR-50294/madde-yoksunlugu-nedir.html`). Yanıtladığı sorular: "bağımlı mıyım", "craving nedir", "yoksunluk", "iyileşir miyim".
  - **Nasıl Tedavi Olabilirim? (6 sayfa):** Tedavi Olmak İstiyorum (`/TR-50324/tedavi-olmak-istiyorum-bunun-icin-ne-yapmaliyim-.html`), Tedavi Merkezlerine Nasıl Müracaat Etmeliyim (`/TR-50330/tedavi-merkezlerine-nasil-muracaat-etmeliyim.html`), Acil Durumlarda Nereye Müracaat Etmeliyim (`/TR-50331/acil-durumlarda-nereye-muracaat-etmeliyim.html`), Tedavi Süreci Ne Kadar Sürer (`/TR-50327/tedavi-sureci-ne-kadar-surmektedir.html`), Tedavi Merkezlerindeki Süreç (`/TR-50325/tedavi-merkezlerindeki-tedavi-sureci-nasil-islemektedir.html`), Suboxone Kimlere Reçete Edilir (`/TR-50332/...`). Yanıtladığı sorular: tedaviye nasıl başvurulur, acil durumda ne yapılır, tedavi ne kadar sürer, opioid ikame tedavisi.
  - **Nasıl Destek Olabilirim? (yakınlar için, 7 sayfa):** Tedaviye İkna (`/TR-50321/`), Tedaviye Gelmiyor Nasıl İkna Ederim (`/TR-100029/tedaviye-gelmiyor-nasil-ikna-ederim.html`), Yetişkinle İletişim (`/TR-50320/`), Çocuğunuzla İletişim (`/TR-50319/`), Şüphe (`/TR-50316/`, `/TR-50317/`), Şüphe Durumunda Yapılabilecekler (`/TR-100036/suphe-durumunda-yapilabilecekler.html`). Aile ve yakın kullanıcılar için çok değerli.
  - **SSS** (`/TR-50334/sss.html`), **Sosyal Medyanın Bağımlılığa Etkisi** (`/TR-53773/sosyal-medyanin-bagimligiga-etkisi.html`, dijital bağımlılık), **Afiş Broşür** (`/TR-85835/afis-brosur.html`), **Dökümanlar** (`/TR-96625/dokumanlar.html`), **Mevzuat** (`/TR-24874/mevzuat.html`), **Tedavi ve Danışma Merkezleri** (`/TR-89193/`), **Sağlıklı Hayat Merkezleri** (`/TR-89194/saglikli-hayat-merkezleri.html`).
- "Tedavi Merkezlerine Nasıl Müracaat Etmeliyim?" sayfası çok kısa. İçeriği şu: "Tedavi merkezleri randevulu olarak ya da kişisel başvuru ile hizmet vermektedir." Randevu ALO 191 veya "Alo 182 Merkezi Hastane Randevu Sistemi" üzerinden alınıyor. Sevk gerekliliği, ücret, gizlilik ve SGK konularında bilgi **yok**. — [alo191 TR-50330](https://alo191.saglik.gov.tr/TR-50330/tedavi-merkezlerine-nasil-muracaat-etmeliyim.html)
- "Tedavi Merkezleri" sayfası (`/TR-89276/tedavi-merkezleri.html`) 81 ili düz metin olarak listeliyor. Sayfada merkez adı, adres ya da sayı yok; AMATEM ve ÇEMATEM terimleri de geçmiyor. İl alt sayfaları bu oturumda açılmadı. — [alo191 Tedavi Merkezleri](https://alo191.saglik.gov.tr/TR-89276/tedavi-merkezleri.html)

**B) ALO 171 sitesi: alo171.saglik.gov.tr (HTML, doğrulandı; tarih yok, footer 2026; kullanım şartı yok)** — [alo171.saglik.gov.tr](https://alo171.saglik.gov.tr/)
- Kullanıcının sigarayı bırakma aşamasına göre yapılandırılmış. Doğrudan RAG'e uygun:
  - **Bırakmak İstiyorum** (`/TR-66718/`): Neden Bırakıyorum (`/TR-66719/`), Bırakmalıyım çünkü (`/TR-66720/`), Ne Kadar Bağımlıyım? (`/TR-74780/ne-kadar-bagimliyim-.html`, büyük olasılıkla Fagerström türü bir test), Bırakmaya hazır mıyım? (`/TR-66721/`), Sigara içmenin maliyeti (`/TR-66722/`), Bıraktığım zaman (`/TR-66723/`), Daha önce denedim (`/TR-66747/`), Aşabileceğim durumlar (`/TR-66748/`), O kadar da zor değil (`/TR-66749/`).
  - **Bırakıyorum** (`/TR-66729/`): Bırakınca neler olacak? (`/TR-67088/`), Hangi durumda zorlanabilirim? (`/TR-67089/`), Bir kereden ne olur? (`/TR-67090/`), **Yeniden başladım, şimdi ne olacak?** (`/TR-67091/`; nüks/relapse içeriği, projenin nüks iş akışıyla ilgili).
  - **Bıraktım** (`/TR-66750/`), **Keşke Bıraksa** (yakınlar için, `/TR-66751/`), **Denemekten vazgeçmeyeceğim** (`/TR-67117/`).
  - **Tedavi Merkezleri** (`/TR-93462/`): Sigara Bırakma Poliklinikleri (`/TR-67613/sigara-birakma-poliklinikleri.html`, il alt sayfalarıyla, ör. Adana `/TR-68168/adana.html`), **İlaç Dağıtım Merkezleri** (`/TR-93463/ilac-dagitim-merkezleri.html`).
  - **Sık Sorulan Sorular** (`/TR-67714/sik-sorulan-sorular.html`), **Nasıl destek alabilirim?** (`/TR-66752/`), **Dokümanlar** (`/TR-106213/`). Faydalı Kaynaklar (`/TR-66753/`) İngilizce ve profesyonele yönelik; düşük öncelikli.
  - Kaynak: [alo171 ana sayfa](https://alo171.saglik.gov.tr/)
- Bağlam verisi (haber kaynaklı, resmi sitede doğrulanmadı): ALO 171 7/24 hizmet veriyor. Poliklinikte hizmet alan kişiyi 1 yıl boyunca en az 6 kez arayarak takip ediyor. Randevu ALO 171 veya MHRS üzerinden alınabiliyor. — [Habertürk](https://www.haberturk.com/ankara-haberleri/40517772-alo-171-sigarayi-birakmak-isteyenleri-bir-yil-boyunca-yakindan-takip-ediyor); [Habertürk Van](https://www.haberturk.com/van-haberleri/40500486-vanda-saglikli-hayat-merkezleri-sigarayi-birakmak-isteyenlere-yardim-eli-uzatiyor)
- Poliklinik sayısı kaynaklar arasında çelişiyor. Bakanlık açıklamasına göre Haziran 2025 sonunda 671 poliklinik vardı (2009'da 62). Bir 2026 haberi ise 1.501 diyor. Bunların yanında 81 ilde "Tütün ile Mücadele Timleri", mobil poliklinikler, çevrim içi poliklinik ve 12–18 yaş için adolesan poliklinikleri var. Sayı içeren bir chunk eklenecekse kaynağı ve tarihi metne yazılmalı. — [Haber7](https://www.haber7.com/saglik/haber/3546536-saglik-bakanligi-sigarayi-birakmak-isteyenler-icin-harekete-gecti); [Bursa Hakimiyet](https://www.bursahakimiyet.com.tr/saglik/sigara-birakmada-yeni-donem-timler-ve-mobil-poliklinikler-81-ilde-sahada-1491614); [İnternethaber](https://www.internethaber.com/saglik-bakanligindan-cocuk-ve-ergenlere-ozel-sigara-birakma-poliklinigi-2451161h.htm)

**C) HSGM (hsgm.saglik.gov.tr)**
- Denenen `https://hsgm.saglik.gov.tr/tr/tutun-kontrolu-dairesi-baskanligi.html` adresi **404 döndü**. HSGM tütün sayfalarının güncel URL'si bu oturumda bulunamadı. — (WebFetch 404)
- HSGM Sağlıklı Hayat Merkezi rehberi PDF olarak var (doğrulanmadı; sigara bırakma ve bağımlılık danışmanlığı birimleri hakkında olabilir): https://hsgm.saglik.gov.tr/depo/birimler/toplum-sagligi-hizmetleri-ve-egitim-db/Dokumanlar/shm_rehber.pdf — [arama sonucu](https://hsgm.saglik.gov.tr/depo/birimler/toplum-sagligi-hizmetleri-ve-egitim-db/Dokumanlar/shm_rehber.pdf)
- Ulusal Tütün Kontrol Strateji Belgesi ve Eylem Planı 2024–2028 (Sağlık Bakanlığı). Bulunan kopya EUDA'da, İngilizce: [EUDA PDF](https://www.euda.europa.eu/system/files/documents/2025-11/minister-of-health-turkiye-2024-turkiye-s-national-tobacco-control-strategy-and-action-plan-2024-28.pdf). Türkçe resmi kopya bulunamadı.

**D) AMATEM / ÇEMATEM bağlam verisi (haber kaynaklı)**
- Bakan Memişoğlu'nun Şubat 2026 açıklamasına göre çocuk ve ergen hizmetleri 22 ilde 24 ÇEMATEM'de veriliyor. Daha önceki bir açıklamada toplam 143 AMATEM/ÇEMATEM (64 yatarak, 79 ayaktan) ve 1.582 yatak sayılmış. Kayseri'deki bir açıklama ise 35 AMATEM ve 14 ÇEMATEM diyor. Rakamlar çelişkili. — [Milliyet](https://www.milliyet.com.tr/7544577); [Milliyet Kayseri](https://www.milliyet.com.tr/gundem/saglik-bakani-memisoglu-kayseride-yesilay-rehabilitasyon-merkezinin-acilisinda-konustu-7323246); [BirGün](https://www.birgun.net/haber/bagimlilik-artiyor-bakanlik-izliyor-510543)
- 2024'te 373 bin kişi AMATEM'lere başvurmuş (Bakan açıklaması). — [Karar](https://www.karar.com/saglik-haberleri/memisoglu-2024te-373-bin-bagimli-amatemlere-basvurdu-1939284)
- Güncel il bazında AMATEM adres listesi, milletvekili soru önergesi yanıtlarında (cdn.tbmm.gov.tr) parça parça geçiyor olabilir. Örnek önerge PDF'leri: [D28/Y3](https://cdn.tbmm.gov.tr/KKBSPublicFile/D28/Y3/T7/WebOnergeMetni/987533ee-c6b2-48a9-a470-1ce72e2f9e78.pdf), [D28/Y4](https://cdn.tbmm.gov.tr/KKBSPublicFile/D28/Y4/T7/WebOnergeMetni/6f3f130e-5078-4717-a0df-b2595db665d0.pdf). İçerikleri doğrulanmadı.

### Inferences
- ALO 191 ve ALO 171 siteleri birlikte yaklaşık 60–70 kısa, tek konulu HTML sayfa veriyor. Her sayfa doğal olarak 1–3 chunk'lık ve soru başlıklı bir RAG birimi, bu yüzden ilk alınacak kaynaklar bunlar olmalı. TR-xxxxx kimlikli URL yapısı kararlı görünüyor.
- AMATEM için sohbet botunun "en yakın merkez" sorusuna statik bir listeyle yanıt vermesi riskli. Liste resmi olarak yayımlanmıyor ve sayılar değişiyor. "ALO 191'i arayın / MHRS (ALO 182) üzerinden randevu alın / acilde 112" yönlendirmesi daha güvenli.
- Ücretsizlik ve gizlilik soruları Sağlık Bakanlığı sayfalarında yanıtlanmıyor. Bu konuda dayanak olarak mevzuat (yönetmelik, KVKK, hasta hakları) ya da proje uzman içeriği gerekiyor.

### Gaps
- ALO 191 "Tedavi Merkezleri" il alt sayfalarının merkez adı ve adres içerip içermediği kontrol edilmedi.
- ALO 171 SSS'nin içeriği (ilaç ücretsiz mi, kimler alabilir) okunmadı.
- HSGM tütün dairesinin güncel URL'si bulunamadı (404).
- e-Nabız ve MHRS'nin bağımlılık tedavisine özgü resmi bir sayfası bulunamadı. ALO 191 hızlı bağlantılarında yalnızca genel bir e-Nabız sayfası var (`/TR-15336/e-nabiz.html`).
- Bağımlılık tedavisinin ücretsiz olduğuna ve kayıtların gizli tutulduğuna dair resmi bir Sağlık Bakanlığı ifadesi bulunamadı.

---

## 2. TUBİM ve Emniyet Narkotik raporları (Türkiye Uyuşturucu Raporu)

### Takeaway
Türkiye Uyuşturucu Raporu, EGM Narkotik Suçlarla Mücadele Başkanlığı / TUBİM tarafından yılda bir yayımlanıyor. 2025 sürümü Ekim 2025'te çıktı ve yaklaşık 211 sayfalık bir PDF. Ancak narkotik.pol.tr bu oturumda **HTTP 500** döndü ve PDF doğrulanamadı. Rapor istatistiksel ve kolluk odaklı. Hasta yönelimli değil, bu yüzden RAG'de yalnızca "istatistik" katmanında kullanılmalı.

### Cited Findings
- Bir Hacettepe referans listesinde verilen resmi PDF adresi: `https://www.narkotik.pol.tr/kurumlar/narkotik.pol.tr/Duyurular/2025/10/2025-Uyusturucu-Raporu.pdf`. Fetch denemesi HTTP 500 verdi, **doğrulanmadı**. — [Hacettepe Halk Sağlığı notu](https://halksagligi.hacettepe.edu.tr/duyurular/halkayonelik/uyusturucumucadele2026.pdf)
- Rapor 16 Ekim 2025 civarında EGM Narkotik Suçlarla Mücadele Başkanlığı tarafından yayımlandı. — [Sol Haber](https://haber.sol.org.tr/haber/uyusturucu-batagi-derinlesiyor-sentetik-madde-kullanimi-patladi-402255)
- Rapor 211 sayfa. — [Sözcü](https://www.sozcu.com.tr/turkiye-uyusturucu-raporunda-cocuklar-yok-p286505)
- Raporda ortalama ilk kullanım yaşı 22 olarak veriliyor. Veriler tedavideki hastalardan geldiği için 18 yaş altı bilgi içermiyor (eleştiri). — [Karar](https://www.karar.com/guncel-haberler/turkiye-uyusturucu-raporu-2025te-cocuklar-gormezden-gelindi-baslama-2023686)
- Olay sayısı 2019'da 148.821 iken 2025'te 311.793'e çıktı. 2025'te en çok ele geçirilen madde esrar (40 ton). — [Halk TV](https://halktv.com.tr/turkiye/emniyetin-uyusturucu-raporu-sentetik-yakalamalari-60-katina-cikti-1057621h)
- 2024'te kamu harcaması yaklaşık %49 artarak 10,3 milyar TL'yi aştı. — [Küre Ansiklopedi](https://kureansiklopedi.com/tr/detay/2025-turkiye-uyusturucu-raporu-egilimler-ve-gelism)
- Avrupa Uyuşturucu Raporu'nun (EUDA) **Türkçe** sürümleri var: EDR 2025 ve EDR 2026 özet PDF'i. Türkiye kamu kaynağı değil ama Türkçe ve resmi (AB ajansı). — [EUDA EDR 2025 TR](https://euda.europa.eu/publications/european-drug-report/2025_tr); [EDR 2026 özet TR PDF](https://www.euda.europa.eu/system/files/documents/2026-06/highlights_edr2026_tr_final.pdf)

### Inferences
- Rapor URL'leri yıl/ay deseni izliyor (`/Duyurular/YYYY/MM/YYYY-Uyusturucu-Raporu.pdf`), yani önceki yılların raporları da büyük olasılıkla aynı dizinde. Bu doğrulanmadı.
- Sohbet botu için yararı sınırlı ("Türkiye'de en sık kullanılan madde ne?" gibi sorular). Rapordaki tedavi ve önleme bölümleri ayrı chunk'lanabilir, ama içerik ağırlıkla yakalama istatistiği.
- narkotik.pol.tr otomatik istekleri reddediyor olabilir. İndirme tarayıcıyla elle yapılmalı.

### Gaps
- PDF'in içindekiler tablosu, tedavi/ALO 191 bölümü ve telif notu okunamadı (HTTP 500).
- 2026 Türkiye Uyuşturucu Raporu yayımlandı mı? 2026 Eylül haberleri bir "Emniyet uyuşturucu raporu"ndan söz ediyor ([Aydınlık](https://www.aydinlik.com.tr/haber/emniyetten-uyusturucu-raporu-tehlikenin-boyutlarini-gozler-onune-serildi-551547)), fakat bunun 2026 sürümü olup olmadığı doğrulanmadı.
- narkotik.pol.tr'deki önleme materyalleri (ör. "En İyi Narkotik Polisi Anne" eğitimi) site erişilemediği için listelenemedi.

---

## 3. Adalet Bakanlığı / Denetimli Serbestlik: TCK 191 tedavi ve denetim prosedürü

### Takeaway
dsdb.adalet.gov.tr'den yeni bir resmi sayfa bulunamadı; aramalar ağırlıkla avukat blogları ve akademik makaleler döndürdü. Resmi dayanak olarak **TCK 191 madde metni** (mevzuat.gov.tr) ve projede zaten bulunan iki DSDB SSS sayfası kalıyor.

### Cited Findings
- TCK 191'in özü: kullanmak için bulundurma suçunda kamu davasının açılması 5 yıl ertelenir. Bu süre içinde şüpheli en az 1 yıl denetimli serbestliğe tabi tutulur ve gerekirse tedaviye tabi tutulur. Yükümlülüklere ya da tedaviye aykırı davranmakta ısrar ederse dava açılır. Bu madde TCK 188 ve 190'a uygulanmaz. Bu özet ikincil kaynaklardan alındı; asıl metin mevzuat.gov.tr'den alınmalı. — [DergiPark makalesi](https://dergipark.org.tr/download/article-file/229306); [TBMM önerge PDF](https://cdn.tbmm.gov.tr/KKBSPublicFile/D28/Y3/T2/WebOnergeMetni/ab4aafdd-794a-424f-a63d-e7e418cb25fa.pdf)
- Bir TBMM önergesine göre uzmanlar madde kullanımına bağlı yaklaşık 800 bin denetimli serbestlik dosyası olduğunu söylüyor. — [TBMM önerge PDF](https://cdn.tbmm.gov.tr/KKBSPublicFile/D28/Y3/T2/WebOnergeMetni/ab4aafdd-794a-424f-a63d-e7e418cb25fa.pdf)
- TCK 191'de çok sayıda değişiklik yapıldığı için güncel metin her zaman mevzuat.gov.tr'den kontrol edilmeli. — [Kadim Hukuk (ikincil)](https://kadimhukuk.com.tr/makale/uyusturucu-kullanma-bulundurma-sucu-cezasi/?khap_format=markdown)

### Inferences
- Sohbet botu hukuki sonuç sorularında yalnızca TCK 191 metnini ve DSDB SSS'lerini kaynak göstermeli. Avukat bloglarından kaçınmalı ve "hukuki danışmanlık değildir" uyarısı vermeli.

### Gaps
- dsdb.adalet.gov.tr'de TCK 191'e özgü "tedavi ve denetim tedbiri" sayfası ya da broşürü var mı, doğrulanmadı (site fetch edilmedi; arama sonucu da yoktu).
- Denetimli Serbestlik Hizmetleri Yönetmeliği'nin madde bağımlılığına ilişkin hükümlerinin URL'si alınmadı.

---

## 4. Diğer bakanlıklar ve kurumlar (Aile, MEB, Diyanet, SBB, TBMM, Eylem Planları, dijital, kumar)

### Takeaway
En değerli ek kaynaklar şunlar: (1) **2024–2028 Ulusal Strateji Belgeleri ve Eylem Planları**, uyuşturucu, tütün ve davranışsal bağımlılık (kumar/dijital) için ayrı belgeler. (2) **Aile ve Sosyal Hizmetler Bakanlığı**'nın dijital ebeveynlik ve kumar bağımlılığı aile rehberi PDF'leri. (3) MEB veli rehberi. Milli Piyango İdaresi'nin resmi bir "sorumlu oyun / yardım" sayfası **bulunamadı**. TBMM'de 2024–2026 döneminde bitmiş, uyuşturucuya özgü bir araştırma komisyonu raporu bulunamadı.

### Cited Findings

**Ulusal Strateji ve Eylem Planları (PDF; politika belgesi; istatistik + politika katmanı)**
- 2024–2028 Uyuşturucu ile Mücadele Ulusal Strateji Belgesi ve Eylem Planı. Bulunan kopya Sakarya Üniversitesi BAMER'de; resmi .gov.tr kopyası bulunamadı. — [BAMER PDF](https://bamer.sakarya.edu.tr/sites/bamer.sakarya.edu.tr/file/2024-2028_Uyusturucu_Ile_Mucadele_Ulusal_Strateji_Belgesi_ve_Eylem_Plani.pdf); EUDA kaydı: [EUDA library](https://www.euda.europa.eu/drugs-library/ministry-health-t%C3%BCrkiye-2024-t%C3%BCrkiye%E2%80%99s-national-strategy-and-action-plan-combatting-drugs-2024-28_en)
- 2024–2028 **Davranışsal Bağımlılıklar** ile Mücadele Ulusal Strateji Belgesi ve Eylem Planı. 2019–2023 sürümünü güncelliyor; kumar ve teknoloji bağımlılığı için tek resmi politika belgesi. — [BAMER PDF](https://bamer.sakarya.edu.tr/sites/bamer.sakarya.edu.tr/file/2024-2028_Davranissal_Bagimliliklar_Ile_Mucadele_Ulusal_Strateji_Belgesi_ve_Eylem_Plani.pdf); tablo: [BAMER tablo PDF](https://bamer.sakarya.edu.tr/sites/bamer.sakarya.edu.tr/file/Davranissal_Bagimlilik_Eylem_Plani_Tam_Tablo.docx.pdf)
- Önceki plan: Uyuşturucuyla Mücadele Eylem Planı 2018–2023, Sağlık Bakanlığı "havanikoru" sitesinde. Tarihli, arşiv değeri var. — [havanikoru PDF](https://havanikoru.saglik.gov.tr/depo/Dokumanlar/Uyusturucuyla_Mucadele_EP_2018-2023.pdf)
- Bağımlılıkla Mücadele Yüksek Kurulu'na Cumhurbaşkanı Yardımcısı başkanlık ediyor. Toplantı haberi saglik.gov.tr'de. — [saglik.gov.tr TR-105806](https://www.saglik.gov.tr/TR-105806/saglik-bakani-prof-dr-kemal-memisoglu-bagimlilikla-mucadele-yuksek-kurulu-toplantisina-katildi.html)
- SBB "Bağımlılıkla Mücadele ÇG Raporu" (01082025): URL teyit edildi (arama sonucu) — [SBB PDF](https://www.sbb.gov.tr/wp-content/uploads/2025/08/Bagimlikla-Mucadele-CG-Raporu_01082025.pdf)

**Aile ve Sosyal Hizmetler Bakanlığı (dijital ve kumar; ebeveyn/aile yönelimli)**
- "Dijital Ebeveyn Rehberi" sayfası ve duyurusu — [aile.gov.tr/chgm dijital-ebeveyn-rehberi](https://aile.gov.tr/chgm/sayfalar/dijital-ebeveyn-rehberi/); [duyuru](https://aile.gov.tr/chgm/duyurular/dijital-ebeveyn-rehberi-yayimlandi/)
- "Çocukların Dijital Risklerden Korunmasında Ebeveyn Rehberi" ve siber zorbalık rehberi. Aile'yi Koruma ve Güçlendirme Eylem Planı'nın dijital bağımlılıkla mücadele başlığı altında hazırlandı; PDF bağlantıları haber sayfasında. — [aile.gov.tr Ankara haberi](https://aile.gov.tr/ankara/haberler/cocuklari-dijital-risklerden-korumak-icin-iki-yeni-rehber-yayimlandi/)
- "Çocukları Dijital Tehlikelerden Koruma Rehberi" — [aile.gov.tr haber](https://www.aile.gov.tr/haberler/aileler-icin-cocuklari-dijital-tehlikelerden-koruma-rehberi/)
- "Çocuklar Güvende" web sitesi ve mobil uygulama (ebeveyn denetimi, teknoloji bağımlılığıyla başa çıkma) — [aile.gov.tr btgmd](https://aile.gov.tr/btgmd/e-hizmetler-yeni/cocuklar-guvende-web-sitesi/)
- **"Kumar Bağımlılığı ve Aile Rehberi"** PDF (aile.tr alan adında). Kumar için bulunan nadir kamu kaynaklı, aile yönelimli içerik; doğrulanmadı. — [aile.tr PDF](https://www.aile.tr/media/281221/kumar-bagimliligi-ve-aile-rehberi-17-2.pdf)
- Aile Bakanlığı ile Yeşilay arasında bağımlılıkla mücadele protokolü var — [aile.gov.tr haber](https://aile.gov.tr/athgm/haberler/aile-ve-sosyal-hizmetler-bakanligi-ile-yesilaydan-bagimlilikla-mucadele-protokolu/); il bazında "Bağımlılıkla Mücadele" duyuru sayfası örneği — [aile.gov.tr Balıkesir](https://www.aile.gov.tr/balikesir/duyurular/bagimlilikla-mucadele/)

**MEB**
- "Yaş gruplarına göre veli rehberi" PDF (Veli Vizyon). Dijital kullanım ve ebeveynlik içeriği olabilir; doğrulanmadı. — [velivizyon.meb.gov.tr PDF](https://velivizyon.meb.gov.tr/media/koagxvh4/yaş-gruplarına-goere-veli-rehberi.pdf)
- MEB bağımlılıkla mücadele eğitimlerinden 6 milyonu aşkın kişinin yararlandığını duyurdu (haber; materyalin kendisi değil). — [meb.gov.tr haber](https://www.meb.gov.tr/bagimlilikla-mucadele-egitimlerinden-6-milyonu-askin-kisi-faydalandi/haber/37875/tr?rand=45308)

**Diyanet**
- "Bağımlılıkla Mücadele Hizmetleri Yönergesi" PDF (Diyanet Hukuk Müşavirliği). Kurum içi bir yönerge, kullanıcıya yönelik değil. Diyanet'in danışma ve irşat faaliyetini tanımlıyor olabilir. — [diyanet.gov.tr PDF](https://hukukmusavirligi.diyanet.gov.tr/Documents/Bağımlılıkla%20Mücadele%20Hizmetleri%20Yönergesi.pdf)

**TBMM**
- TBMM Suça Sürüklenen Çocukları Araştırma Komisyonu raporu 800 sayfayı aşıyor (Haziran 2026). Rapora göre suça sürüklenen 12–17 yaş çocukların %47,3'ü alkol, %52,9'u uyuşturucu veya uyarıcı kullanmış. İstatistik katmanına uygun. — [Takvim](https://www.takvim.com.tr/guncel/2026/06/04/tbmm-raporundan-carpici-tablo-suca-suruklenen-cocuklarda-bagimlilik-alarmi)
- 2008 ve 2018'de uyuşturucu/bağımlılık Meclis araştırması komisyonları kuruldu. 2018 komisyonunun tam adı "Uyuşturucu Madde Bağımlılığı ve Yeni Bağımlılık Türlerinin Araştırılarak…". Tarihli, arşiv değeri var. — [TBMM Genel Kurul konuşması](https://tbmm.gov.tr/milletvekili/UyeGenelKurulKonusmalariDetay?eid=137562)
- CHP'nin uyuşturucu araştırma önerisi AKP ve MHP oylarıyla reddedildi. — [BirGün](https://www.birgun.net/haber/chp-nin-uyusturucuyla-mucadele-onerisi-akp-ve-mhp-oylariyla-reddedildi-689837)
- Bağımlılıkla mücadele kanun teklifi (Yüksek Kurul, il koordinasyon kurulları, gizlilik hükümleri). Önerge PDF'i var; yasalaşıp yasalaşmadığı doğrulanmadı. — [TBMM PDF](https://cdn.tbmm.gov.tr/KKBSPublicFile/D28/Y4/T2/WebOnergeMetni/3da75235-b426-452b-b8e3-de0c3b1a9e54.pdf)

**Kumar: Milli Piyango İdaresi / Spor Toto**
- Milli Piyango İdaresi'nin resmi sorumlu oyun veya yardım sayfası bulunamadı. Haberlerde MPİ yasa dışı bahis sitelerinin kapatılmasıyla öne çıkıyor (2024'te 84.585 site). — [haberler.com](https://www.haberler.com/ekonomi/milli-piyango-dan-yasa-disi-bahisle-mucadelede-iki-19883867-haberi/); [Milliyet](https://www.milliyet.com.tr/7594573)

**BTK / Güvenli İnternet**
- guvenlinet.org.tr'den sonuç dönmedi. BTK Güvenli İnternet Merkezi içeriği doğrulanamadı. — (arama sonucu yok)

### Inferences
- Davranışsal Bağımlılıklar Eylem Planı, kumar ve dijital bağımlılık için Türkiye'deki tek kapsamlı resmi metin gibi görünüyor. Kullanıcıya yönelik olmasa da "devlet ne yapıyor / hangi hizmetler var" türü sorular için yararlı.
- Kumar konusunda kullanıcıya yönelik kamu içeriği çok zayıf. RAG'de bu boşluk Yeşilay (YEDAM) gibi sivil kaynaklar ve uzman içeriğiyle kapatılmalı; bu çalışmanın kapsamı dışında.
- Eylem planlarının resmi .gov.tr kopyaları bulunamadı; üniversite yansıları kullanılırsa kaynak etiketinde "Sağlık Bakanlığı (yansı: SAÜ BAMER)" yazılmalı.

### Gaps
- Gençlik ve Spor Bakanlığı'nın bağımlılık önleme materyali bulunamadı (araştırılmadı; zaman sınırı).
- Cumhurbaşkanlığı İletişim Başkanlığı'nın bağımlılık programları ve kampanyaları araştırılmadı.
- BTK Güvenli İnternet (guvenlinet.org.tr) ve ihbarweb içeriği doğrulanmadı.
- MPİ ve Spor Toto'da sorumlu oyun içeriği bulunamadı. Varsa bile bu oturumda erişilemedi.
- Aile Bakanlığı PDF'lerinin sayfa sayısı ve tarihi kontrol edilmedi.

---

## 5. Mevzuat: kullanıcı için yararlı metinler ve fazla hukuki olanlar

### Takeaway
Sohbet botu için yararlı olanlar: **TCK 191** (5237 sayılı TCK; kullanma, tedavi ve denetimli serbestlik), **4207 sayılı Kanun**un kullanıcıyı ilgilendiren maddeleri (kapalı alan yasağı, para cezası, satış yaşı) ve **Bağımlılık tedavi merkezleri yönetmeliği**nin gizlilik ve başvuru hükümleri (varsa). Lisans, ruhsat ve denetim düzenlemeleri (ADRM yönetmeliği ruhsat hükümleri, personel sertifikasyon tebliği, 4250, 2313) fazla teknik; düşük öncelikli.

### Cited Findings
- **Bağımlılık Danışma, Arındırma ve Rehabilitasyon Merkezleri Hakkında Yönetmelik**, 10 Mart 2019 tarih ve 30710 sayılı Resmî Gazete (ikincil kaynak). Ağırlıkla kuruluş ve ruhsat hükümleri içeriyor. — [Lexpera](https://www.lexpera.com.tr/mevzuat/yonetmelikler/bagimlilik-danisma-arindirma-ve-rehabilitasyon-merkezleri-hakkinda-yonetmelik); [hukukcularevi](https://hukukcularevi.com/bagimlilik-tedavi-ve-rehabilitasyon-merkezleri-ruhsat-personel-ve-denetim/)
- Madde bağımlılığı tedavi merkezleri yönetmeliği 16/2/2004 tarih ve 25375 sayılı RG'ye atıfla anılıyor (personel sertifikasyon tebliğinde). Bu tarih doğrulanmadı. — [Lexpera tebliğ](https://www.lexpera.com.tr/mevzuat/tebligler/madde-bagimliligi-merkezlerinde-gorev-yapacak-personelin-egitimine-ve-sertifikalandirilmasina-dair)
- **Tütün Bağımlılığı Tedavi ve Eğitim Birimleri Hakkında Yönetmelik** var (sigara bırakma polikliniklerinin hukuki dayanağı). — [Lexpera](https://www.lexpera.com.tr/mevzuat/yonetmelikler/tutun-bagimliligi-tedavi-ve-egitim-birimleri-hakkinda-yonetmelik-1)
- Yüksek Güvenlikli Adli Psikiyatri Merkezleri Hakkında Yönetmelik, 23 Ocak 2026 RG. Adli psikiyatri konusu, bağımlılık sohbet botu için kenar konu. — [Resmî Gazete 23.01.2026](https://www.resmigazete.gov.tr/eskiler/2026/01/20260123-2.htm)
- mevzuat.gov.tr'deki metinlerde "Kanunlar Fihristi'nden aranan sürüm eski olabilir; güncel metin için…" uyarısı var. RAG için konsolide güncel metin alınmalı. — [mevzuat.gov.tr FSEK sayfası](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=5846&MevzuatTur=1&MevzuatTertip=3)
- mevzuat.gov.tr URL deseni: `https://www.mevzuat.gov.tr/mevzuat?MevzuatNo={no}&MevzuatTur=1&MevzuatTertip={3|5}`. FSEK (5846, tertip 3) bu desenle açıldı. Diğer numaralar desene göre tahmin edildi ve **doğrulanmadı**:
  - 5237 TCK (Madde 191): `MevzuatNo=5237&MevzuatTur=1&MevzuatTertip=5`
  - 4207 Tütün Ürünlerinin Zararlarının Önlenmesi ve Kontrolü Hakkında Kanun: `MevzuatNo=4207&MevzuatTur=1&MevzuatTertip=5`
  - 4250 İspirto ve İspirtolu İçkiler İnhisarı Kanunu: `MevzuatNo=4250&MevzuatTur=1&MevzuatTertip=3`
  - 2313 Uyuşturucu Maddelerin Murakabesi Hakkında Kanun: `MevzuatNo=2313&MevzuatTur=1&MevzuatTertip=5`
  - Kaynak (desen): [mevzuat.gov.tr FSEK](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=5846&MevzuatTur=1&MevzuatTertip=3)
- ALO 191 sitesinde kendi "Mevzuat" sayfası var; Bakanlığın kendi seçtiği mevzuat listesi burada olabilir. — [alo191 /TR-24874/mevzuat.html](https://alo191.saglik.gov.tr/TR-24874/mevzuat.html)

### Inferences (kullanılabilirlik sınıflaması)
- **Yüksek:** TCK 191 (kısa ve doğrudan "ne olur" sorusunu yanıtlıyor). 4207'nin yasak ve ceza maddeleri. DSDB SSS (projede var).
- **Orta:** Tütün Bağımlılığı Tedavi ve Eğitim Birimleri Yönetmeliği (poliklinik nedir, kimler hizmet verir). Bağımlılık tedavi merkezleri yönetmeliğinin hasta haklarıyla ilgili maddeleri.
- **Düşük (fazla hukuki):** 2313 (madde kontrol listeleri), 4250 ve alkol piyasası mevzuatı (TAPDK; satış ve ruhsat), personel sertifikasyon tebliği, ADRM ruhsat hükümleri, 7258 sayılı şans oyunları/bahis kanunu (içerik incelenmedi).
- Mevzuat chunk'larında madde numarası ve "yürürlük tarihi / son kontrol tarihi" metadata olarak tutulmalı.

### Gaps
- 4207, 5237, 2313 ve 4250 URL'leri fetch ile doğrulanmadı (yalnızca desen).
- Yasa dışı bahis ve kumarla ilgili 7258 sayılı Kanun ve TCK 228 (kumar oynanması için yer ve imkân sağlama) araştırılmadı.
- Tedavi merkezleri yönetmeliğinde gizlilik maddesi olup olmadığı doğrulanmadı.
- Bağımlılık kanun teklifinin yasalaşma durumu bilinmiyor.

---

## 6. Yeniden kullanım durumu: FSEK (5846) Madde 31 ve kamu web içeriği

### Takeaway
FSEK m.31, resmen yayımlanan veya ilan olunan kanun, CB kararnamesi, yönetmelik, tebliğ, genelge ve **kazai kararların** serbestçe çoğaltılmasına, yayılmasına ve işlenmesine açıkça izin veriyor. Mevzuat ve mahkeme kararları RAG'de serbestçe kullanılabilir. Ancak **bakanlık web içeriği, broşürler ve raporlar m.31 kapsamında değil**. Bunlar için açık lisans bulunamadı; mevzuat.gov.tr bile footer'da "Tüm Hakları Saklıdır" diyor.

### Cited Findings
- FSEK Madde 31 (başlık "Mevzuat ve içtihatlar"): "Resmen yayımlanan veya ilan olunan kanun, Cumhurbaşkanlığı kararnamesi, yönetmelik, tebliğ, genelge ve kazai kararların" çoğaltılması, yayılması, işlenmesi ve başka yollarla kullanılması serbesttir (madde girişi alıntı, devamı özetlendi). — [mevzuat.gov.tr FSEK iframe](https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatTur=1&MevzuatNo=5846&MevzuatTertip=3)
- FSEK Madde 32 ("Nutuklar"): TBMM'de, resmi meclislerde, mahkemelerde ve umumi toplantılarda söylenen sözler, kamuyu haberdar etmek amacıyla çoğaltılabilir ve yayılabilir. Başka amaçlarla çoğaltma için sahibinin izni gerekir. — [mevzuat.gov.tr FSEK iframe](https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatTur=1&MevzuatNo=5846&MevzuatTertip=3)
- m.31 istisnasının her "normatif" yayına otomatik uygulanmadığı tartışmalı. Bir AYM başvurusunda TSE standartlarının bu kapsama girmediği ileri sürülmüş (taraf iddiası, mahkeme kararı değil). — [AYM norm denetimi dilekçesi](https://normkararlarbilgibankasi.anayasa.gov.tr/Dosyalar/Kararlar/DilekceWord/2014-135-nrmd.docx)
- mevzuat.gov.tr footer'ı: "Tüm Hakları Saklıdır". Site, "Gizlilik, Kullanım ve Telif Hakları" bildirimine atıf yapıyor (bildirimin metni okunmadı). — [mevzuat.gov.tr](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=5846&MevzuatTur=1&MevzuatTertip=3)
- alo191.saglik.gov.tr ve alo171.saglik.gov.tr'de açık kullanım şartı veya telif notu görünmüyor; yalnızca KVKK Aydınlatma Metni ve Çerez Politikası var. — [alo191](https://alo191.saglik.gov.tr/); [alo171](https://alo171.saglik.gov.tr/)

### Inferences
- **Mevzuat ve kararlar (m.31):** Serbest. RAG'e tam metin olarak alınabilir. Kaynak gösterilmesi yasal zorunluluk değil ama güvenilirlik için önerilir. Not: m.31 resmi metni korur; Lexpera gibi ticari veri tabanlarının derlemesi ve ek açıklamaları ayrı korunabilir. Bu yüzden metin mevzuat.gov.tr ve resmigazete.gov.tr'den alınmalı.
- **Bakanlık web sayfaları, broşürler, raporlar:** m.31'deki kategorilere girmiyor (kanun, yönetmelik, tebliğ, genelge, karar değiller). Açık bir lisans yoksa telif koruması varsayılmalı. Yine de kurum içi, ticari olmayan, kaynak gösterilen ve kullanıcıyı resmi hizmete yönlendiren bir RAG kullanımında pratik risk düşük görünüyor. Bu bir hukuki görüş değil. Yayına çıkmadan önce kurumlara (Sağlık Bakanlığı HSGM/Bilgi Edinme) yazılı izin talebi ya da hukuk görüşü önerilir.
- Pratik öneri: RAG chunk'larında içeriği birebir kopyalamak yerine yeniden ifade edilmiş özet ile kaynak URL'si birlikte tutulmalı. Kullanıcıya her zaman resmi sayfa bağlantısı gösterilmeli.

### Gaps
- mevzuat.gov.tr "Gizlilik, Kullanım ve Telif Hakları" bildiriminin metni okunmadı.
- saglik.gov.tr ana sitesinin kullanım şartları ve "içerik kaynak gösterilerek kullanılabilir" türünde bir ifade içerip içermediği kontrol edilmedi.
- Türkiye'de kamu verisi için genel bir açık lisans (ör. Açık Veri Portalı lisansı) olup olmadığı araştırılmadı.
- m.31'in tam metni (değişiklik tarihi dahil) yalnızca kısmen alıntılanabildi; madde girişi alıntılandı, devamı özetlendi.
