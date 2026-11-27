# Çakışma ve sızıntı ön denetimi — 27 Kasım 2026

**Veri kaynağı:** Resmî kaynaktan edinilen dosyalar için yerel indirme envanteri ve veri inceleme raporları. Ham CSV dosyaları bu GitHub deposunda bulunmaz; burada bildirilen sayılar depo içinde yeniden hesaplanmamıştır. **Denetim bulguları ile model performansı birbirinden ayrılmıştır.**

## CICIoMT2024 Wi-Fi/MQTT: resmî sağlayıcı bölmesi

| İnceleme | Sonuç | Yorum |
|---|---:|---|
| Train CSV | 51 | Özgün saldırı senaryosu ve parçalı dosya adları korunmuş |
| Test CSV | 21 | Tam envanter |
| Train satırı | 7.160.831 | Normal 192.732; saldırı 6.968.099 |
| Test satırı | 1.614.182 | Normal 37.607; saldırı 1.576.575 |
| Train–test ortak **benzersiz** özellik satırı | **195** | `Recon-Port_Scan` içinde |
| Ortak özelliklere karşılık gelen **test** satırı | **357** | Testin yaklaşık %0,0221'i |
| Normal/saldırı etiket çelişkisi | 0 | Raporlanan ikili sınıf karşılaştırması |
| Test bölmesinde fazladan tekrarlı özellik satırı | 2.065 | Ön incelemede; test dosyalarının SHA-256'sı yeni kaynaklarla aynı |
| Train bölmesi içi fazladan tekrarlı satır | 5.119 | Toplam 7.160.831; benzersiz 7.155.712 |
| Ortak özelliklere karşılık gelen eğitim satırı | 361 | Eğitimin yaklaşık %0,0050'ı |
| Ortak oturum veya cihaz | **Ölçülemedi** | CSV'de oturum/cihaz/IP/MAC bilgisi yok |

**Bilimsel anlam:** Birebir satır kesişimi düşük oranda da olsa mevcut. Bu, sağlayıcının iki bölmesinin %100 kayıt-bağımsız olmadığını gösterir. Kimlik ve oturum sızıntısını dışlamaz; model skorlarının bundan dolayı ne kadar şiştiği **henüz bilinmiyor**. `Recon-Port_Scan` içindeki çakışmaların nasıl temizleneceği ya da kontrol koşulunda tutulacağı testten önce belirlenmelidir.

## WUSTL-EHMS-2020: kimlik tabanlı etiket vekili

Ham dosya 16.318 satırdır; 14.272 normal ve 2.046 saldırı kaydı içerir. Raporlanan `SrcMac` çapraz tablosu **iki farklı MAC değerinin etiket sınıfıyla birebir örtüştüğünü** göstermektedir. Yani yalnız bu özellik etiket tahmininde doğrudan kestirme sunabilir. `Sport` da çok yüksek benzersizlik ve sınıflar arası ayrışma nedeniyle vekil kimlik özelliği olarak denetlenmelidir. WUSTL tek CSV'dir; eğitim/test ayrımı olmadığı için **gruplar arası çakışma sonucu henüz yoktur**.

## Önlem ve deney sınırı

1. CICIoMT2024'te orijinal train/test bölmeleri ham dosyada korunur; satır çakışması açıkça raporlanır. Modelden önce kullanılacak herhangi bir farklı bölme/tasfiye yaklaşımı test sonuçları görülmeden belirlenir.
2. WUSTL kimlik alanları mevcut AS1 protokolü çerçevesinde değerlendirilir; bu belge yeni özellik dışlama kararı oluşturmaz.
3. Her iki sette test dönüştürücüleri yalnız **eğitim** üzerinden öğrenilir; doğrulama eğitimden ayrılır. Test için eşik veya hiperparametre ayarlanmaz.
4. Oturum/cihaz düzeyinde doğrulama ancak ilgili kimlik alanları bulunan ham veri/metadata ile yapılabilir; CSV'de bu alanların bulunmamasına rağmen 'oturum çakışması yok' denmez.
5. Bunlar **model sonucu değil veri kalitesi bulguları** olup AS1–AS3 araştırma sorularının cevapları değildir.

