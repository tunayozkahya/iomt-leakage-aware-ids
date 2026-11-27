# Çakışma denetimi — kaynak ve yorum sınırları

27 Kasım 2026'da veri hazırlama raporlarının Markdown özetleri, `ciciomt2024_official_72_full_stats.json`, `wustl_ehms_2020_stats.json`, `scripts/organize_and_verify_72.py` ve `scripts/analyze_wustl.py` incelendi. JSON içindeki dosya sayıları, dosya bazlı satır toplamları ve aile çakışmaları tutarlıdır. Bu kontrol, ham verinin bağımsız yeniden analizi değildir. Ham raporlar adres/yerel yol içerebildiğinden depoya kopyalanmadı.

## CICIoMT2024 yöntemi

Kaynak betik başlıktan sonraki boş olmayan satırların baş/son boşluklarını `strip()` ile kaldırır ve satır baytlarını 128 bit BLAKE2b ile hash'ler. Sayısal dönüşüm yapmaz: `1` ve `1.0` aynı sayılmaz. Raporlanan ortaklık hash eşitliğine dayanır; ayrı bir ham satır eşitliği doğrulaması yapılmaz. Bu yöntem depodaki `01_veri_denetimi.py` betiğinin kanonik sütun/JSON/SHA-256 yöntemiyle aynı değildir; 195 bulgusu o betikle üretilmiş gibi sunulmamalıdır.

- Ortak benzersiz vektör: 195; testte 357/1.614.182 (%0,0221), eğitimde 361/7.160.831 (%0,0050) kayıt.
- Aile içi ortaklıkların tamamı Recon-Port_Scan'dadır; test ailesindeki 357/22.622 kayıt yaklaşık %1,58'dir. Diğer 18 ailenin kendi eğitim/test karşılaştırmalarında ortaklık 0'dır.
- Eğitim/test ek tekrarları sırasıyla 5.119/2.065'tir; bu sayılar benzersiz kaydın üzerindeki fazlalığı sayar.
- Benign_train–Attack_test, Attack_train–Benign_test ve her bölmenin kendi Benign–Attack karşılaştırmalarında ortak hash 0'dır. Bu yalnız ikili etiket çelişkisi kontrolüdür; bütün saldırı aileleri arasında çelişki olmadığını tek başına göstermez.
- Eksik/NaN/Inf kontrolü virgül boşlukları ve `nan`/`inf` metinlerini tarar; tam sayısal doğrulama değildir. “Bozuk veri kesinlikle yok” iddiasına genişletilmez.
- Cihaz/oturum ayrışması ölçülmedi. Ham PCAP veya güvenilir ek cihaz/oturum metaverisi gerekir; kimlik sütunu yokluğu sızıntı yokluğu değildir.

195 ortak vektör için silme veya yeni bölme kararı uygulanmadı. Model eğitimi ve nihai protokol kararları bu teslimin dışındadır.

## WUSTL yöntemi

Kaynak betik CSV ayrıştırır; tam satırları ve `Attack Category`/`Label` dışındaki özellik tuple'larını ayrı sayar. `SrcMac` değer kümeleri etiket bazında ayrıdır (her sınıfta bir değer, kesişim 0). Bu dosyaya özgü doğrudan etiket vekili riski [veri kartında](veri_karti.md) kaydedildi; ham adresler aktarılmadı.

## İncelenen yerel kaynakların SHA-256 kimlikleri

Bu hash'ler inceleme sırasında okunan rapor/kod sürümünü tanımlar; indirme kaynağının bağımsız doğrulaması değildir.

| Kaynak (BIL718_Veri_Hazirlama altında) | SHA-256 |
|---|---|
| `reports/veri_karti.md` | `5fc0b82fa753cd0ab7d6bf86529e6358afb9cdb66b723938d21ee1892b343006` |
| `reports/cakisma_raporu.md` | `adb7510cabb834c04c887a098ba8aac00bf67afd38ff369d6ed4d518a4b159fe` |
| `reports/ciciomt2024_official_72_full_stats.json` | `d6cd73881834676d707bd3ab556297e8f8cd811e55ae409c1852d6b47d129f2a` |
| `reports/wustl_ehms_2020_stats.json` | `3f7253663c6522e0f7c5da6287b479ebdd1239b1878b06a099168e5ee9d6ee9e` |
| `scripts/organize_and_verify_72.py` | `797f4384829b129295bc3b9d4ade2ad3ce2c8f06a83533184a8fa2ea646de929` |
| `scripts/analyze_wustl.py` | `dad99853c3b096f455edd71930d90ae03aef58103009f6baa335c028e50081dc` |
