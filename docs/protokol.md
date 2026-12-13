# Deney Protokolü v1 — 14 Aralık 2026

Proje Önerisi ve ANA_ARASTIRMA_PROTOKOLU_v1 kapsamı korunmuştur. Protokol v1, 14 Aralık 2026 tarihinde model eğitiminden ve ilk model performansı ölçümünden önce donduruldu.

## Araştırma soruları ve ölçütler

| Soru | Ölçütler | Karşılaştırma | İstatistik yöntemi | Pratik önem marjı |
|---|---|---|---|---|
| **AS1:** Şüpheli kimlik/oturum/etiket vekili özelliklerin çıkarılması performansı ve beş ML modelinin sıralamasını değiştiriyor mu? | Birincil saldırı F1 ve PR-AUC; destekleyici %1 FPR'de recall | Aynı geçerli ayrımda (A) sızıntıya elverişli özellikleri tutan kontrol/ablasyon ve (B) ana sızıntı-denetimli özellik kümesi | Ortak vektör gruplarıyla eşleştirilmiş bootstrap (%95 GA) ve Kendall tau-b | Mutlak F1 veya PR-AUC farkı ≥0,01 |
| **AS2:** Doğrulamada hedeflenen %1 ve %5 FPR eşikleri, testteki gerçek saldırı duyarlılığını ve model sıralamasını değiştiriyor mu? | Hedeflenen/gerçekleşen FPR, recall@FPR, precision ve %95 GA | Beş modelin yalnız eğitimden ayrılan doğrulamada seçilmiş, testte değişmeyen eşikleri | Eşleştirilmiş bootstrap ve Kendall tau-b | Mutlak recall farkı ≥0,02 |
| **AS3:** Benzer tespit performansı sağlayan modeller arasından CPU gecikmesi/bellek/model boyutu daha düşük bir seçenek belirlenebilir mi? | Eğitim duvar süresi, tekil/toplu CPU tahmin gecikmesi, maksimum RAM, serileştirilmiş model boyutu; işleme hızı (akış/sn) | Aynı CPU, iş parçacığı sayısı ve sabit batch; ısınma ve tekrarlı ölçümler; önce betimsel olarak yakın adaylar | Süre güven aralıkları bağımsız tekrarlar üzerinden; gerektiğinde eşleştirilmiş farklar | Mutlak F1 farkı ≤0,01 ile yakınlık; ardından kaynak göstergelerinde ≥%20 fark |

Marjlar pratik önemi tanımlar. İstatistiksel anlamlılık veya eşdeğerlik göstermez. AS3’te eşdeğerlik iddiası ayrı bir test ve önceden belirlenmiş marj gerektirir. Enerji ölçümü planlanmadı.

## Veri kapsamı ve kayıtlı bölme

