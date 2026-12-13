# Deney Protokolü v1 — 14 Aralık 2026

Proje Önerisi ve ANA_ARASTIRMA_PROTOKOLU_v1 kapsamı korunmuştur. Protokol v1, 14 Aralık 2026 tarihinde model eğitiminden ve ilk model performansı ölçümünden önce donduruldu.

## AS1–AS3 birleşik araştırma soruları tablosu

| Soru | Ölçütler | Karşılaştırma | İstatistik yöntemi | Pratik önem marjı |
|---|---|---|---|---|
| **AS1:** Şüpheli kimlik/oturum/etiket vekili özelliklerin çıkarılması performansı ve beş ML modelinin sıralamasını değiştiriyor mu? | Birincil saldırı F1 ve PR-AUC; destekleyici %1 FPR'de recall | Aynı geçerli ayrımda (A) sızıntıya elverişli özellikleri tutan kontrol/ablasyon ve (B) ana sızıntı-denetimli özellik kümesi | Aynı test birimlerinde eşleştirilmiş bootstrap %95 GA; ortak vektör gruplarıyla bootstrap; sıralamada Kendall tau-b | Mutlak F1 veya PR-AUC farkı ≥0,01 |
| **AS2:** Doğrulamada hedeflenen %1 ve %5 FPR eşikleri, testteki gerçek saldırı duyarlılığını ve model sıralamasını değiştiriyor mu? | Hedeflenen/gerçekleşen FPR, recall@FPR, precision ve %95 GA | Beş modelin yalnız eğitimden ayrılan doğrulamada seçilmiş, testte değişmeyen eşikleri | Eşleştirilmiş bootstrap ve Kendall tau-b | Mutlak recall farkı ≥0,02 |
| **AS3:** Benzer tespit performansı sağlayan modeller arasından CPU gecikmesi/bellek/model boyutu daha düşük bir seçenek belirlenebilir mi? | Eğitim duvar süresi, tekil/toplu CPU tahmin gecikmesi, maksimum RAM, serileştirilmiş model boyutu; Word tablosuyla uyumlu işleme hızı (akış/sn) | Aynı CPU, iş parçacığı sayısı ve sabit batch; ısınma ve tekrarlı ölçümler; önce betimsel olarak yakın adaylar | Süre güven aralıkları bağımsız tekrarlar üzerinden; gerektiğinde eşleştirilmiş farklar | Mutlak F1 farkı ≤0,01 ile yakınlık; ardından kaynak göstergelerinde ≥%20 fark |

Bu marjlar **test öncesi karar kurallarıdır**, istatistiksel anlamlılık veya eşdeğerlik kanıtı değildir. AS3'te eşdeğerlik iddiası için ayrı test ve önceden belirlenmiş marj gerekir. Enerji ölçümü planlanmamıştır; hız/kaynak üstünlüğü henüz ölçülmemiştir.

## Veri kapsamı ve kayıtlı bölme

Deney, arama veya test skoru üretilmedi. [Deney ayarları](../configs/deney.yaml) ve [özellik politikası](../configs/ozellikler.yaml) birlikte uygulanır. Görev ikili sınıflandırmadır. Normal 0, saldırı 1. CICIoMT2024 Wi-Fi/MQTT dosyaları [etiket manifesti](../configs/ciciomt_labels.json) üzerinden eşlenir. Hedefler, aile, dosya adı, kaynak yolu ve bölme bilgisi hiçbir koşulda girdi olamaz.

| CICIoMT2024 | Normal | Saldırı | Toplam |
|---|---:|---:|---:|
| Sağlayıcı eğitimi | 192.732 | 6.968.099 | 7.160.831 |
| İç eğitim | 154.186 | 5.574.472 | 5.728.658 |
| Doğrulama | 38.546 | 1.393.627 | 1.432.173 |
| Orijinal test | 37.607 | 1.576.575 | 1.614.182 |
| Test duyarlılık alt kümesi | 37.607 | 1.358.699 | 1.396.306 |

İlk satır iç eğitim ve doğrulamanın toplamıdır. Alt küme orijinal testin içindedir. Toplam 8.775.013 kaydın 230.339'u normaldir. Saldırı çoğunluğu nedeniyle doğruluk ve saldırı F1 tek başına başarı sayılmaz.

