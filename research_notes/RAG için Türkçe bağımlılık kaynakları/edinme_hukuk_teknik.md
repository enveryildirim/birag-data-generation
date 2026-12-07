# Türkçe web/PDF belgelerinin RAG bilgi tabanı için edinimi ve bakımı: hukuk ve teknik

> Kapsam: BıRAG (ticari olmayan üniversite araştırma projesi, Türkiye). Tarih: 2026-12-07. **Hukuki danışmanlık değildir.** Aşağıda "yerleşik hukuk" (kanun metni) ile "yorum/görüş" (doktrin, büro yazıları) ayrı işaretlenmiştir. Kesin karar için üniversitenin hukuk müşavirliği ve KVKK irtibat kişisi onayı alınmalıdır.
> Yöntem notu: FSEK metni mevzuat.gov.tr PDF'inden (1.3.5846) yerelde çıkarılıp okundu; diğer bulgular web araması ve sayfa okumalarına dayanır. KVKK sitesindeki ilke kararı sayfası sertifika hatası nedeniyle açılamadı (yalnız arama özeti var).

## 1. Hukuki dayanak: FSEK 5846, serbest kullanımlar, TDM, robots.txt/kullanım koşulları, izin talebi

### Takeaway
Kanun, yönetmelik, tebliğ, genelge ve yargı kararları FSEK m.31 uyarınca serbestçe çoğaltılabilir ve işlenebilir. Bu, A katmanı (mevzuat) için sağlam yasal dayanaktır. Bakanlık ya da kurum web sayfalarındaki bilgilendirme metinleri, broşürler ve rehberler m.31 kapsamında sayılmaz. Bunlar için Türkiye'de TDM istisnası yoktur, iktibas (m.35) ise tam metin kopyalamayı karşılamaz. Bu nedenle pratik yol üçlüdür: izin almak, açık lisanslı kaynak kullanmak ya da kısa, kaynak gösterilmiş parçalarla sınırlı kalıp hukuk müşavirliği görüşü almak.

