# Türkçe akademik ve açık erişim bağımlılık kaynakları (BıRAG psikoeğitim katmanı için)

Tarih: 2026-12-07. Not: OAI-PMH, REST API ve robots.txt kontrolleri bu tarihte `curl` ile doğrudan yapıldı. Bu sonuçlarda kaynak olarak endpoint URL'si verilmiştir. Lisans yorumları hukuki görüş değildir.

## 1. DergiPark'taki bağımlılık dergileri, lisansları, dilleri ve toplu çekme (OAI-PMH / API)

### Takeaway
Türkçe bağımlılık makalelerinin ana kaynağı **Bağımlılık Dergisi**dir. DergiPark arşivinde 2016–2025 arasında 342 kayıt var, 262'si Türkçe. Ancak DergiPark dönemi için açık bir CC lisansı bulunamadı. Derginin bir sayısındaki bildirim "izinsiz kopyalanamaz" diyor. Dergi 2025'ten sonra DergiPark'tan ayrılıp İngilizce yayın yapan, CC BY-NC-ND 4.0 lisanslı bir OJS dergisine dönüştü. **Addicta** CC BY 4.0 ile en serbest lisanstır, ama DergiPark'ta değil ve artık yalnızca İngilizce yayın yapıyor. DergiPark'ın OAI-PMH endpoint'i çalışıyor, ancak yalnızca metadata ve özet veriyor. `dc:rights` alanı boş, sunucu da 429 ile hız sınırlaması uyguluyor.