[Manifest](bolme_20261214.json) sabittir. Sağlayıcı eğitiminde IAT hariç 44 alanlı sayısal gruplar, sınıfa göre PCG64 tohum 11 ile karıştırıldı. Kayıt hedefi %20'ye en yakın grup öneki doğrulamaya ayrıldı. Grup anahtarında etiket veya dosya adı yoktur. 4.502.507 grup, 2.658.324 ek tekrar, sıfır karma ikili grup ve sıfır iç eğitim/doğrulama ortak vektörü bulundu. Gruplar cihaz ya da oturum kimliğini temsil etmez. Yeni bir bölme veya özellik seçimi yapılmaz.

WUSTL-EHMS-2020 ayrı ikincil analizdir. 16.318 kayıt, 14.272 normal ve 2.046 saldırı vardır. Label ve Attack Category her zaman, Packet_num kayıt sırası ve senaryo vekili riski nedeniyle iki koşulda da dışlanır. Sport ve Dport için yüksek kategori sayısı bellek ve aşırı öğrenme riski taşır. Kodlama ve kaynak kararı WUSTL aşamasına bırakılır. Ana koşulda SrcMac, DstMac, SrcAddr ve DstAddr ayrıca dışlanır. SrcMac iki sınıfı dosyada tam ayıran bir vekildir. Gelecekte güvenilir oturum varsa önce o, yoksa ana vektör gruplarıyla yaklaşık %20 test ve kalanın %20'si doğrulama için ayrılır. Sınıflar desteklenmezse sınırlılık bildirilir. Bu veri seti henüz bölünmedi. Veri setleri birleştirilmez, transfer iddiası kurulmaz.

## Özellikler ve NMI

A kontrolü 45 alanı, B IAT denetimli koşulu yalnız IAT hariç 44 alanı kullanır. Number, Weight, psh_flag_number, Rate, Srate ve Drate iki koşulda da kalır. İç eğitimde Rate ile Srate eşit, Drate sabittir. B için tam sızıntısızlık iddia edilmez. C ikincil duyarlılık koşulunda IAT, Number ve Weight dışlanır (42 alan). B−A IAT, C−B Number ve Weight birlikte, C−A üç alanın birlikte dışlanması için karşılaştırılır. A ve B ayrı optimize edildiğinden farklar salt nedensel etki sayılmaz. Diğer olası senaryo etkilerini ortadan kaldırmaz.

[Birincil NMI](nmi_20261214.json) yalnız iç eğitimde doğal logaritmayla 2I/(H(X)+H(Y)) olarak hesaplandı. Sabit özellikte sonuç sıfırdır. En fazla 20 farklı değer doğrudan kategoridir. Diğerlerinde 20 doğrusal kantil hedeflenir, tekrarlı sınırlar birleştirilir, minimum çıkarılır ve eşitlik sağa gider. Eksikler ayrı kategoridir. En sık değer ≥%99 ise düşük değişkenlik işaretlenir. Gerçek analizde sonlu olmayan değer yoktur.

[Ek denetim](duyarlilik_nmi.json) yine aynı 5.728.658 satırda iki yöntem kullanır. İlki sıfıra karşı sıfır dışı göstergesidir. İkincisinde sıfır ve varsa ≥%90 sıklıktaki sıfır dışı değer ayrı tutulur. Kalanlar 20 doğrusal kantile ayrılır, eşit sınırlar birleştirilir. %90 burada ayrıklaştırma kuralıdır. İlk analizdeki %99 uyarısını değiştirmez.

| Özellik | İlk NMI | Sıfır ayrımı | Baskın değer ve kalan kantiller |
|---|---:|---:|---:|
| Number | 0,320532 | 0 | 0,548986 |
| Weight | 0,319492 | 0 | 0,548466 |
| psh_flag_number | 0,402457 | 0,294756 | 0,291131 |
| IAT | 0,042062 | 0,000062 | 0,041918 |
| HTTPS | 0 | 0,055420 | 0,082011 |
| ARP | 0 | 0,038273 | 0,064218 |

Baskın değerler kantilleri tek aralığa indirebilir. Sıfır NMI bağımsızlık, yüksek NMI sızıntı kanıtı sayılmaz. Farklı hedef ve ayrıklaştırma kullanan yayınlarla doğrudan sayısal eşdeğerlik kurulmaz. Bu ölçümler yeni eleme başlatmaz.

