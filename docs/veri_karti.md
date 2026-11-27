# Gerçek veri kartı — BİL718 IoMT saldırı tespiti

**Durum:** 27 Kasım 2026 tarihli yerel dosya indirme ve veri inceleme kayıtlarından derlenmiş ön denetim. Sayılar yerel analiz raporlarından aktarılmıştır; ham CSV dosyaları bu depoda bulunmadığından bu sürümde 8,8 milyon kayıt yeniden taranmamıştır. Model eğitimi veya kilitli test ölçümü henüz yapılmamıştır.

## Veri setlerinin rolü ve kapsamı

| Alan | CICIoMT2024 — Wi-Fi/MQTT | WUSTL-EHMS-2020 |
|---|---|---|
| Çalışmada rol | Birincil veri seti | **Ayrı** ikincil analiz; iki veri seti birleştirilmez |
| Resmî bilgi | <https://www.unb.ca/cic/datasets/iomt-dataset-2024.html> | <https://www.cs.wustl.edu/~jain/ehms/index.html> |
| Ham veri edinme | Erişim/kayıt gerektiren <https://cicresearch.ca/IOTDataset/CICIoMT2024/> | <https://www.cse.wustl.edu/~jain/ehms/ftp/wustl-ehms-2020_with_attacks_categories.csv> |
| Kullanılan bölüm | `WiFI_and_MQTT/attacks/CSV/train` ve `test` (profiling, Bluetooth, PCAP hariç) | `wustl-ehms-2020_with_attacks_categories.csv` |
| Sağlayıcı bölmesi | **51 train + 21 test** CSV; bozulmadan korunur | Tek CSV; ayrı eğitim/doğrulama/test bölmeleri henüz kesinleşmedi |
| Dosya boyutu | **2.277.424.418 bayt** (~2,12 GiB) | **3.946.888 bayt** |
| Ham kayıt sayısı | **8.775.013** | **16.318** |
| Sütun sayısı | Dosya başına **45 sayısal özellik**, dosya içinde `Label` sütunu yok | **45 sütun**, etiket `Label` ve saldırı türü bilgisi |
| Kaynak bütünlüğü | 72/72 dosya envanter/boyut/başlık kontrolü; 0 bildirilen bozuk dosya | İndirme sırasında boyut/SHA-256 kontrolü |
| Lisans/yeniden dağıtım | Ham veriler GitHub'da paylaşılmaz; sağlayıcının kullanım koşulları kontrol edilir | Ham veri GitHub'da paylaşılmaz; sağlayıcının kullanım koşulları kontrol edilir |

## CICIoMT2024: dosyalar, etiketler ve dağılım

Özgün CSV'de sınıf etiketi sütunu yoktur. **İkili görev için** `Benign_...` dosyaları `0 = normal`, diğer resmî saldırı-senaryosu dosyaları `1 = saldırı` olarak yorumlanır. Etiketin dosya adından türetilmesi dosya–sınıf eşleştirmesinin ayrıca doğrulanmasını gerektirir. Çok parçalı dosyalar (`ICMP1…8`, `UDP1…8` vb.) ayrı bağımsız sınıflar olarak değerlendirilmemelidir.

| Bölme | CSV dosyası | Toplam satır | Normal | Saldırı |
|---|---:|---:|---:|---:|
| Sağlayıcı train | 51 | 7.160.831 | **192.732** | 6.968.099 |
| Sağlayıcı test | 21 | 1.614.182 | **37.607** | 1.576.575 |
| **Toplam** | **72** | **8.775.013** | **230.339** | **8.544.674** |

**Bütünlük kaydı:** 72 CSV'nin özgün adı, bölmesi, boyutu ve SHA-256 değeri yerel `ciciomt2024_official_72_full_stats.json` kaydındadır; bu depoda ayrı bir TSV manifesti bulunmaz. Kaynak kayıtların sürüm hash'leri [çakışma raporunda](cakisma_raporu.md) korunur. 51 eğitim dosyası toplam **1.864.515.482**, 21 test dosyası **412.908.936** bayttır. Önceden indirilmiş 25 dosyanın yeni indirilen karşılıklarıyla SHA-256 eşleşmesi **25/25**; fark **0**. Kaynak CSV'lerde eksik/NaN/Inf satır sayısı raporda **0** olarak bildirilmiştir.

### Tekrarlı kayıt ve sağlayıcı bölmesinin bağımsızlığı