[Deney ayarları](https://github.com/tunayozkahya/iomt-leakage-aware-ids/blob/protokol-v1/configs/deney.yaml) ve [özellik politikası](https://github.com/tunayozkahya/iomt-leakage-aware-ids/blob/protokol-v1/configs/ozellikler.yaml) birlikte uygulanır. CICIoMT2024 Wi-Fi/MQTT [etiket eşlemesinde](https://github.com/tunayozkahya/iomt-leakage-aware-ids/blob/protokol-v1/configs/ciciomt_labels.json) normal 0, saldırı 1’dir. Hedefler ve türevleri, saldırı ailesi, dosya adı, yol ve bölme bilgisi girdilerden dışlanır.

| CICIoMT2024 | Normal | Saldırı | Toplam |
|---|---:|---:|---:|
| Sağlayıcı eğitimi | 192.732 | 6.968.099 | 7.160.831 |
| İç eğitim | 154.186 | 5.574.472 | 5.728.658 |
| Doğrulama | 38.546 | 1.393.627 | 1.432.173 |
| Orijinal test | 37.607 | 1.576.575 | 1.614.182 |
| Test duyarlılık alt kümesi | 37.607 | 1.358.699 | 1.396.306 |

Sağlayıcının eğitim kümesi iç eğitim ve doğrulamaya ayrıldı. Duyarlılık alt kümesi orijinal testin parçasıdır. 8.775.013 kaydın 230.339’u normaldir. Saldırıların çoğunlukta olması nedeniyle doğruluk ve saldırı F1 tek başına yeterli değildir.

[Sabit bölmede](https://github.com/tunayozkahya/iomt-leakage-aware-ids/blob/protokol-v1/docs/bolme_20261214.json) IAT dışındaki 44 alanda eşit eğitim kayıtları birlikte tutuldu. Etiket ve dosya adı grup anahtarına girmedi. Gruplar sınıf içinde karıştırıldı (PCG64, tohum 11). Her sınıfta sıralamanın başından itibaren, kayıtların %20’sine en yakın toplamı veren gruplar doğrulamaya ayrıldı. Yeni bölme veya özellik seçimi yapılmaz.

WUSTL-EHMS-2020 ayrı incelenir (16.318 kayıt, 14.272 normal, 2.046 saldırı). Veri setleri birleştirilmez, aktarım iddiası yoktur. Label, Attack Category ve sıra vekili olabilecek Packet_num iki koşuldan da çıkarılır. Ana koşul ayrıca SrcMac, DstMac, SrcAddr ve DstAddr alanlarını dışlar. SrcMac sınıfları tam ayırır. Sport ve Dport için çok sayıda kategori bellek ve aşırı öğrenme riski taşır. Kodlama kararı ve bölme bu aşamada yapılmadı. Güvenilir oturumlar, yoksa ana vektör grupları korunarak yaklaşık %20 test, kalanın %20’si doğrulama için ayrılacak. Sınıf kapsamındaki eksikler bildirilecek.

## Özellikler ve NMI

- **A (kontrol)** 45 özelliği içerir.
- **B (IAT denetimli)** Zaman veya kayıt düzeni hakkında ipucu taşıyabilecek IAT’yi çıkarır (44 özellik). Başka senaryo ipuçları kalabilir.
- **C (ikincil duyarlılık)** IAT, Number ve Weight’i çıkarır (42 özellik).

B−A IAT’nin, C−B Number ve Weight’in, C−A üç alanın birlikte dışlanmasını değerlendirir. A ve B ayrı optimize edildiğinden farklar doğrudan nedensel yorumlanamaz. Tüm koşullarda psh_flag_number, Rate, Srate ve Drate korunur. İç eğitimde Rate ile Srate eşit, Drate sabittir.

[Normalleştirilmiş karşılıklı bilgi (NMI)](https://github.com/tunayozkahya/iomt-leakage-aware-ids/blob/protokol-v1/docs/nmi_20261214.json) yalnız iç eğitimde doğal logaritmayla 2I/(H(X)+H(Y)) olarak hesaplandı. Sabit sütunda NMI sıfırdır. En fazla 20 farklı değer ayrı kategorilerdir. Diğer alanlarda 20 doğrusal kantil hedeflenir. Yinelenen sınırlar birleştirilir, minimum çıkarılır, sınırdaki değer sağ aralığa atanır. Eksikler ayrı kategoridir. Sonlu olmayan değer görülmedi. En sık değerin payı ≥%99 ise düşük değişkenlik işaretlenir.

[Duyarlılık analizinde](https://github.com/tunayozkahya/iomt-leakage-aware-ids/blob/protokol-v1/docs/duyarlilik_nmi.json) aynı iç eğitim kayıtlarında önce sıfır ve sıfır dışı değerler karşılaştırıldı. İkinci yöntemde sıfır ve payı ≥%90 olan sıfır dışı değer ayrı tutuldu. Kalanlar eşit sınırlar birleştirilerek 20 doğrusal kantile ayrıldı.

| Özellik | İlk NMI | Sıfır ayrımı | Baskın değer ve kalan kantiller |
|---|---:|---:|---:|
| Number | 0,320532 | 0 | 0,548986 |
| Weight | 0,319492 | 0 | 0,548466 |
| psh_flag_number | 0,402457 | 0,294756 | 0,291131 |
| IAT | 0,042062 | 0,000062 | 0,041918 |
| HTTPS | 0 | 0,055420 | 0,082011 |
| ARP | 0 | 0,038273 | 0,064218 |

Baskın değerler kantilleri tek aralığa indirebilir. Sıfır NMI bağımsızlığı, yüksek NMI sızıntıyı kanıtlamaz. Farklı hedef veya ayrıklaştırma kullanan yayınlarla doğrudan kıyaslama ve NMI’ye göre eleme yapılmaz.

[Dadkhah vd. (2024)](https://doi.org/10.1016/j.iot.2024.101351), Bölüm 5’te (s. 12) senaryoya göre 10 veya 100 paketlik pencerelerle ortalama alındığını bildirir. Bölüm 6’daki Tablo 5 (s. 14) 39 özellik tanımlar. IAT (36) pencere içindeki ardışık paketler arası ortalama süre, Number (37) toplam paket sayısıdır. Number senaryoya özgü pencere boyutunu yansıtabilir. CSV’deki Weight tabloda yoktur. Sınıfla ilişkisi gözlense de üretim formülü doğrulanamadı.

## Sayısal eşitlik ve test kullanım sınırı

[4 Aralık metinsel denetiminde](cakisma_raporu.md) 45 alanda 195 ortak vektör, 361 eğitim ve 357 test kaydı bulundu. [Sayısal denetimde](https://github.com/tunayozkahya/iomt-leakage-aware-ids/blob/protokol-v1/docs/duyarlilik_overlap.json) sonlu float64 değerler tam eşitlikle karşılaştırıldı. İşaretli sıfırlar eşitlendi ve BLAKE2b-128 eşleşmeleri tüm ilgili alanlarda doğrulandı. Eğitimde 45 alanda 7.155.712 benzersiz vektör ve metinsel yöntemle aynı sayıda ek tekrar (5.119) bulundu. IAT çıkarılınca 2.653.205 ilave tekrar oluştu.

44 ve [42 özellikli denetimlerde](https://github.com/tunayozkahya/iomt-leakage-aware-ids/blob/protokol-v1/docs/kosul_c_42.json) eğitimde 4.502.507 grup (3.616.687 iç eğitim, 885.820 doğrulama) ve 2.658.324 ek tekrar bulundu. Karma ikili etiketli grup veya bölmeler arasında ortak vektör yoktu. C için mevcut bölme korundu. Cihaz ve oturum bağımsızlığı doğrulanamadı.

Her iki denetimde de testteki 890.156 benzersiz vektörün 1.801’i sağlayıcı eğitiminde de görüldü. Etkilenen 658.515 eğitim ve 217.876 test kaydının tümü saldırıdır. Birincil değerlendirme orijinal testin tamamını kullanır. Tam bağımsızlık varsayılmaz.

Duyarlılık analizinde sağlayıcı eğitimiyle eşleşen kayıtlar dışlanır. A/B için 44, A/C ve B/C için 42 alanla hesaplanan maskeler aynı kayıtları tutar. Kaynak manifesti sırasındaki maskelerin SHA-256 değerleri ayarlardan doğrulanır. Kayıt silinmez. Sınıf bileşimi değiştiğinden fark yalnız çakışmaya bağlanamaz.

Test yalnız bütünlük denetiminde kullanıldı. Tüm seçim ve eşikler sabitlendikten sonra test bir kez puanlanır. Alt kümede aynı skorlar kullanılır. Testte özellik, model veya eşik seçimi, eğitim, yeniden eğitim ve erken durdurma yasaktır. Olumsuz ve başarısız sonuçlar da raporlanır.

## Ön işleme ve karar eşikleri

Ön işleme yalnız iç eğitimde bir kez öğrenilir. Doğrulama ve teste aynı dönüşümler parçalar halinde uygulanır. Onaylı sütunların sırası ve türleri korunur. Sonlu olmayan değerler iç eğitim medyanıyla doldurulur. Tamamen eksik sütunda işlem durur. Yalnız lojistik regresyonda eğitim ortalaması ve popülasyon standart sapmasıyla ölçekleme yapılır (sabit sütunda bölen 1). WUSTL kategorileri eğitim sözlüğüyle gösterge sütunlarına dönüştürülür. Eksik ve bilinmeyenler ortak ek kategoriye alınır.

Ön işleme ve model içi float32 dahil her tür dönüşümü sonrası bölmeler arası eşitlikler denetlenir. Girdi temsili doğrulanamazsa veya iç eğitimle doğrulama çakışırsa deney durdurulur ve gerekçe kaydedilir. Testteki ek eşleşmeler maske ve kararlar değiştirilmeden bildirilir.

Skor ≥ eşik ise sınıf saldırıdır. FPR = FP/(FP+TN). Doğrulamadaki farklı sonlu skorlar ve hiçbir kaydı seçmeyen +∞ adaydır. Eşit skorlar ayrılmaz. Bir sınıf eksikse veya skor geçersizse seçim durur. FP ≤ ⌊hedef × normal sayısı⌋ koşulunda sırasıyla en yüksek saldırı duyarlılığı, en düşük FPR ve en büyük eşik seçilir. 38.546 normal kayıtta %1 için 385, %5 için 1.927 yanlış alarma izin verilir. 2.000 normal kaydın altında %1 sonucu güven aralığıyla keşifsel olarak sunulur. Testte hedef aşımı aynen raporlanır.

## Model seçimi ve kaynak bütçesi

Lojistik regresyon, Random Forest, XGBoost, LightGBM ve CatBoost için [arama alanlarından](https://github.com/tunayozkahya/iomt-leakage-aware-ids/blob/protokol-v1/configs/model_arama.yaml) model başına 20 farklı kombinasyon seçilir. Her modelde sıralı Kartezyen çarpım PCG64 (tohum 11) ile karıştırılır. İlk 20 aday A ve B’de aynı bölmede, tam veriyle ve erken durdurma olmadan denenir. Random Forest’ın kendi örnekleme oranı model parametresidir.

200 arama eğitiminden sonra A ve B kazananları 11, 23, 47, 71, 101 tohumlarıyla yeniden eğitilir (50 tekrar). C, ayrı arama yapmadan B’nin hiperparametrelerini kullanır (25 tekrar). Toplam bütçe 275 eğitimdir. B kazananı yoksa C sonucu eksiktir. Her nihai model yalnız iç eğitimde öğrenir ve kendi doğrulama skorlarıyla eşiklerini sabitler. Aynı doğrulamada model ve eşik seçimi iyimserlik yaratabilir.

Düşük yanlış alarm hedefi için doğrulamada Recall@%1 FPR en yüksek aday seçilir. Eşitlikte yüksek Average Precision (AP), ardından küçük deneme numarası tercih edilir. AP, duyarlılık artışlarını sağ uç kesinliğiyle ağırlıklandırır. PR-AUC, eşit skorları birlikte değerlendirerek (duyarlılık 0, kesinlik 1) noktasından başlayan eğrinin trapez alanını ölçer. İki ölçüt ayrı raporlanır.

Tüm modeller aynı CPU’da toplam dört iş parçacığıyla sırayla eğitilir. 32 GiB RAM bulunan sistemde her eğitim için süreç ağacının bellek sınırı 24 GiB, süre sınırı 120 dakikadır. GPU ve iç içe paralellik kullanılmaz. Kaynak sınırları eğitim öncesinde ve sırasında denetlenir. Doğrulanamazsa eğitim başlatılmaz.

Bellek veya süre aşımı, hata, geçersiz skor ve yakınsamama (lojistik regresyonda ConvergenceWarning dahil) başarısızlık olarak kaydedilir. Bu denemeler seçilemez, bütçeden düşer ve yenilenmez. Geçerli aday yoksa sonuç eksik bildirilir. Eksik nihai tekrarlar tamamlanmaz. Beş eşleşmeden azı yalnız betimsel sunulur.

## Ölçüm ve istatistik

AS1’de saldırı F1 skoru doğrulamada seçilen %1 FPR eşiğinde, PR-AUC tüm eğride hesaplanır. AS2’de iki sabit eşik için gerçekleşen FPR, yanlış alarm ve normal kayıt sayıları, her iki sınıfın duyarlılığı ve kesinliği raporlanır. Normal sınıf kesinliği TN/(TN+FN) olarak hesaplanır. Tanımsız paydalar eksik gösterilir. AS3’te aynı CPU üzerinde eğitim süresi, tepe RAM kullanımı ve model boyutu (bayt) ölçülür. Ön işleme dahil 1 ve 128 kayıtlık tahminlerde 5 ısınma turundan sonra 20 ölçüm yapılır. Gecikmenin medyanı ve 95. yüzdeliği ile saniyedeki akış sayısı bildirilir. Süre değişkenliği ayrı süreç tekrarlarıyla betimlenir. Yakın F1 istatistiksel eşdeğerlik göstermez.

AS1’de B−A, AS2’de %5−%1 farkları aynı tohumda eşleştirilip ortalanır. Her tohumun sonucu, aritmetik ortalama ve örnek standart sapması verilir. Beş tohum aynı bölmenin tekrarlarıdır.

A/B için 44, C içeren karşılaştırmalarda 42 alanlı G vektör grubundan yerine koyarak G grup çekilir. Aynı grup çoklukları tüm model, koşul, eşik ve tohumlarda uygulanır. Sabit skor ve eşiklerle ölçütler ve ortalama fark yeniden hesaplanır. PR-AUC için azalan skor sırasındaki eşit skor bloklarında ağırlıklı TP ve FP biriktirilir. Sıfır ağırlıklı bloklar atlanır.

Tohum 11 ile 1.000 geçerli eşleştirilmiş grup bootstrap tekrarının %2,5 ve %97,5 yüzdelikleri %95 güven aralığını verir. Tek sınıflı çekiliş tüm koşullarda reddedilip yenilenir. 10.000 çekilişte hedef sağlanamazsa aralık verilmez. Geçerli ve reddedilen sayılar bildirilir. Cihaz, oturum ve zaman bağımlılıkları tam kapsanmaz.

AS1 için F1 ve PR-AUC, AS2 için recall ortalamalarından ayrı azalan model sıralamaları oluşturulur. Bağlar korunarak Kendall tau-b kullanılır. Tüm değerler eşitse katsayı tanımsızdır. Marjlar tablodaki gibidir. Aralıklar betimseldir, çoklu karşılaştırmalardan kesin üstünlük iddiası çıkarılmaz.

## Sürüm yönetimi

Protokol, kod ve ayarlar `protokol-v1` etiketiyle aynı commit’te sabitlendi. Bilimsel değişiklikler tarih ve gerekçeleriyle yeni sürümde kaydedilir. Etiket ve geçmiş değiştirilmez.