### Cited Findings
**Yerleşik hukuk (FSEK metni, mevzuat.gov.tr):**
- **m.31 (Mevzuat ve içtihatlar):** "Resmen yayımlanan veya ilan olunan kanun, Cumhurbaşkanlığı kararnamesi, yönetmelik, tebliğ, genelge ve kazai kararların çoğaltılması, yayılması, işlenmesi veya her hangi bir suretle bunlardan faydalanma serbesttir." — [FSEK 5846, mevzuat.gov.tr](https://www.mevzuat.gov.tr/mevzuatmetin/1.3.5846.pdf)
- **m.32 (Nutuklar):** Meclis, mahkeme ve umumi toplantılardaki söz ve nutuklar yalnız "haber ve malümat verme maksadiyle" serbestçe çoğaltılabilir. Bu amacın dışındaki kullanım eser sahibine aittir. — [FSEK](https://www.mevzuat.gov.tr/mevzuatmetin/1.3.5846.pdf)
- **m.33 ve m.34:** Eğitim amaçlı serbestlikler dar kapsamlıdır. m.33 "yüzyüze eğitim ve öğretim maksadıyla" kâr amacı gütmeyen temsili kapsar. m.34'e göre eğitim dışı seçme-toplama eserler "ancak eser sahibinin izniyle mümkündür." — [FSEK](https://www.mevzuat.gov.tr/mevzuatmetin/1.3.5846.pdf)
- **m.35 (İktibas):** Alenileşmiş bir eserin "bazı cümle ve fıkralarının" müstakil bir ilim eserine alınmasına izin verir. Ayrıca yayımlanmış eserlerin "maksadın haklı göstereceği bir nispet dahilinde" bir ilim eserine konulmasına izin verir. İktibasın belli olacak şekilde yapılması ve kaynağın belirtilmesi şarttır. — [FSEK](https://www.mevzuat.gov.tr/mevzuatmetin/1.3.5846.pdf)
- **m.36 (Gazete münderecatı):** Günlük havadis ve haberler serbestçe iktibas edilebilir. Güncel meselelere dair makalelerin alınması ise "diğer gazete ve dergiler tarafından" ve iktibas hakkı saklı tutulmamışsa serbesttir. Bu hüküm basın-basın ilişkisi için yazılmıştır. — [FSEK](https://www.mevzuat.gov.tr/mevzuatmetin/1.3.5846.pdf)
- **m.37 (Haber):** Günlük hadiselere bağlı olarak eserlerden "bazı parçaların" alınmasına izin verir. Şart, kullanımın haber mahiyetinde kalması ve bilgilendirme kapsamını aşmamasıdır. Hak sahibinin menfaatine zarar verme yasağı ayrıca saklıdır. — [FSEK](https://www.mevzuat.gov.tr/mevzuatmetin/1.3.5846.pdf)
- **m.38 (Şahsen kullanma):** Kâr amacı gütmeden "şahsen kullanmaya mahsus" çoğaltma serbesttir. Çoğaltma hak sahibinin meşru menfaatlerine zarar veremez ve normal yararlanmaya aykırı olamaz. — [FSEK](https://www.mevzuat.gov.tr/mevzuatmetin/1.3.5846.pdf)
- **m.22 (Çoğaltma hakkı):** Eserin "herhangi bir şekil veya yöntemle, tamamen veya kısmen, doğrudan veya dolaylı, geçici veya sürekli olarak" çoğaltılması münhasıran eser sahibine aittir. — [FSEK](https://www.mevzuat.gov.tr/mevzuatmetin/1.3.5846.pdf)
- **Ek m.8 (sui generis veri tabanı hakkı):** İçeriğine "esaslı" yatırım yapılan bir veri tabanının yapımcısı, içeriğin "önemli bir kısmının veya tamamının" başka bir ortama aktarılmasına ya da topluma iletilmesine izin verme veya yasaklama hakkına sahiptir. Süre aleniyetten itibaren 15 yıldır. — [FSEK](https://www.mevzuat.gov.tr/mevzuatmetin/1.3.5846.pdf)
- **Kanunda TDM hükmü yok:** Çıkarılan FSEK metninde "veri madenciliği" geçmiyor. Geçici çoğaltma istisnası da yalnız bilgisayar programları bağlamında düzenlenmiş (m.22/3, m.38). — [FSEK](https://www.mevzuat.gov.tr/mevzuatmetin/1.3.5846.pdf)

**Doktrin ve yorum:**
- Dalkıran (2026) ABD fair use, AB CDSM istisnaları ve Japonya modelini karşılaştırıyor. Türk telif hukukunun ve mevcut yasal girişimlerin TDM karşısında "yetersiz kalabileceği" sonucuna varıyor ve Türk hukuku için bir sınırlama hükmü öneriyor. — [Dalkıran, TAAD 66 (2026), DOI 10.54049/taad.1868335](https://dergipark.org.tr/tr/pub/taad/article/1868335)
- Bir avukatlık bürosu yazısına göre Türk hukukunda henüz TDM istisnası düzenlenmemiştir. FSEK'teki serbest kullanım halleri sınırlı sayıdadır ve genişletilmeleri tartışılmaktadır. Aynı sitedeki başka bir yazı ise TDM istisnası varmış gibi yazıyor; bu ifade muhtemelen AB düzenlemesini anlatıyor, bu yüzden çelişkili ve güvenilmez. — [bilalalyar.av.tr](https://bilalalyar.av.tr/yapay-zeka-telif-hakki/)
- Şıracı'ya göre FSEK, eser niteliğindeki verilerin makine öğrenmesinde kullanılması için uygun bir çerçeve sunmuyor. — [DergiPark](https://dergipark.org.tr/en/download/article-file/3957512)
- Web scraping Türkiye'de doğrudan düzenlenmiş değil. Risk dört kaynaktan doğuyor: TCK (m.243-244 bilişim sistemine girme), KVKK, sözleşme (kullanım koşulları) ve veri tabanı hakkı. — [Mondaq, "Web Scraping and Protection of Websites"](https://www.mondaq.com/turkey/copyright/1304746/web-scraping-and-protection-of-websites); [CEE Legal Matters](https://ceelegalmatters.com/22943-web-scraping-and-protection-of-websites)
- Kişisel veri içeren scraping, TCK m.135 (hukuka aykırı kaydetme) ve m.136 (verileri hukuka aykırı verme veya ele geçirme) suçlarını da gündeme getirebilir. — [Arama özetindeki akademik kaynak; DergiPark](https://dergipark.org.tr/en/download/article-file/3960910)

**Bilgi edinme (4982) ve CİMER:**
- 4982 m.7: Başvuru, kurumun "ellerinde bulunan veya görevleri gereği bulunması gereken bilgi veya belgelere" ilişkin olmalıdır. Görüş-öneri, şikâyet ya da ihbar niteliğindeki talepler bilgi edinme başvurusu olarak yapılmamalıdır. — [Kanun metni, ktun.edu.tr](https://ktun.edu.tr/Resimler/Mevzuat/1.5.4982%20Bilgi%20Edinme%20Kanunu.pdf); [MEB SSS](https://balikesir.meb.gov.tr/meb_iys_dosyalar/2024_04/30161259_sikcasorulansorular.pdf)
- Cevap süresi 15 iş günüdür. Kanunda sayılan hallerde, gerekçe 15 gün dolmadan yazılı bildirilerek 30 iş gününe uzatılabilir. Online başvurular CİMER veri tabanı üzerinden işlenir; çağrı merkezinden başvuru alınmaz. — [BEDK "Soruda Bilgi Edinme Hakkı"](https://bedk.adalet.gov.tr/Resimler/SayfaDokuman/233202015214925_SORUDA_BILGI_EDINME_HAKKI.pdf); [CİMER SSS](https://karesi.meb.gov.tr/meb_iys_dosyalar/2024_05/15165226_cumhurbaskanligiiletisimmerkezisikcasorulansorular.pdf)

### Inferences
- **Hukuki katmanlama önerisi:**
  - **(A1) m.31 kapsamı:** Resmî Gazete, mevzuat.gov.tr ve yargı kararları serbesttir. Bu katmanda tam metin ve chunk'lama rahatça yapılabilir.
  - **(A2) Kamu kurumu bilgilendirme içeriği:** Örnekler Sağlık Bakanlığı, TUBİM/EGM, Yeşilay ve AMATEM broşürleri. "Kamu kurumu yayımladı" diye otomatik serbest olmaz. Bir genelge ya da tebliğ değilse eser koruması, gerekirse veri tabanı hakkı uygulanabilir. İzin veya açık lisans aranmalıdır.
  - **(B) Özel ve akademik içerik:** Dernek, klinik ve dergi içerikleri bu katmana girer. Ya izin alınmalı ya da açık lisans (CC-BY vb.) kontrol edilmelidir.
- **İktibasın RAG'e uymayan yönü:** RAG indeksi tüm metni saklar, oysa m.35 "bazı cümle ve fıkralar" ölçüsündedir. Bu nedenle iktibas, tam metin indekslemeyi savunmak için zayıf bir dayanaktır. Kullanıcıya kısa alıntı ve atıf gösterilmesi m.35 ruhuna daha yakındır, ama dahili depolama yine m.22 kapsamında çoğaltmadır. Bu bir yorumdur ve hukuk müşavirliği teyit etmelidir.
- **m.38 dar yorumlanmalı:** "Şahsen kullanma", ekip içi bir chatbot hizmeti için savunulması zor bir istisnadır, özellikle pilot kullanıcılara sunulan bir hizmette.
- **robots.txt:** Türk hukukunda robots.txt'ye bağlayıcılık veren bir hüküm bulunamadı. Yine de iyi niyet ve TCK 243'teki "yetkisiz erişim" tartışmaları açısından robots.txt'ye uymak, açık bir yasağı aşmamak, oturum veya CAPTCHA arkasına girmemek ve rate limit uygulamak risk azaltıcıdır. Kullanım koşullarında "içerik izinsiz kullanılamaz" ifadesi varsa izin talebi zorunlu kabul edilmelidir.
- **4982 izin aracı değildir:** 4982 "belgeye erişim" sağlar, telif izni ya da yeniden kullanım lisansı vermez. İzin talebi için doğru kanallar şunlardır:
  1. Kurumun kurumsal iletişim (basın ve halkla ilişkiler) birimine doğrudan resmî e-posta veya üst yazı. Üst yazının üniversite antetli ve proje yürütücüsü imzalı olması önerilir.
  2. Yanıt alınamazsa CİMER'de "bilgi edinme" yerine "talep/görüş" türü başvuru. Kanun bilgi edinmeye görüş-öneri taleplerinin girmemesini söyler, bu yüzden izin talebi bilgi edinme kalıbına uymaz.
  3. 4982 ise yalnız yayımlanmamış PDF ya da güncel sürüm gibi belgelere erişim için kullanılmalıdır.
- **İzin e-postası şablonu:** Aşağıdakiler araştırmada doğrulanmış bir şablon değildir; önerilen içerik ögeleridir.
  - Proje adı, üniversite ve etik kurul onayı.
  - Ticari olmayan amaç.
  - Hangi URL ve belgelerin kullanılacağı.
  - Kullanım biçimi: dahili indeksleme, kullanıcıya kısa alıntı, kaynak linki ve kurum adı gösterilmesi.
  - İçeriğin değiştirilmeyeceği ve tıbbi tavsiye olarak sunulmayacağı.
  - Geri çekme talebinde 7 gün içinde indeksten çıkarma taahhüdü.
  - İletişim kişisi.
  - Yanıt süresi beklentisi. Örneğin "30 gün içinde itiraz edilmezse" kalıbı hukuken zayıftır; açık yazılı onay aranmalıdır.
- **Projenin kendi derlemi:** Hazırlanan chunk veritabanı Ek m.8 anlamında bir veri tabanı olabilir. Projenin derlemi paylaşması (Hugging Face'e yükleme gibi) ayrı bir izin sorusudur; varsayılan olarak derlem paylaşılmamalı, yalnız URL listesi ve metadata paylaşılmalıdır.

### Gaps
- Türkiye'de TDM veya yapay zekâ için bekleyen resmî bir FSEK değişiklik tasarısının durumu (Aralık 2026) doğrulanamadı. Dalkıran "mevcut yasal düzenleme girişimleri"nden söz ediyor ama metni görülmedi. TBMM tutanaklarında yapay zekâ tartışmaları var ama içerikleri incelenmedi.
- Kamu kurumu web içeriğinin (genelge ve tebliğ dışı) eser niteliğine dair Yargıtay içtihadı bulunamadı.
- robots.txt veya kullanım koşulları ihlali ile ilgili bir Türk mahkeme kararı bulunamadı.
- Türkiye'de AB PSI/Açık Veri Direktifi benzeri bir "kamu bilgisinin yeniden kullanımı" kanunu olup olmadığı araştırılamadı.
- Doğrulanmış bir izin e-postası örneği (örneğin bir üniversite TTO şablonu) bulunamadı.

## 2. KVKK: sağlıkla ilgili kamuya açık sayfaları toplarken kişisel veri riski

### Takeaway
Web sayfalarındaki personel adları, hasta veya danışan tanıklıkları (testimonial) ve forum içerikleri kişisel veridir. Bağımlılık ve tedavi bağlamında bunlar özel nitelikli "sağlık verisi" niteliği kazanabilir. En güvenli yol, bu öğeleri derleme almamak ya da ingestion sırasında PII filtresiyle çıkarmaktır.

### Cited Findings
- KVKK Kurulu 01.07.2026 tarihli ve 2026/1301 sayılı ilke kararında, kamu tüzel kişiliğini haiz veri sorumlularının kişisel veri içeren belgeleri internette yayımlamasının 6698 kapsamında bir işleme faaliyeti olduğunu belirtti. Karar 28 Temmuz 2026 Resmî Gazete'de yayımlandı; belediyeler, üniversiteler ve diğer kamu kurumlarını kapsıyor. Not: KVKK sayfası açılamadı, bilgiler arama özeti ve haberlerden alındı. — [KVKK duyurusu](https://www.kvkk.gov.tr/Icerik/8835/kamu-tuzel-kisiligini-haiz-veri-sorumlulari-tarafindan-kisisel-verilerin-internet-ortaminda-paylasilmasi-hakkinda-kisisel-verileri-koruma-kurulunun-01-07-2026-tarihli-ve-2026-1301-sayili-ilke-kararina-iliskin-kamuoyu-duyurusu); [NTV](https://www.ntv.com.tr/turkiye/karar-resmi-gazetede-yayimlandi-kamu-kurumlari-icin-kvkk-karari-1734844); [Alomaliye](https://www.alomaliye.com/2026/07/28/kamu-kurumlarina-kvkk-uyarisi/)
- Scraping riskinin bir kaynağı KVKK'dır. Kişisel verinin hukuka aykırı kaydedilmesi ise TCK m.135-136 kapsamında suç olabilir. — [Mondaq](https://www.mondaq.com/turkey/copyright/1304746/web-scraping-and-protection-of-websites); [DergiPark](https://dergipark.org.tr/en/download/article-file/3960910)

### Inferences
- **Anlamı:** Bir kamu kurumunun bir veriyi internette yayımlamış olması, üçüncü kişinin o veriyi serbestçe yeniden işleyebileceği anlamına gelmez. 2026/1301'in mantığı, yayımlamanın kendisini bile işleme faaliyeti sayıyor.
- **Pratik kurallar:**
  1. Sayfalar kişi odaklıysa kaynak listesinden çıkarılmalı: "hasta hikâyeleri", "danışan yorumları", forumlar, yorum bölümleri ve haber sitelerindeki kişi hikâyeleri. Bunlar hem KVKK hem içerik kalitesi açısından risklidir.
  2. Ingestion'da bir PII adımı olmalı. Regex ile TC kimlik no, telefon ve e-posta yakalanmalı; Türkçe NER ile kişi adları bulunmalı. Bulunanlar maskelenmeli ya da chunk atılmalı. "Uzm. Dr. X" gibi kurumsal personel adları da chunk'a gerekmiyorsa çıkarılmalıdır.
  3. Ham HTML ve PDF arşivi en az erişim ilkesiyle saklanmalı, saklama süresi tanımlanmalıdır.
  4. Etik kurul ve VERBİS veya aydınlatma gereklilikleri üniversitenin KVKK irtibat kişisiyle teyit edilmelidir.

### Gaps
- Kamuya açık verinin scraping'ini doğrudan ele alan bir KVKK Kurul kararı bulunamadı. KVKK m.5/2-d "ilgilinin kendisi tarafından alenileştirilmiş olma" ve m.6 özel nitelikli verilerde alenileştirme ilişkisine dair resmî rehber bu oturumda incelenmedi.
- 2026/1301 kararının tam metni okunamadı (SSL hatası).

## 3. Teknik araçlar: Türkçe HTML ve PDF metin çıkarma, OCR, cümle bölme, chunking

### Takeaway
HTML ana metni için trafilatura, açık kaynak araçlar arasında en yüksek F-score'u veriyor. Taranmış Türkçe PDF'ler için Docling ile birlikte Tesseract (`tur`) veya EasyOCR (`tr`) kullanılabilir, ama Türkçe başarımı yerelde test edilmelidir. Cümle bölmede Zemberek, Stanza ve spaCy-TR seçenektir; Mukayese benchmark'ında trseg-41 veri kümesi var.

### Cited Findings
- **trafilatura benchmark (2026-10-02 koşusu):** 990 belge, 2.951 metin segmenti ve 2.966 boilerplate segmenti üzerinde ölçüldü. Testin çoğunluğu Almanca; diğer diller yaklaşık %20-30. Dil bazında skor raporlanmamış. — [trafilatura evaluation](https://trafilatura.readthedocs.io/en/latest/evaluation.html)

  | Araç | Precision | Recall | F-score |
  |---|---|---|---|
  | trafilatura 2.3.0 | 0,906 | 0,946 | 0,926 |
  | justext 3.0.2 | 0,864 | 0,859 | 0,862 |
  | readability-lxml 0.9 | 0,892 | 0,817 | 0,853 |
  | goose3 | 0,936 | 0,713 | 0,810 |
  | boilerpy3 1.0.7 | 0,818 | 0,796 | 0,807 |
  | newspaper4k | 0,878 | 0,739 | 0,803 |
  | html2text | 0,525 | 0,900 | 0,663 |

  Baseline 0,814'tür. boilerpy3 ve newspaper4k bazı HTML'lerde hata veriyor.
- **Docling OCR:** Tesseract ISO 639-2 kodu (Türkçe için `tur`), EasyOCR ise dil adı veya kısa kod (`tr`) bekliyor. Metin katmanı olmayan taranmış belgeler için `force_full_page_ocr=True` öneriliyor. Otomatik seçim sırası EasyOCR → Tesseract → RapidOCR. — [Docling OCR](https://docling-project.github.io/docling/concepts/OCR/); [Docling OCR native dil desteği](https://docling-project.github.io/docling/concepts/OCR_native/)
- **Docling ile ilgili bir uyarı (Türkçe değil, Korece test):** EasyOCR, Docling'in varsayılan 0,5 güven eşiğinin altındaki satırları düşürüyor; eşik düşürülünce bu satırlar geri geldi. — [wikidocs](https://wikidocs.net/441143)
- **OCRTurk (2026):** PDF→Markdown dönüşümünü de kapsayan bir Türkçe OCR benchmark'ı. — [arXiv 2602.03693](https://arxiv.org/html/2602.03693v1); [ACL Anthology](https://aclanthology.org/2026.sigturk-1.16)
- **Zemberek:** Sentence boundary detection içeren bir Java toolkit. Python'dan JPype veya gRPC ile kullanılabilir. Kısmi Python portu zemberek-python, sentence boundary ve tokenization içeriyor. — [Zemberek FAQ](https://github.com/ahmetaa/zemberek-nlp/wiki/FAQ); [zemberek-python PyPI](https://www.pypi.org/project/zemberek-python)
- **Mukayese benchmark'ı:** Türkçe sentence segmentation veri kümesi (trseg-41) içeriyor ve spaCy, Punkt ile Ersatz'ı karşılaştırıyor. Skorlar bu oturumda okunmadı. — [Mukayese](https://ar5iv.labs.arxiv.org/html/2203.01215)
- **TurkicNLP (2026):** Türkçe için Stanza neural modellerini kullanan bir toolkit. — [arXiv 2602.19174](https://arxiv.org/html/2602.19174)

### Inferences
- **Önerilen boru hattı:**
  - **HTML:** `trafilatura.extract(..., output_format="markdown" veya "xml", include_tables=True, with_metadata=True)` kullanılmalı. Başlık hiyerarşisi korunmalı. Çıktı kalitesi örneklem üzerinde elle kontrol edilmeli (örneğin 50 sayfa); Türkçe kurum siteleri menü ve "duyurular" kutuları içerir.
  - **PDF (metin katmanı var):** PyMuPDF hızlıdır. pdfplumber tablolar için, Docling ise yapı (başlık, liste, tablo) ve Markdown export için uygundur.
  - **PDF (taranmış):** Docling ile Tesseract `tur` (macOS'ta `tesseract-lang` paketi) veya EasyOCR `tr` kullanılmalı.
- **OCR kalite kapısı:** Çıktıda ı/İ/ş/ğ/ü/ö/ç oranı kontrol edilmeli. Türkçe metinde bu karakterlerin hiç olmaması OCR veya encoding hatasının işaretidir. Ayrıca bir Türkçe sözlük, örneğin Zemberek morfolojisi ile tanınmayan kelime oranı ölçülebilir.
- **Mid-word split ve tireleme:**
  - PDF'lerde satır sonu tirelemesi (`bağım-\nlılık`) birleştirilmeli.
  - Bu sırada Türkçe'deki gerçek tireli ifadelere dikkat edilmeli; birleştirme kararı sözlük kontrolüyle verilebilir.
  - Chunk sınırları karakterde değil cümle sınırında kesilmeli.
  - Token-based splitter'lar Türkçe eklemeli yapıda kelime ortasından bölebilir; splitter'a cümle listesi verilmeli.
- **Chunking:**
  1. **Yapı-temelli:** Markdown başlıklarına göre bölünmeli; başlık zinciri (`H1 > H2`) her chunk'a prefix ve metadata olarak eklenmeli.
  2. **SSS sayfaları:** Her soru-cevap çifti tek chunk olmalı; soru metni ayrıca "question" alanında tutulmalı. Retrieval test setinde doğal sorgu-pasaj eşlemesine hazır bir kaynaktır.
  3. **Mevzuat:** Madde bazlı chunk'lanmalı, madde numarası metadata'da tutulmalı.
  4. **Uzun düzyazı:** Cümle-temelli ve overlap'li bölünmeli (örneğin 300-500 token, 1-2 cümle overlap). Bu değerler araştırmada doğrulanmamış başlangıç değerleridir.
- **Unicode ve case folding:** NFC normalizasyonu uygulanmalı. Lowercase işleminde Türkçe I/ı ve İ/i problemine dikkat edilmeli; Python `str.lower()` "I"yı "i" yapar, bu yüzden locale-aware dönüşüm gerekir.

### Gaps
- trafilatura için Türkçe özel bir doğruluk ölçümü bulunamadı.
- Mukayese trseg-41 skorları ve spaCy `tr_core_news` modellerinin sentence splitting yeteneği doğrulanmadı.
- OCRTurk sonuçlarında Docling ya da Tesseract skorları okunmadı.

## 4. Provenance, tazelik, güncelleme izleme ve index versioning

### Takeaway
Her belge ve chunk için kaynak URL, kurum, katman (A/B), lisans veya izin durumu, edinme tarihi, içerik hash'i ve HTTP doğrulayıcıları (ETag, Last-Modified) tutulmalıdır. Değişiklik tespiti için sitemap `lastmod`, koşullu GET ve normalize edilmiş metin hash'i birlikte kullanılmalıdır. "3 ayda bir %5 güncelleme" hedefi, değişen veya yeni eklenen belge oranı olarak ölçülüp raporlanabilir.

### Cited Findings
- Bu bölüm için oturumda yalnız standartlara dayanıldı, özel bir kaynak okunmadı. HTTP koşullu istekler (ETag / If-None-Match, Last-Modified / If-Modified-Since → 304) — [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110). Robots Exclusion Protocol — [RFC 9309](https://www.rfc-editor.org/rfc/rfc9309). Sitemaps `<lastmod>` — [sitemaps.org protocol](https://www.sitemaps.org/protocol.html). Bu üç sayfa bu oturumda açılmadı; atıflar standart referanstır.

### Inferences
- **Metadata şeması (öneri):**
  - **Kimlik ve kaynak:** `doc_id` (URL'nin kanonik hash'i), `source_url`, `canonical_url`, `institution`, `institution_type` (bakanlık / üniversite / STK / mevzuat), `layer` (A/B), `doc_type` (html/pdf/faq/mevzuat).
  - **Hukuk ve lisans:** `legal_basis` (fsek_m31 / izin / CC-BY / alinti), `permission_ref` (izin yazısı tarihi ve no), `license_url`, `robots_allowed`.
  - **Zaman ve değişiklik:** `retrieved_at`, `published_at`/`modified_at` (sayfadan), `http_etag`, `http_last_modified`, `content_sha256` (normalize metin üzerinden), `raw_sha256`.
  - **İçerik:** `language`, `extractor` ve sürümü, `ocr_used`.
  - **İnceleme ve durum:** `review_status` (uzman onayı), `risk_flags` (doz, ticari, eski), `status` (active / changed / gone / withdrawn).
  - **Chunk düzeyi:** `chunk_id`, `heading_path`, `char_span`, `index_version`.
- **Değişiklik tespit döngüsü (her ay hafif, her çeyrek tam):**
  1. Sitemap veya RSS'ten yeni ve değişmiş URL'ler alınır.
  2. Koşullu GET atılır; 304 dönerse değişmemiş sayılır.
  3. 200 dönerse yeniden extract edilir ve `content_sha256` karşılaştırılır. Raw hash, tarih ve sayaç gibi gürültüyle değişebileceği için normalize metin hash'i esas alınmalıdır.
  4. Değiştiyse yeni sürüm kaydedilir, eski chunk'lar index'ten çekilir, diff uzman incelemesine gönderilir.
- **Link-rot:** 404 ve 410 dönen ya da yönlendirilen URL'ler `gone` olarak işaretlenmeli ve iki ardışık kontrol sonrasında index'ten çıkarılmalı. Gerekirse Wayback Machine snapshot URL'i metadata'ya not edilmeli. Wayback içeriğinin yeniden kullanımı ayrı bir izin konusudur.
- **Index versioning:** Her çeyrekte bir index sürümü oluşturulmalı, örneğin `rag-v0.3-2027Q1`. Manifest'te belge listesi, hash'ler ve embedding model sürümü yer almalı. Retrieval test seti her sürümde yeniden koşulmalı. Projede FAISS ve Modal volume kullanıldığı için index dosyası ve manifest birlikte versiyonlanmalı.
- **%5 hedefinin ölçülmesi:** (yeni + değişmiş + çıkarılmış belge) / toplam aktif belge ≥ %5 / çeyrek. Rapor için her çeyrekte bir changelog üretilmeli.
- **>1000 belge hedefi:** A1 katmanı (mevzuat.gov.tr'deki ilgili kanun, yönetmelik ve genelgeler ile yargı kararları) hukuken en temiz hacmi sağlar. İzinli kurum içerikleri bunun üzerine eklenir. Belge sayımında "belge" birimi (sayfa mı, PDF mi, SSS maddesi mi) önceden tanımlanmalıdır.

### Gaps
- Türk kamu sitelerinin sitemap, RSS ve ETag desteği oranına dair veri yok; site bazında keşif gerekiyor.
- trafilatura'nın sitemap/feed keşfi ve tarih çıkarma (htmldate) özellikleri bu oturumda belgeden doğrulanmadı.

## 5. Değerlendirme verisi: kilitli Türkçe retrieval test seti ve yardımcı veri kümeleri

### Takeaway
">%90 retrieval accuracy" hedefi için kendi kaynaklarından üretilmiş, uzman onaylı ve kilitli (locked) bir soru→pasaj seti şarttır. Hazır Türkçe setler (TR-MTEB, MS MARCO-TR, NFCorpus-TR, MedTurkQuAD) yalnız embedding modeli seçimi ve yardımcı değerlendirme içindir, ve lisansları (özellikle NC-ND) dikkatle kontrol edilmelidir.

### Cited Findings
- **TR-MTEB:** 6 görev ve 26 veri kümesi (retrieval dahil) içeriyor. Findings of EMNLP 2025'te yayımlandı; Hugging Face organizasyonu "trmteb". — [trmteb HF](https://huggingface.co/trmteb); [ACL Findings EMNLP 2025](https://preview.aclanthology.org/author-page-yu-wang-polytechnic/2025.findings-emnlp.471.pdf)
- **TurkColBERT benchmark:** Beş Türkçe BEIR koleksiyonu kullanıyor: SciFact-TR, Arguana-TR, Fiqa-TR, Scidocs-TR ve NFCorpus-TR (beslenme odaklı, sağlığa en yakın olanı). MS MARCO-TR'yi (parsak, HF, 2024) eğitim verisi olarak anıyor. — [arXiv 2511.16528](https://arxiv.org/html/2511.16528v1)
- **TurkEmbed4Retrieval:** MS MARCO-TR üzerinde fine-tune edilmiş. — [arXiv 2511.07595](https://arxiv.org/html/2511.07595v1)
- **MedTurkQuAD (incidelen):** Lisansı CC-BY-NC-ND-4.0. 618 tıbbi makaleden (110 Wikipedia, 508 tıp tezi) 8.200 QA çifti içeriyor. — [HF dataset card](https://huggingface.co/datasets/incidelen/MedTurkQuAD/blame/main/README.md)
- **Diğer tıbbi setler:** kayrab/patient-doctor-qa-tr varyantları (bir varyantta MIT görünüyor, kart lisansı net değil), Aixr/Turkish-QA (MIT) ve zypchn/MedData-tr-1 (Apache-2.0, QA değil korpus). — [kayrab](https://huggingface.co/datasets/kayrab/patient-doctor-qa-tr-95588/tree/main); [Aixr](https://huggingface.co/datasets/Aixr/Turkish-QA/tree/main); [MedData-tr-1](https://huggingface.co/datasets/zypchn/MedData-tr-1/blob/main/README.md)
- **TurHistQuadRetrieval:** MTEB'de Osmanlı tarihi QA retrieval seti; alan dışı. — [HF](https://huggingface.co/datasets/mteb/TurHistQuadRetrieval/blob/main/README.md)

### Inferences
- **Kilitli test seti üretimi (öneri):**
  1. Index'ten katmanlı (stratified) örnekleme yapılır: kurum, konu (madde türü, tedavi, yasal, aile) ve belge türüne göre örneğin 300-500 pasaj seçilir.
  2. Her pasaj için 1-2 doğal kullanıcı sorusu yazılır. Sorular LLM ile taslaklanıp insan tarafından düzeltilmeli ya da sahadan (danışan dili, argo, yazım hatası) yazılmalıdır. Pasajla birebir kelime örtüşmesi azaltılmalıdır.
  3. Uzman onayı alınır.
  4. Set hash'lenip pre-registration ile dondurulur. Geliştirme sırasında görülmeyecek ayrı bir dev split ayrılır.
  5. Metrik önceden tanımlanmalıdır: "retrieval accuracy" = Recall@k (örneğin k=5) ya da Hit@k. k ve çoklu doğru pasaj kuralı (aynı bilgi birden çok belgede) önceden yazılmalıdır.
- **Index değişince etiketler:** Index değiştikçe gold pasaj kimlikleri `doc_id` ve `content_sha256` ile bağlanmalı. Belge güncellenince test etiketi yeniden doğrulanmalı. Bu "locked set" ile "tazelik" hedefleri arasındaki gerilimi yönetir.
- **Lisans kısıtları:** MedTurkQuAD'ın NC-ND lisansı ticari olmayan değerlendirmeye uygun görünüyor. Ancak "No Derivatives" nedeniyle değiştirilmiş veya türetilmiş bir sürümün paylaşılmaması gerekir. Kesin değerlendirme lisans metnine ve hukuk müşavirliğine bırakılmalıdır.
- **kayrab hasta-doktor setleri:** Muhtemelen web'den toplanmış hasta soruları içeriyor. KVKK açısından riskli olabilir; yalnız sorgu dili ilhamı için, dikkatle kullanılmalıdır.

### Gaps
- TQuAD'ın HF kartı ve lisansı bulunamadı.
- MS MARCO-TR'nin lisansı doğrulanmadı. Orijinal MS MARCO'nun ticari olmayan araştırma şartları var; bu oturumda okunmadı.
- TR-MTEB içinde sağlık veya bağımlılık alanına özgü bir retrieval seti olup olmadığı kontrol edilmedi.

## 6. Sağlık chatbot derlemi için kalite ve güvenlik taraması

### Takeaway
Bu konuda Türkiye'ye özgü bir standart veya rehber bulunamadı. Aşağıdakiler mühendislik önerileridir ve proje uzmanlarının onayına tabidir: eski tarihli içerik, doz bilgisi, ticari klinik pazarlaması ve kişisel tanıklıkların ingestion öncesinde filtrelenmesi.

### Cited Findings
- Bu oturumda bu başlığa özel bir kaynak bulunmadı veya okunmadı.

### Inferences
- **Kaynak düzeyi beyaz liste:**
  - A katmanı resmî kurumlardır: Sağlık Bakanlığı, TUBİM/EGM narkotik raporları, Yeşilay, AMATEM ve üniversite hastaneleri.
  - B katmanı ancak uzman onayıyla girer.
  - Özel klinik, "rehab merkezi" ve "detoks paketi" sayfaları varsayılan olarak dışlanır. Bu sayfalar pazarlama, başarı oranı iddiası ve tanıklık içerir.
- **Chunk düzeyi kural tabanlı bayraklar:**
  1. **Doz ve ilaç:** mg, ml, "günde x tablet" kalıpları, etken madde adları (metadon, buprenorfin, naltrekson vb.). Bayraklanan chunk uzman incelemesine gider; kullanıcıya doz bilgisi verilmez.
  2. **Ticari:** fiyat, "randevu al", WhatsApp numarası, "garantili", "%100".
  3. **Tarih:** `modified_at` ya da metindeki yıl 5 yıldan eskiyse "eski" bayrağı konur. Kriz hattı numaraları gibi değişebilir bilgiler ayrıca doğrulanır.
  4. **Kişisel tanıklık:** birinci tekil şahıs anlatı ve yorum blokları.
- **Uzman incelemesi:** İnsan uzman örneklemi yapılmalı; her çeyrekte değişen belgelerin tamamı ve sabit belgelerden rastgele %5 incelenebilir. `review_status` metadata'sı ile yalnız onaylı chunk'lar üretim index'ine alınmalıdır.

### Gaps
- Türkçe sağlık içeriği kalite kriterleri (örneğin HONcode benzeri, Sağlık Bakanlığı rehberi) ve bağımlılık özelinde zarar azaltma ile ilgili içerik politikası araştırılmadı.
- Doz veya tıbbi risk tespiti için doğrulanmış bir Türkçe sınıflandırıcı ya da sözlük bulunamadı.