- **Eğitim/test arasında ortak benzersiz özellik satırı:** **195**.
- **Test tarafında bu ortak özellikleri taşıyan toplam satır sayısı:** **357** (**1.614.182 test satırının yaklaşık %0,0221'i**). Bu iki sayı birbirinin yerine kullanılmamalıdır.
- Çakışma raporuna göre bu örnekler **`Recon-Port_Scan`** saldırı türündedir.
- **Normal–saldırı etiket çelişkisi:** bildirilen **0**.
- Bölme içindeki fazladan tekrar sayısı eğitimde **5.119**, testte **2.065**; benzersiz satır sayıları sırasıyla **7.155.712** ve **1.612.117** olarak raporlanmıştır.
- Ortak 195 vektör eğitimde **361** kayda karşılık gelir (%0,0050). Bu sayı benzersiz vektör sayısından ayrıdır.
- **Oturum, cihaz, IP/MAC ve zaman damgası çakışmaları CSV'den doğrulanamaz:** 45 özellik içinde bu kimlik alanları bulunmamaktadır. Ham PCAP/metadata olmadan oturum ve cihaz bağımsızlığı iddia edilmez.

Bu bulgular sağlayıcının train/test ayrımının satır düzeyinde tümüyle ayrık olmadığını göstermektedir. Bunun model performansını ne kadar etkilediği **henüz ölçülmedi**. Detaylar [`docs/cakisma_raporu.md`](cakisma_raporu.md) dosyasındadır.

## WUSTL-EHMS-2020: özgün tek CSV

- **Dosya:** `wustl-ehms-2020_with_attacks_categories.csv`
- **SHA-256:** `8359da96154fa60247df9d75e52d232077acb9886c09c36de2a0aaaee6cf2c25`
- **Boyut:** 3.946.888 bayt; **16.318 satır**, 45 sütun; bildirilen eksik değer **0**, birebir/özellik tekrarı **0**.
- **Normal (`Label=0`): 14.272 (%87,46)**.
- **Saldırı (`Label=1`): 2.046 (%12,54)**; bunun **1.124'ü Spoofing**, **922'si Data Alteration**.
- **Kritik etiket vekili:** `SrcMac` yalnızca iki benzersiz değer içerir; yerel sınıf çapraz tablosuna göre değerlerden biri yalnız normal, diğeri yalnız saldırı örneklerinde gözlenmiştir. Bu, **çok güçlü bir etiket sızıntısı riski** oluşturur. Bu gözlem dosyaya özgüdür; yeni trafik için genelleme kanıtı değildir. Kimlik alanlarının ele alınması mevcut AS1 protokolüne tabidir; burada yeni özellik dışlama kararı alınmaz.
- `Sport` 16.314 farklı değere sahip olup bildirilen dağılımda sınıflar arası ortak değer gözlenmemiştir; birincil analize almadan önce olası kimlik vekili işlevi denetlenmelidir.
- `SrcAddr`, `DstAddr`, `Dport`, `DstMac`, `Dir`, `SrcGap`, `DstGap` alanları raporda sabit (tek değerli) olarak saptanmıştır; kesin özellik dışlama kararı ön işleme protokolünde belgelenir.
- **Bölme durumu:** Ham kaynağın tek CSV olması nedeniyle bağımsız train/validation/test bölmeleri oluşturulmamıştır; bu veriye ait **eğitim–test çakışması 0** diye bir sonuç verilmez.

`Label` ve `Attack Category` hedef bilgisi taşır ve model girdisi olmamalıdır. Etiket sütunları dışındaki özelliklerde bildirilen çelişkili vektör sayısı 0'dır. Ham MAC/IP değerleri yayımlanmaz.

## Düşük FPR çalışması için verinin elverişliliği

CICIoMT2024'te sağlayıcının **train** dosyasında 192.732 normal, **test** dosyasında 37.607 normal satır bildirilmiştir. Bu sayılar **doğrulama bölümündeki** normal örnek sayısı değildir; o bölüm henüz eğitimden ayrılmadı. Dolayısıyla %1 FPR eşiğinin kararlılığına ilişkin kesin hüküm verilemez. WUSTL'deki 14.272 normal kayıt da bölme öncesi toplamdır. `docs/protokol.md` içindeki aday asgari normal sayısı ve %1/%5 FPR eşik kuralları test sonuçları görülmeden değerlendirilmelidir.

## Yeniden üretilebilirlik ve mahremiyet

1. Ham veri denetim bulgularının kaynakları, yerel `BIL718_Veri_Hazirlama/reports/` dizinindeki JSON istatistikleri, CSV envanterleri ve raporlardır. Kaynak analiz betikleri ve ara çıktılar bu depo sürümüne henüz eklenmediğinden tüm bulguların bu depodan tek komutla bağımsız üretilebilir olduğu iddia edilmez.
2. WUSTL dosya hash'i ile dayanak rapor/kod SHA-256 kayıtları bu depoda saklanır; 72 CSV'nin dosya bazlı manifesti yerel kaynak kayıtlardadır; **ham CSV, PCAP, oturum çerezi, giriş bilgisi, kişisel veri veya yayınevi PDF'leri GitHub'a yüklenmez**.
3. Mevcut `scripts/01_veri_denetimi.py` etiket sütunu gerektirir; dosya adından etiketleme kipi veya ayrı dosya bütünlüğü betiği bu sürümde yoktur. Yerel kaynak analizinin tüm sonuçlarını tek komutla yeniden üretme iddiası kurulmaz.
4. **Hiçbir model eğitilmemiş**, test performansı raporlanmamış, deney protokolü henüz `protokol-v1` etiketiyle dondurulmamıştır.