## CICIoMT2024 yöntemi

Kaynak betik başlıktan sonraki boş olmayan satırların baş/son boşluklarını `strip()` ile kaldırır ve satır baytlarını 128 bit BLAKE2b ile hash'ler. Sayısal dönüşüm yapmaz: `1` ve `1.0` aynı sayılmaz. Raporlanan ortaklık hash eşitliğine dayanır; ayrı bir ham satır eşitliği doğrulaması yapılmaz. Bu yöntem depodaki `01_veri_denetimi.py` betiğinin kanonik sütun/JSON/SHA-256 yöntemiyle aynı değildir; 195 bulgusu o betikle üretilmiş gibi sunulmamalıdır.

- Ortak benzersiz vektör: 195; testte 357/1.614.182 (%0,0221), eğitimde 361/7.160.831 (%0,0050) kayıt.
- Aile içi ortaklıkların tamamı Recon-Port_Scan'dadır; test ailesindeki 357/22.622 kayıt yaklaşık %1,58'dir. Diğer 18 ailenin kendi eğitim/test karşılaştırmalarında ortaklık 0'dır.
- Eğitim/test ek tekrarları sırasıyla 5.119/2.065'tir; bu sayılar benzersiz kaydın üzerindeki fazlalığı sayar.
- Benign_train–Attack_test, Attack_train–Benign_test ve her bölmenin kendi Benign–Attack karşılaştırmalarında ortak hash 0'dır. Bu yalnız ikili etiket çelişkisi kontrolüdür; bütün saldırı aileleri arasında çelişki olmadığını tek başına göstermez.
- Eksik/NaN/Inf kontrolü virgül boşlukları ve `nan`/`inf` metinlerini tarar; tam sayısal doğrulama değildir. “Bozuk veri kesinlikle yok” iddiasına genişletilmez.
- Cihaz/oturum ayrışması ölçülmedi. Ham PCAP veya güvenilir ek cihaz/oturum metaverisi gerekir; kimlik sütunu yokluğu sızıntı yokluğu değildir.

195 ortak vektör için silme veya yeni bölme kararı uygulanmadı. Model eğitimi yapılmamıştır; nihai protokol kararları kesinleşmemiştir.

## WUSTL yöntemi

Kaynak betik CSV ayrıştırır; tam satırları ve `Attack Category`/`Label` dışındaki özellik tuple'larını ayrı sayar. `SrcMac` değer kümeleri etiket bazında ayrıdır (her sınıfta bir değer, kesişim 0). Bu dosyaya özgü doğrudan etiket vekili riski [veri kartında](veri_karti.md) kaydedildi; ham adresler aktarılmadı.

## Yerel kaynakların SHA-256 kimlikleri

Bu hash'ler dayanak rapor/kod sürümünü tanımlar; indirme kaynağının bağımsız doğrulaması değildir.

| Kaynak (BIL718_Veri_Hazirlama altında) | SHA-256 |
|---|---|
| `reports/veri_karti.md` | `5fc0b82fa753cd0ab7d6bf86529e6358afb9cdb66b723938d21ee1892b343006` |
| `reports/cakisma_raporu.md` | `adb7510cabb834c04c887a098ba8aac00bf67afd38ff369d6ed4d518a4b159fe` |
| `reports/ciciomt2024_official_72_full_stats.json` | `d6cd73881834676d707bd3ab556297e8f8cd811e55ae409c1852d6b47d129f2a` |
| `reports/wustl_ehms_2020_stats.json` | `3f7253663c6522e0f7c5da6287b479ebdd1239b1878b06a099168e5ee9d6ee9e` |
| `scripts/organize_and_verify_72.py` | `797f4384829b129295bc3b9d4ade2ad3ce2c8f06a83533184a8fa2ea646de929` |
| `scripts/analyze_wustl.py` | `dad99853c3b096f455edd71930d90ae03aef58103009f6baa335c028e50081dc` |