[Dadkhah ve ark. (2024)](https://doi.org/10.1016/j.iot.2024.101351), Bölüm 5, s. 12, senaryoya göre 10 veya 100 paketlik pencerelerle ortalama alındığını açıklar. Bölüm 6, s. 14, Tablo 5 toplam 39 özellik tanımlar. IAT (36) pencere içindeki ardışık paketler arası ortalama zaman aralığıdır. Number (37) penceredeki toplam paket sayısıdır. Number senaryoya göre değişen pencere boyutunu yansıtabilir. CSV'deki 45 alanla tablo birebir örtüşmez. Weight Tablo 5'te yoktur. Sınıfla ilişkisi gözlenen bu alanın kesin üretim formülü doğrulanamadı. Benzer NMI sonuçları Number ile aynı mekanizmayı veya kesin etiket sızıntısını kanıtlamaz.

## Sayısal eşitlik ve test kullanım sınırı

[4 Aralık metinsel denetimi](cakisma_raporu.md) 45 alanda 195 ortak vektör, 361 eğitim ve 357 test kaydı buldu. [Ek veri bütünlüğü denetiminde](duyarlilik_overlap.json) sonlu float64 değerler tam karşılaştırılır. İşaretli sıfırlar eşitlenir. BLAKE2b-128 eşleşmelerinde tüm ilgili alanlar doğrulanır. Eğitimde 45 sayısal alanda 7.155.712 benzersiz vektör ve 5.119 ek tekrar bulundu. Metinsel tekrarla toplam fark sıfırdır. Aynı sayısal yöntemde IAT çıkarımı 2.653.205 ek tekrar getirdi.

44 alanda testin 890.156 benzersiz vektörünün 1.801'i eğitimde de vardır. 658.515 eğitim ve 217.876 test satırı etkilenir. İki tarafta da bu satırların tamamı saldırıdır. Orijinal test tam bağımsız sayılamaz. Birincil değerlendirme tüm testi kullanır. Ek değerlendirmede sağlayıcı eğitiminin tamamında eşleşmesi bulunmayan test satırları A ve B için aynı maskeyle tutulur. Maske kaynak manifesti test sırasına göre hesaplanır, SHA-256 ayarlardan doğrulanır. Kayıtlar silinmez. Alt küme sınıf bileşimi değiştiği için fark doğrudan nedensel etki değildir.

[C güvenlik denetimi](kosul_c_42.json) politika v2 ve v1 manifesti arasındaki ilişkiyi doğrular. V2 yalnız C dışlamalarını ekler. Eski politika özeti ve bölme üyeliği korunur. 42 alanlı float64 karşılaştırmada sağlayıcı eğitiminde 4.502.507 benzersiz grup ve 2.658.324 ek tekrar vardır. İç eğitim 3.616.687, doğrulama 885.820 benzersiz grup içerir. Ortak grup, etkilenen kayıt ve karma ikili grup yoktur. Yeniden bölme yapılmaz.

A/B için 44 alanlı maske korunur. A/C ve B/C için aynı sayısal yöntemle ayrı 42 alanlı maske hesaplandı. Testte 890.156 benzersiz grup, eğitimle 1.801 ortak grup, 658.515 eğitim ve 217.876 test eşleşmesi bulundu. Etkilenenlerin tamamı saldırıdır. İki maskenin SHA-256 değerleri ve kayıtları aynıdır. Her çift orijinal testte aynı satırlarda, duyarlılık analizinde aynı 37.607 normal ve 1.358.699 saldırı satırında karşılaştırılır. Testten yalnız bütünlük kontrolü yapıldı. Test skorları tüm kararlar ve eşikler kilitlendikten sonra tek değerlendirme aşamasında üretilir. Alt küme aynı skorlardan raporlanır. Test, özellik seçimi, öğrenim, ayar, yeniden eğitim, erken durdurma veya eşik düzeltmesi için kullanılamaz. Başarısız ve olumsuz sonuçlar dahil tüm sonuçlar bildirilir.

## Ön işleme ve karar eşikleri

Ön işleyici sadece iç eğitimde bir kez öğrenir. Girdi onaylı sütunlarla sınırlıdır. Sıra ve türler sonraki parçalarda aynı kalır. Sonlu olmayan sayılar eğitim medyanıyla doldurulur, tamamı eksik sütunda işlem durur. Yalnız LR için eğitim ortalaması ve popülasyon standart sapması kullanılır, sabit sütunun böleni 1 olur. WUSTL kategorileri eğitim sözlüğüyle tek sıcak kodlanır. Bilinmeyen ve eksik değerler ortak ek kategoriye gider. Doğrulama ve test yalnız dönüşümden geçer. Dönüşüm parçalı yürütülür. Ön işleme ve model içi float32 dahil fiilî tür dönüşümlerinin her birinden sonra eğitim aşamasında bölmeler arası yeni eşitlik kontrolü zorunludur. Girdi temsili doğrulanamazsa eğitim durdurulur. İç eğitim/doğrulama çakışmasında deney durdurulup gerekçe kaydedilir. Testteki ek eşitlikler raporlanır, test maskesi veya kararlar değiştirilmez.

Saldırı skoru ≥ eşik pozitif karardır. FPR = FP/(FP+TN). Her model, koşul ve tohum için doğrulamada farklı sonlu skorlar ve hiçbir kayıt seçmeyen +∞ adaydır. Eşit skorlar bölünmez. FP ≤ taban(hedef × normal sayısı) koşulunda sırasıyla en yüksek saldırı recall, en düşük FPR, en büyük eşik seçilir. 38.546 normalde %1 ve %5 için bütçeler 385 ve 1.927'dir. Sınıflardan biri eksikse veya skor geçersizse seçim durur. 2.000 normalin altında %1 sonucu güven aralığıyla keşifseldir. Eşik Locked.to_dict ile standart JSON olarak kaydedilir. +∞ için "+Infinity" metni kullanılır. Locked.from_dict doğrulama bütçesiyle tutarsız kayıtları reddeder. Eşik aynı modelle kilitlenir, doğrulama eğitime katılmaz. Test FPR aşımı olduğu gibi raporlanır.

## Model seçimi ve kaynak bütçesi

[Arama alanları](../configs/model_arama.yaml) her model için sıralı Kartezyen çarpımdır. NumPy 2.1.3 PCG64(11) her modelde yeniden başlatılır. Izgara indekslerinin permütasyonundan ilk 20 benzersiz indeks A ve B koşullarında aynen kullanılır. Aynı iç eğitim ve doğrulama kayıtları, arama tohumu 11, örnek azaltmadan tam kapsam ve erken durdurmasız eğitim planlanır. RF iç bootstrap oranı model parametresidir. 5 × 2 × 20 = 200 deneme. Her kazanan yeniden 11, 23, 47, 71, 101 ile eğitilir, 50 ayrı tekrar planlanır. C için her modelin B kazananı aynen kullanılır, ayrı arama yapılmaz. Beş model ve beş tohum ile 25 yeni C eğitimi dahil bütçe 275 olur. B kazananı yoksa ilgili C sonucu da eksiktir. C bağımsız optimize edilmiş birincil deney değildir. Nihai her tekrar sabit hiperparametrelerle yalnız iç eğitimde öğrenir ve kendi doğrulama skorlarından eşik seçer. Aynı doğrulamada hem model hem eşik seçilmesi iyimserlik doğurabilir. Doğrulama sonradan eğitime katılmaz. Testte yeniden seçim yasaktır.

Birincil seçim doğrulamada Recall@%1 FPR, eşitlikte yüksek Average Precision (AP), sonra küçük deneme sıra numarasıdır. Düşük yanlış alarm bütçesindeki duyarlılık hedefe doğrudan karşılık gelir. AP bütün recall aralıklarını ağırlıklandırdığı için bu dar bölgeyi tek başına önceliklendirmez. AP, artan recall farklarının sağ uç precision ile ağırlıklı toplamıdır. AS1 PR-AUC ise eşit skorlar birlikte ele alınarak artan recall sırasında doğrusal trapez alanıdır. Sıfır tahmin başlangıcı (recall 0, precision 1) olarak alınır. AP ve PR-AUC ayrı raporlanır.

32 GiB RAM için CPU üzerinde tek iş, toplam dört iş parçacığı, süreç ağacı başına 24 GiB ve eğitim başına 120 dakika uygulanacaktır. İç içe paralellik kapatılır. GPU kullanılmaz. Bunlar ölçülmüş eğitim maliyetleri değildir. LR için ConvergenceWarning denemeyi başarısız kılar ve kazananlar arasından çıkarır. Bellek veya süre aşımı, hata, yakınsamama ve geçersiz skor kaydedilir. Deneme bütçeden düşer, yenilenmez. Başarılı aday kalmazsa o koşul eksik olarak raporlanır. Eksik nihai tekrarlar doldurulmaz. Beş eşleşme tamamlanmazsa kalan çiftler yalnız betimsel verilir.

Her eğitim süreci sayısal kütüphaneleri yüklemeden önce OMP_NUM_THREADS=4, OPENBLAS_NUM_THREADS=4, MKL_NUM_THREADS=4 ve NUMEXPR_NUM_THREADS=4 uygular. LR için n_jobs yeterli kabul edilmez. threadpoolctl.threadpool_info ile havuzlar incelenir, gerektiğinde threadpool_limits ile sınırlandırılır, sınırlar tekrar doğrulanıp kaydedilir. Dış paralellik varsa iç havuzlar tek iş parçacığıyla çalışır. Toplam dört sınırı doğrulanamazsa çalışma başlamaz. Bu bir deney sözleşmesidir, henüz gerçek eğitimde sınanmadı.

## Ölçüm ve istatistik

AS1 için saldırı F1 doğrulamanın %1 eşiğinde, PR-AUC tüm eğride hesaplanır. AS2 için iki kilitli eşikte gerçekleşen FPR, FP ve normal paydası, saldırı recall ve precision, normal duyarlılık ve normal kesinlik TN/(TN+FN) verilir. Tanımsız paydalar eksik gösterilir. AS3 aynı CPU'da eğitim duvar süresi, tepe RAM, model baytları ve ön işleme dahil 1 ve 128 kayıtlık tahminlerde 5 ısınma ardından 20 ölçümle medyan, p95 gecikme ve akış/sn kullanır. Süre değişkenliği ayrı süreç tekrarlarıyla betimlenir. Yakın F1 istatistiksel eşdeğerlik göstermez.

AS1 farkı B−A, AS2 farkı %5−%1. Beş tohum aynı bölmede model tekrarlarıdır. Her metrik için önce eşleşen tohum farkları sonra ortalama alınır. Her tohumun değeri, aritmetik ortalama ve örnek standart sapması ayrı raporlanır. Tohumlar bağımsız veri setleri sayılmaz. A/B için 44, C içeren karşılaştırmalarda 42 alanlı ortak vektör grupları örnekleme birimidir. G grup arasından yerine koyarak G grup seçilir. Bir grubun bütün satırları aynı çoklukla tüm modeller, koşullar, eşikler ve tohumlarda birlikte kullanılır. Her tekrarda sabit skor ve eşiklerle metrikler ve ortalama fark yeniden hesaplanır. Tohum 11 ile 1.000 eşleştirilmiş bootstrap tekrarının %2,5 ve %97,5 yüzdelikleri %95 aralığı verir. Bir sınıf eksikse aynı çekiliş tüm karşılaştırılan koşullarda atılır ve ortak ağırlıklar yeniden çekilir. 10.000 çekilişte 1.000 geçerli tekrar sağlanamazsa aralık verilmez. Atılan ve geçerli sayılar bildirilir. PR-AUC için her skor dizisi bir kez azalan sıraya konur. Tekrar başına grup çokluklarıyla ağırlıklı TP ve FP eşit skor bloklarında biriktirilir, sıfır ağırlıklı bloklar atlanır ve trapez alanı hesaplanır. Satırlar fiziksel olarak çoğaltılmaz. Cihaz, oturum ve zamansal bağımlılıkların tamamı kapsanmaz.

AS1 için F1 ve PR-AUC, AS2 için recall ortalamalarından ayrı azalan model sıralamaları oluşturulur. Bağlar korunarak Kendall tau-b kullanılır. Tüm değerler eşitse katsayı tanımsızdır. Marjlar tablodaki gibidir. Aralıklar betimseldir, çoklu karşılaştırmalardan kesin üstünlük iddiası çıkarılmaz.

## Sürüm yönetimi

Protokol, kod ve ayarlar aynı commit üzerinde `protokol-v1` etiketiyle sabitlenir. Sonraki bilimsel değişiklikler tarih ve gerekçeleriyle yeni bir sürümde kaydedilir. Önceki etiket ve Git geçmişi değiştirilmez.