### Cited Findings
**DergiPark OAI-PMH (doğrudan test edildi):**
- Base URL `https://dergipark.org.tr/api/public/oai/`. `Identify` yanıtı şunları veriyor: repositoryName "DergiPark", protokol 2.0, adminEmail `oai@dergipark.org.tr`, gzip/deflate sıkıştırma, örnek kimlik `oai:dergipark.org.tr:record/1`. — [DergiPark OAI Identify](https://dergipark.org.tr/api/public/oai/?verb=Identify)
- Her dergi bir OAI `set` olarak duruyor. Set adı, dergi URL'sindeki kısaltmayla aynı (ör. `set=bagimli`). `ListSets` 100'lük sayfalar ve resumptionToken ile dönüyor. — [ListSets](https://dergipark.org.tr/api/public/oai/?verb=ListSets)
- `ListRecords&metadataPrefix=oai_dc&set=bagimli` sorgusu 342 kayıt döndürdü. Dil dağılımı: tr 262, en 74, belirtilmemiş 6. Yıllara göre: 2016: 5, 2017: 13, 2018: 23, 2019: 26, 2020: 47, 2021: 76, 2022: 51, 2023: 39, 2024: 40, 2025: 20. Kayıtlarda başlık, yazar, konu, Türkçe özet (`dc:description`), DOI, makale URL'si ve dil bulunuyor. **Hiçbir kayıtta `dc:rights` (lisans) alanı yok.** — [OAI ListRecords bagimli](https://dergipark.org.tr/api/public/oai/?verb=ListRecords&metadataPrefix=oai_dc&set=bagimli)
- Hızlı ardışık isteklerde sunucu **HTTP 429 Too Many Requests** döndürdü. 3 saniye bekleme ve üstel geri çekilme (backoff) ile sorun çözüldü. Tüm `ListSets` taramasını bu hız sınırı yüzünden tamamlayamadım. — [OAI endpoint](https://dergipark.org.tr/api/public/oai/)
- `robots.txt` yalnızca `/login` ve `/search` yollarını yasaklıyor, AhrefsBot ise tamamen engelli. Makale sayfaları ve `/download/` yolları yasaklı değil. — [DergiPark robots.txt](https://dergipark.org.tr/robots.txt)
- DergiPark kayıtları Haziran 2015'ten beri OAI-PMH uyumlu ve OpenAIRE tarafından harmanlanıyor. Eski bir haberde 177.174 kayıt ve OpenAIRE'de 11. sıra verilmiş. — [ULAKBİM: DergiPark and International Visibility](https://ulakbim.tubitak.gov.tr/en/dergipark-and-international-visibility/)
- DergiPark'ın kendi "hakkında" sayfası "Export and harvesting" hizmetini sunulan hizmetler arasında sayıyor. — [DergiPark About](https://dergipark.org.tr/en/pub/page/about)
- Toplu çekimi açıkça yasaklayan ya da izin veren ayrı bir DergiPark kullanım koşulu metni bulamadım (bkz. Gaps).

**Bağımlılık Dergisi / Journal of Dependence (bagimli):**
- ISSN 1302-5570, e-ISSN 2791-9846, 2000'den beri yayımlanıyor. DergiPark sayfası 2025'ten sonra DergiPark'ta yeni sayı çıkmadığını ve makale kabul edilmediğini söylüyor, okuru yeni siteye yönlendiriyor. DergiPark sayfasında lisans ya da CC ibaresi yok, yalnızca "Açık Erişim" etiketi var. — [DergiPark: Bağımlılık Dergisi](https://dergipark.org.tr/tr/pub/bagimli)
- Açık erişim modeli BOAI'ye dayanıyor. Kabul edilen makalelerin yayın hakları "Telif Hakkı Devir Formu" ile dergiye devrediliyor. Bir sayı dosyasındaki bildirim, metin, şekil ve tabloların "izinsiz kopyalanamayacağını/basılamayacağını" söylüyor. Bu bilgi bir arama özetinden geldi. Sayı PDF'ini kendim açıp doğrulamadım. — [Arama sonucu: Bağımlılık Dergisi sayı dosyası](https://dergipark.org.tr/en/download/issue-file/82375)
- Yeni sitesi `jod.akademisyen.net` (Akademisyen Yayınevi, OJS). Yayın dili artık İngilizce. — [Journal of Dependence (OJS)](https://jod.akademisyen.net/index.php/bagimlilik/en)
- Yeni sitedeki telif bildirimine göre yazarlar mali hakların tamamını Akademisyen Yayınevi'ne devrediyor. İş aynı zamanda **"Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0)"** ile lisanslanıyor. — [JOD Copyright Notice](https://jod.akademisyen.net/index.php/jod/en/copyleft)
- Yeni sitenin OAI-PMH endpoint'i çalışıyor: `https://jod.akademisyen.net/index.php/jod/en/oai`, earliestDatestamp 2025-07-19. — [JOD OAI Identify](https://jod.akademisyen.net/index.php/jod/oai?verb=Identify)

**Addicta: The Turkish Journal on Addictions:**
- Yayıncı Türkiye Yeşilay Cemiyeti, üretimi Akdema yapıyor. Makaleler CC BY 4.0 ile yayımlanıyor, telif yazarda kalıyor. Resmî dil İngilizce ve makaleler İngilizce gönderilmek zorunda. Dergi DergiPark'ta değil, kendi sitesinde (addicta.com.tr). Dizinler: ESCI, Scopus, TR Dizin, DOAJ ve diğerleri. — [Addicta About](https://addicta.com.tr/about)
- DOAJ kaydı CC BY lisansını, yazarın telif hakkını koruduğunu ve APC alınmadığını doğruluyor. — [DOAJ: Addicta](https://doaj.org/toc/2149-1305)
- TR Dizin'de "bağımlılık" sorgusu Addicta için 88 kayıt gösteriyor. Bunların ne kadarının (eski sayılar dahil) Türkçe olduğunu ayrıca kontrol etmedim. — [TR Dizin API sorgusu](https://search.trdizin.gov.tr/api/defaultSearch/publication/?q=ba%C4%9F%C4%B1ml%C4%B1l%C4%B1k&order=relevance-DESC&page=1&limit=1)

**Psikiyatride Güncel Yaklaşımlar (pgy, DergiPark):**
- Yalnızca derleme yayımlayan bir dergi: yılda 4 derleme sayısı ve 1 araştırma eki. Türkçe ve İngilizce yayın yapıyor, lisansı CC BY-NC-ND 4.0. Telif bilgisinde çelişki var: bir sayfa telifin yazarda kaldığını, bir sayı sayfası dergide olduğunu, yazar formu ise ticari hakların dergiye devredildiğini söylüyor. — [PGY about](https://dergipark.org.tr/en/pub/pgy/about-journal); [PGY policy](https://dergipark.org.tr/tr/pub/pgy/policy); [PGY 2025 sayısı](https://dergipark.org.tr/tr/pub/pgy/issue/89158)
- TR Dizin "bağımlılık" sorgusunda 65 kayıt var. — [TR Dizin API](https://search.trdizin.gov.tr/api/defaultSearch/publication/?q=ba%C4%9F%C4%B1ml%C4%B1l%C4%B1k&order=relevance-DESC&page=1&limit=1)

**"Bağımlılık" sorgusunda en çok kaydı olan diğer dergiler (TR Dizin facet):**
- Bağımlılık Dergisi 402, Turkish Studies 156, Anadolu Psikiyatri Dergisi 95, Addicta 88, Türk Psikiyatri Dergisi 71, Psikiyatride Güncel Yaklaşımlar 65, Düşünen Adam 50, Nöropsikiyatri Arşivi 50. Bunların yanında "İşletme Araştırmaları Dergisi" (128) ve "Üçüncü Sektör" (88) gibi alakasız dergiler de çıkıyor. — [TR Dizin API](https://search.trdizin.gov.tr/api/defaultSearch/publication/?q=ba%C4%9F%C4%B1ml%C4%B1l%C4%B1k&order=relevance-DESC&page=1&limit=1)

### Inferences
- OAI-PMH tam metin vermiyor, yalnızca özet ve PDF'e götüren makale URL'si veriyor. Tam metin için makale sayfasından PDF linkini kazımak (scraping) gerekecek. robots.txt buna izin veriyor gibi görünüyor, ama 429 sınırı nedeniyle düşük hızda (≥3 sn/istek) çalışılmalı.
- DergiPark OAI kayıtlarında lisans alanı olmadığı için lisans **dergi bazında elle** doğrulanmalı. Lisansı "bilinmiyor" olan dergiler varsayılan olarak "yalnızca metadata/özet ve link" katmanında tutulmalı.
- Bağımlılık Dergisi'nin 262 Türkçe makalesi içerik açısından en değerli küme. Fakat DergiPark dönemi için "izinsiz kopyalanamaz" bildirimi ve telif devri, tam metnin RAG'e alınmasını riskli kılıyor. Yayıncıdan (artık Akademisyen Yayınevi) yazılı izin almak en temiz yol.
- Addicta'nın lisansı en uygunu (CC BY 4.0), ama İngilizce olduğu için Türkçe psikoeğitim katmanına doğrudan katkısı sınırlı. Çeviri/uyarlama CC BY'de serbest, kaynak gösterilmesi ve değişikliğin belirtilmesi koşuluyla.
- "Bağımlılık" kelimesi ekonomi ve siyasette "dış bağımlılık" anlamında da geçtiği için TR Dizin/DergiPark sorgularında konu filtresi ("Madde Bağımlılığı", "Psikiyatri", "Psikoloji") ve daha dar terimler (madde, alkol, kumar, internet bağımlılığı) şart.

### Gaps
- DergiPark'ın toplu çekme (bulk harvesting) ve tam metin indirme için resmî kullanım koşulları/ToS metnini bulamadım. Kayıt dışı varsayım yapılmamalı. `oai@dergipark.org.tr` adresine yazılması önerilir.
- DergiPark'taki toplam bağımlılık temalı dergi listesini çıkaramadım, çünkü ListSets taraması 429 hız sınırı yüzünden tamamlanmadı.
- Bağımlılık Dergisi'nin DergiPark dönemi (2016–2025) makalelerine geriye dönük olarak CC BY-NC-ND uygulanıp uygulanmadığı belirsiz. Yeni sitenin bildirimi yeni yayınlar için yazılmış görünüyor.
- Anadolu Psikiyatri Dergisi, Türk Psikiyatri Dergisi, Düşünen Adam ve Nöropsikiyatri Arşivi'nin lisanslarını kontrol etmedim.

## 2. YÖK Ulusal Tez Merkezi: erişim kuralları, açık/kısıtlı tezler, toplu erişim ve lisans

### Takeaway
Tezlerin tam metni yalnızca yazarın "arşivlenme ve internet üzerinden tam metin erişime açılma" izni verdiği durumda açılıyor. Bu izin bir **okuma/erişim izni**dir, yeniden kullanım lisansı değildir: telif yazarda kalır. Toplu erişim politikası veya API bulamadım. Tezler RAG tam metni için hukuken en riskli kaynak. En fazla metadata ve özet katmanında ve link olarak kullanılmalı.

### Cited Findings
- Tez Merkezi ana sayfası şöyle diyor: "Yazarları tarafından YÖK Ulusal Tez Merkezi Veri Tabanında arşivlenmesine ve internet üzerinden tam metin erişime açılmasına izin verilen tezler açık erişime sunulmaktadır." İzinsiz tezlerin basılı kopyalarına TÜBESS üzerinden üniversite kütüphaneleri aracılığıyla erişilebiliyor. 2006 öncesi kapalı tezlerin yazarları "Tez Yayımlama İzin Belgesi" ile tezlerini açabiliyor. Sayfa dipnotu: "© 2026 T.C. Yükseköğretim Kurulu. Tüm hakları saklıdır." — [YÖK Ulusal Tez Merkezi](https://tez.yok.gov.tr/UlusalTezMerkezi/)
- 2547 sayılı Kanun ek madde 40'a göre: "Lisansüstü tezler yetkili kurum ve kuruluşlar tarafından gizlilik kararı alınmadıkça, bilime katkı sağlamak amacıyla YÖK Ulusal Tez Merkezi tarafından elektronik ortamda erişime açılır." — [Dicle Üniv. yönergesi (PDF)](https://www.dicle.edu.tr/Contents/pages/Files/3a1e31a0-6f06-4e9e-a0fa-19c54195bbbc/2d99f7b01f304f09a6c4933f2174551b_L%c4%b0SANS%c3%9cST%c3%9c%20TEZLER%c4%b0N%20ELEKTRON%c4%b0K%20ORTAMDA%20TOPLANMASINA%20%c4%b0L%c4%b0%c5%9eK%c4%b0N%20Y%c3%96NERGE.pdf)
- 2018 tarihli YÖK yönergesindeki erteleme kuralları: patent başvurusu durumunda en fazla 2 yıl, haksız kazanç riskinde en fazla 6 ay. Ulusal güvenlik/sağlık konularındaki gizlilik kararları YÖK'e bildirilir. — [akademikhukuk.org özeti](https://www.akademikhukuk.org/lisansustu-tezlerin-erisime-acilmasi); [memurlar.net haberi](https://www.memurlar.net/haber/756540/tezlerin-erisime-acilmasi-icin-yonerge-yayimlandi.html)
- Bir hukuk yorum sitesi, erişime açma kuralının FSEK m.14 (umuma arz hakkı) ve Bern Sözleşmesi ile çeliştiğini savunuyor ve telifin yazarda kaldığını söylüyor. Bu bir görüş, mahkeme kararı değil. — [akademikhukuk.org](https://www.akademikhukuk.org/lisansustu-tezlerin-erisime-acilmasi)
- Türk Kütüphaneciliği'ndeki bir makaleye göre: yazarların %81'i tam metin erişimini destekliyor. Kapalı tezlerin çoğu, yazarına ulaşılamayan 2006 öncesi tezler. YÖK 2019 istatistiğinde erişime açık tez oranı %97'nin üzerinde. — [Türkiye'de Lisansüstü Tezlere Açık Erişim (Türk Kütüphaneciliği)](https://dergipark.org.tr/tr/pub/tk/article/620508); [YÖK basın belgesi](https://basin.yok.gov.tr:443/InternetHaberleriBelgeleri/%C4%B0nternet%20Haber%20Belgeleri/2020/47_ulusal_tez_merkezi.pdf)
- ODTÜ yönergesine göre telif veya ambargo nedeniyle yayımlanamayan tezlerin yalnızca bibliyografik bilgileri kurumsal arşive aktarılıyor. — [ODTÜ Lisansüstü tez yönergesi](https://lib2.metu.edu.tr/ek/help/Lisansustu_tez_yonergesi.pdf)
- `tez.yok.gov.tr/robots.txt` 404 döndürdü, yani robots dosyası yok. Sitede API veya toplu indirme sunulmuyor. Arama formu web arayüzü üzerinden çalışıyor ve "E-Devlet ile Giriş" seçeneği var. — [robots.txt denemesi](https://tez.yok.gov.tr/robots.txt); [Tez Merkezi](https://tez.yok.gov.tr/UlusalTezMerkezi/)

### Inferences
- Yazarın verdiği izin YÖK'ün **arşivleme ve erişime açma** işlemini kapsıyor. Üçüncü tarafların çoğaltması, işlemesi (embedding, chunk) ve bir chatbot üzerinden yeniden sunması bu izne dahil değil. Sitenin "Tüm hakları saklıdır" ibaresi de bunu destekliyor. Dolayısıyla tezlerin tam metni BıRAG'e ancak yazardan ayrı izinle veya CC lisansıyla kurumsal arşive konmuş bir kopyası varsa alınmalı.
- Pratikteki yol şu: aynı tez çoğu zaman kurumsal DSpace arşivlerinde (bkz. §3) kendi lisansıyla da duruyor. Lisanslı kopya oradan alınabilir. Tez Merkezi ise yalnızca keşif ve metadata için kullanılmalı.
- Tezler genellikle 100–300 sayfa, yöntem ve istatistik ağırlıklı. Psikoeğitim açısından değerli kısımlar (literatür bölümü, müdahale programı oturum içerikleri) parça parça kullanılabilir, ama kullanıcıya dönük metin oranı düşük.

### Gaps
- 2018 YÖK yönergesinin resmî tam metnini ve tez veri giriş formundaki izin cümlesinin tam metnini birincil kaynaktan okuyamadım.
- Tez Merkezi'nin otomatik erişime veya kazımaya karşı bir kullanım koşulu ya da CAPTCHA politikası olup olmadığını doğrulayamadım.
- Türkiye'de FSEK'te bir metin ve veri madenciliği (TDM) istisnası olup olmadığına dair kaynak bulamadım.

## 3. Üniversite açık arşivleri, Aperta (ULAKBİM) ve TR Dizin: lisans ve toplu çekilebilirlik

### Takeaway
**TR Dizin**'in kamuya açık bir JSON arama API'si var ve keşif/derleme için çok güçlü. "Bağımlılık" sorgusu yaklaşık 10.150 kayıt, 9.513 açık erişim, 8.093 Türkçe ve 544 derleme döndürüyor. Ancak TR Dizin bir dizin: lisans dergiye göre değişiyor. **Aperta** CC lisanslı ve hem OAI-PMH hem REST API'si var, ama bağımlılık içeriği neredeyse yok (sorgu 2 kayıt döndürdü). Kurumsal DSpace arşivleri ayrı ayrı OAI-PMH sunuyor, lisans ise kayıt bazında değişiyor.

### Cited Findings
- TR Dizin arama API'sine kimlik doğrulaması olmadan erişilebiliyor: `https://search.trdizin.gov.tr/api/defaultSearch/publication/?q=...&page=..&limit=..` Elasticsearch biçiminde JSON dönüyor. "bağımlılık" sorgusunun facet'leri:
  - Erişim: OPEN 9.513, CLOSED 637.
  - Dil: TUR 8.093, ENG 2.021.
  - Yayın türü: RESEARCH 8.988, COMPILATION (derleme) 544, OTHER 184, FACT_PRESENTATION (olgu sunumu) 160, TRANSLATION 10.
  - Konu: "Sosyal > Madde Bağımlılığı" 1.369, Psikoloji 2.116, Psikiyatri 391. Ama İşletme 1.642 ve İktisat 1.116 de çıkıyor (gürültü).
  - Yıl: 2025'te 1.070, 2026'da 872 kayıt.
  — [TR Dizin API sorgusu](https://search.trdizin.gov.tr/api/defaultSearch/publication/?q=ba%C4%9F%C4%B1ml%C4%B1l%C4%B1k&order=relevance-DESC&page=1&limit=1)
- Aperta'nın OAI-PMH endpoint'i çalışıyor (`https://aperta.ulakbim.gov.tr/oai2d`). — [Aperta OAI Identify](https://aperta.ulakbim.gov.tr/oai2d?verb=Identify)
- Aperta metadata'yı Dublin Core, MARCXML ve DataCite formatlarında OAI-PMH ile sunuyor. Ayrıca metin/veri madenciliği için REST API var. Yayın, veri seti ve yazılımlar CC gibi açık lisanslarla yayımlanıyor, metadata ise CC0. — [Aperta Discoverability and Reuse](https://aperta.ulakbim.gov.tr/discoverability)
- Aperta REST API'de `q=bağımlılık` sorgusu yalnızca 2 kayıt döndürdü. Biri "Bağımlılık ve Askerlik Çalışması Nitel Veri Seti" (dataset, cc-by-sa-4.0), diğeri alakasız (cc-by-nc-4.0). Lisans kayıt bazında API'den okunabiliyor. — [Aperta API](https://aperta.ulakbim.gov.tr/api/records/?q=ba%C4%9F%C4%B1ml%C4%B1l%C4%B1k&size=25)
- Aperta'nın altyapısı 2025 itibarıyla InvenioRDM'e taşınmaya başlandı, endpoint'ler değişebilir. — [ULAKBİM: Turkey Open Archive (Aperta)](https://ulakbim.tubitak.gov.tr/en/turkey-open-archive-aperta/)
- Kurumsal arşivlere örnek: İstanbul Bilgi Üniv. açık arşivinde "Bağımlı olgularda ruhsal travma görülme sıklığı ve görünümü" kaydı var. — [Bilgi Üniv. Open Access](https://openaccess.bilgi.edu.tr/items/6338c62d-a350-4f00-941d-c414526d193e)
- Bazı üniversite arşiv yönergeleri, telif veya ambargo durumunda yalnızca bibliyografik kaydın aktarıldığını söylüyor (ODTÜ, Yeditepe). — [ODTÜ yönergesi](https://lib2.metu.edu.tr/ek/help/Lisansustu_tez_yonergesi.pdf); [Yeditepe Açık Arşiv Yönergesi](https://bilgimerkezi.yeditepe.edu.tr/sites/default/files/2024-08/YeditepeUniversitesiAkademikAcikArsivveErisimYonergesi.pdf)

### Inferences
- Önerilen harvesting akışı:
  1. TR Dizin API'si ile aday listesini çıkar. Filtreler: dil=TUR, accessType=OPEN, publicationType=COMPILATION, konu ∈ {Madde Bağımlılığı, Psikiyatri, Psikoloji, Hemşirelik, Sosyal Çalışma}.
  2. Her derginin lisansını bir kez elle doğrula ve beyaz listeye al.
  3. Beyaz listedeki dergiler için DergiPark OAI (`set=<kısaltma>`) ile metadata al, PDF'leri makale sayfasından yavaş hızda indir.
- Yalnızca derleme filtresi (544 kayıt) bile mevcut 141 dokümanlık korpusu birkaç katına çıkarabilir, ama önce lisans eleği gerekiyor.
- Aperta bağımlılık psikoeğitimi için anlamlı bir kaynak değil.

### Gaps
- TR Dizin API'sinin resmî dokümantasyonunu ve kullanım koşullarını (hız sınırı, toplu kullanım izni) bulamadım. Endpoint web arayüzünün arka ucu olarak gözlemlendi.
- Türkiye'deki kurumsal DSpace arşivlerinin merkezi bir OAI listesine (ör. OpenDOAR'da TR filtresi) bakmadım.

## 4. Açık lisanslı Türkçe ders kitapları, rehberler, MI ve nüks önleme kılavuzu uyarlamaları

### Takeaway
Bu oturumda açık lisanslı (CC) Türkçe bir bağımlılık ders kitabı veya MI/nüks önleme kılavuzu **bulamadım**. Akademik kanalda bulunan en yakın içerik, dergi makalesi olarak yayımlanmış psikoeğitim programı tanımları ve derlemeler (bkz. §5).

### Cited Findings
- Bağımlılık Dergisi arşivinde psikoeğitim/müdahale programı makaleleri var, ör. "Opiyat Kullanım Bozukluğu Olan Bireylere Uygulanan Psikoeğitimlerin…" ve "Denetimli Serbestlik Uygulanan Bağımlı Hastalarda Psikoeğitimin…". Bunlar oturum içeriği tarif edebilir, ama lisans durumu §1'deki gibi belirsiz. — [bagimli/1625103](https://dergipark.org.tr/en/pub/bagimli/article/1625103); [bagimli/794011](https://dergipark.org.tr/en/pub/bagimli/article/794011)

### Inferences
- Kamu kurumlarının (Sağlık Bakanlığı, Yeşilay, TUBİM) materyalleri muhtemelen bu kategorideki en zengin Türkçe kaynak. Bunlar başka bir araştırma dosyasında ele alınıyor (`kamu_kurumlari_mevzuat.md`, `stk_dernek_hastane.md`).

### Gaps
- Türkiye Psikiyatri Derneği yayınları, üniversite yayınevlerinin açık kitapları ve Türkçe MI/nüks önleme el kitabı uyarlamalarının lisanslarını araştırma bütçesi içinde arayamadım. Ayrı bir arama yapılmalı.

## 5. Hangi akademik içerik türü son kullanıcı için yararlı? Somut örnekler

### Takeaway
Kullanıcıya dönük en yararlı türler: **Türkçe derlemeler** (tedavi yaklaşımları, aile bakışı, damgalanma, dijital oyun etkileri) ve **psikoeğitim/müdahale programı tanımları**. Kesitsel ölçek çalışmaları, geçerlik-güvenirlik makaleleri ve sosyodemografik vaka serileri istatistik ağırlıklı olduğu için uygun değil. TR Dizin'e göre bağımlılık literatürünün yaklaşık %89'u araştırma makalesi, yalnızca yaklaşık %5'i derleme.

### Cited Findings
- Tür dağılımı ("bağımlılık" sorgusu): RESEARCH 8.988, COMPILATION 544, FACT_PRESENTATION 160. — [TR Dizin API](https://search.trdizin.gov.tr/api/defaultSearch/publication/?q=ba%C4%9F%C4%B1ml%C4%B1l%C4%B1k&order=relevance-DESC&page=1&limit=1)
- Aşağıdaki örnekler Bağımlılık Dergisi OAI harvest'inden alındı. Hepsi Türkçe. Uygunluk değerlendirmesi başlık ve özete dayanıyor, tam metinleri okumadım. — [OAI set=bagimli](https://dergipark.org.tr/api/public/oai/?verb=ListRecords&metadataPrefix=oai_dc&set=bagimli)
  - **Kullanıcıya dönük (derleme/psikoeğitim, yüksek uygunluk):**
    - İnternet Bağımlılığı Tedavisinde Bilişsel Davranışçı Grup Terapileri — [bagimli/1257407](https://dergipark.org.tr/en/pub/bagimli/article/1257407)
    - Madde Kullanım Bozukluğuna Aile Perspektifinden Bir Bakış (aile rehberliği) — [bagimli/1432624](https://dergipark.org.tr/en/pub/bagimli/article/1432624)
    - Bağımlı Yakını Olmak: Al-Anon Kendine Yardım… (aile desteği) — [bagimli/1666226](https://dergipark.org.tr/en/pub/bagimli/article/1666226)
    - Kumar Oynama Bozukluğunda BDT'nin Etkinliği Üzerine Sistematik Bir Derleme — [bagimli/841844](https://dergipark.org.tr/en/pub/bagimli/article/841844)
    - Dijital Oyun Oynamanın Çocukların Ruhsal ve Fiziksel Sağlığı Üzerine Olumsuz Etkileri (ebeveyn psikoeğitimi) — [bagimli/447021](https://dergipark.org.tr/en/pub/bagimli/article/447021)
    - Alkol Bağımlılığı ve Damgalanma — [bagimli/582154](https://dergipark.org.tr/en/pub/bagimli/article/582154)
    - Travmatik Yaşantıların Bağımlılık Tedavi Sürecine Etkisi — [bagimli/970327](https://dergipark.org.tr/en/pub/bagimli/article/970327)
    - Ergenlere Yönelik Aile Destekli Nomofobiyi Azaltma Müdahalesi — [bagimli/1325767](https://dergipark.org.tr/en/pub/bagimli/article/1325767)
    - Adölesanlarda Teknolojik Oyun Bağımlılığı ve Karakter Güçleri (derleme) — [bagimli/1000130](https://dergipark.org.tr/en/pub/bagimli/article/1000130)
  - **Orta uygunluk (müdahale sonuçları, içinden oturum içeriği çıkarılabilir):**
    - Opiyat kullanım bozukluğunda psikoeğitim — [bagimli/1625103](https://dergipark.org.tr/en/pub/bagimli/article/1625103)
    - Denetimli serbestlikte psikoeğitim — [bagimli/794011](https://dergipark.org.tr/en/pub/bagimli/article/794011)
    - Sosyal destek sistemlerinin tedavi motivasyonuna etkisi — [bagimli/1061425](https://dergipark.org.tr/en/pub/bagimli/article/1061425)
  - **Uygun değil (istatistik, ölçek, klinik örneklem):**
    - Kumar bağımlılığı ile sosyodemografik değişkenler — [bagimli/1024383](https://dergipark.org.tr/en/pub/bagimli/article/1024383)
    - ÇEMATEM olgularının sosyodemografik özellikleri — [bagimli/1112645](https://dergipark.org.tr/en/pub/bagimli/article/1112645)
    - Ölçek geçerlik-güvenirlik çalışması — [bagimli/369186](https://dergipark.org.tr/en/pub/bagimli/article/369186)
    - Alkol tüketimine bağlı acil servis başvuruları ve cerrahi boyutu — [bagimli/923452](https://dergipark.org.tr/en/pub/bagimli/article/923452)

### Inferences
- Başlıkta ve konu alanında "derleme", "psikoeğitim", "müdahale", "tedavi", "aile" geçen ya da TR Dizin'de `publicationType=COMPILATION` olan kayıtlar öncelikli olmalı. "ilişkisi", "yordayıcı", "geçerlik", "sosyodemografik" geçenler ise elenmeli. Bu, mevcut sınıflandırma hattına basit bir kural tabanlı ön filtre olarak eklenebilir.
- Akademik derlemeler bile son kullanıcı için fazla teknik (atıf yoğun, terminoloji ağır). RAG'de doğrudan alıntı yerine, sistemin sadeleştirerek aktardığı "arka plan bilgisi" olarak kullanılmalı. Bu da ND (türev yasağı) lisansıyla gerilim yaratır (bkz. §6).

### Gaps
- Bağımlılık Dergisi'nin 262 Türkçe makalesinin kaçının derleme olduğunu sayamadım: OAI `dc:type` alanı yalnızca "article" diyor.

## 6. CC BY-NC (ve BY-NC-ND) metni ticari olmayan bir araştırma chatbot'unda RAG için kullanılabilir mi? Atıf nasıl olmalı?

### Takeaway
CC BY-NC, ticari olmayan bir araştırma projesinde çoğaltma ve paylaşımı açıkça serbest bırakıyor. Kaynak gösterilen RAG kullanımı bu kapsama makul ölçüde giriyor (proje kamu fonlu ve ücretsiz olduğu sürece). **ND (NoDerivatives)** ise belirsiz: CC'nin temkinli yorumu ND içeriğin AI eğitiminde kullanılmamasını öneriyor. RAG için resmî bir CC yorumu yok. Güvenli tutum: ND metinler embedding'li indekste tutulabilir ve **değiştirilmemiş alıntı + link** olarak gösterilebilir, ama "uyarlanmış/özetlenmiş" çıktının kamuya sunulması bir türev sayılabilir. Atıfta yazar, başlık, dergi, lisans adı ve linki, kaynak linki (DOI) ve "değiştirildi/özetlendi" notu bulunmalı.

### Cited Findings
- CC'ye göre "The NonCommercial (NC) restriction applies to all uses requiring permission under copyright." ND için: "Following the NoDerivatives restriction would require that ND-licensed content not be used as training data." RAG için CC, atfın ilgili model çıktısına bağlanmasını öneriyor: "providing attribution to the CC-licensed work tied to the particular model output". Ayrıca: "CC licenses apply only when copyright permission is required. If exceptions or limitations apply, then the CC license terms don't apply." — [CC: Using CC-Licensed Works for AI Training](https://creativecommons.org/using-cc-licensed-works-for-ai-training-2/)
- CC wiki'ye göre her TDM çıktısı bir "adaptation" sayılmaz, ama orijinalin değiştirilmiş hâli olan bir veri seti adaptasyon sayılabilir. ND kısıtı ancak adaptasyon **kamuya paylaşıldığında** devreye giriyor. NC lisanslı malzeme ticari amaçla madenlenemez. — [CC wiki: Content mining / TDM](https://wiki.creativecommons.org/wiki/TDM)
- CC'nin Ocak 2026 tarihli brief'i, ABD'de AI eğitiminin fair use kapsamında vaka bazında değerlendirildiğini, AB'de ise TDM istisnaları ve opt-out mekanizması bulunduğunu söylüyor. — [CC Copyright and Generative AI Issue Brief, Jan 2026](https://creativecommons.org/wp-content/uploads/2026/01/Copyright-and-Generative-AI-Issue-Brief_Jan-2026.pdf)
- Bir Springer makalesi, RAG'in model eğitiminden farklı işlediğini (parametreye gömme yerine erişim ve alıntı) vurguluyor. Yani RAG için lisans analizi eğitimden farklı olabilir. — [Springer, IIC 2025](https://link.springer.com/10.1007/s40319-025-01649-7)
- CC 4.0 lisanslarının atıf koşulu (Bölüm 3(a)): yaratıcının adı, telif bildirimi, lisans bildirimi ve lisans linki, garanti reddi bildirimi, eserin URI'si, değişiklik yapıldıysa belirtilmesi. — [CC BY-NC 4.0 Legal Code](https://creativecommons.org/licenses/by-nc/4.0/legalcode); [CC BY-NC-ND 4.0 Legal Code](https://creativecommons.org/licenses/by-nc-nd/4.0/legalcode)

### Inferences
- Lisansa göre kullanım düzeyleri:
  - **CC BY (Addicta):** Tam metin indekslenebilir, özetlenebilir ve çevrilebilir. Atıf ve "değiştirildi" notu yeterli.
  - **CC BY-NC (ör. Aperta'daki bazı kayıtlar):** Projenin ticari olmadığı (ücretsiz, reklamsız, kamu/araştırma fonlu) belgelenirse tam metin RAG için kullanılabilir. Uygulama ileride ücretli veya kurumsal satışa dönerse lisans ihlali riski doğar.
  - **CC BY-NC-ND (JOD yeni dönem, PGY):** Dahili indeksleme (kamuya paylaşılmayan embedding ve chunk) büyük olasılıkla bir "paylaşılan adaptasyon" değildir. Kullanıcıya yalnızca **birebir alıntı + atıf + link** gösterilmeli. LLM'in bu metni yeniden yazıp sunması ND açısından gri alan, bunu kısıtlamak gerekir. Muhafazakâr yol: ND kaynakları yalnızca "ileri okuma/kaynak linki" olarak göstermek, ya da yayıncıdan yazılı izin almak.
  - **Lisansı belirsiz / "tüm hakları saklı" (Bağımlılık Dergisi DergiPark dönemi, YÖK tezleri):** Varsayılan olarak tam metin alınmamalı. Yalnızca OAI'den gelen metadata, kısa özet ve link kullanılmalı. Özetlerin de telifli olduğu unutulmamalı. Kısa alıntı + kaynak, FSEK m.35 (iktibas) kapsamında değerlendirilebilir, ama bu bir hukuk yorumu gerektirir.
- Chatbot kaynak gösterimi için önerilen format: `Yazar(lar) (Yıl). "Başlık". Dergi, Cilt(Sayı). DOI/URL — Lisans: CC BY-NC-ND 4.0 (link) — Bu yanıt kaynaktan özetlenmiştir.`
- Bu bilgiler RAG chunk'larının metadata'sında (`license`, `license_url`, `doi`, `authors`, `modified: bool`) tutulmalı. Lisansa göre "verbatim-only" bayrağı ND kaynakların yeniden yazılmasını engellemek için kullanılabilir.

### Gaps
- Türk hukukunda (FSEK) RAG ya da TDM için bir istisna olup olmadığına ilişkin güvenilir kaynak bulamadım. CC'nin "istisna varsa lisans uygulanmaz" ilkesi Türkiye için doğrulanamadı.
- ND'nin RAG çıktısına (LLM özeti) nasıl uygulanacağına dair CC'nin resmî bir yorumu yok.
