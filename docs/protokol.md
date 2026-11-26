# Deney Protokolü v0.1 — TEST ÖNCESİ TASLAK

**Temel protokol korunur:** `Proje Önerisi.docx` ve `ANA_ARASTIRMA_PROTOKOLU_v1` kapsamı. Bu dosya kararları görünürleştirir; henüz `protokol-v1` etiketiyle dondurulmamıştır.

## AS1 – Veri sızıntısı denetimi
**Soru:** Şüpheli kimlik/oturum/etiket vekili özelliklerin çıkarılması performansı ve beş ML modelinin sıralamasını değiştiriyor mu?

- Koşullar: (A) sızıntıya elverişli özellikleri tutan yalnızca kontrol/ablasyon koşulu, (B) ana sızıntı-denetimli özellik kümesi.
- Birincil ölçütler: saldırı F1, PR-AUC; %1 FPR'de recall destekleyici. Bütün modeller aynı geçerli ayrımda sınanır.
- İstatistik: aynı test birimleri için eşleştirilmiş bootstrap %95 GA; bağımlı kayıtlar için cihaz/oturum bootstrap; model sıralaması için Kendall tau.
- Önerilen pratik anlamlılık: mutlak F1 farkı >= 0,01 veya PR-AUC farkı >= 0,01. Bunlar bilimsel eşik değil, **test öncesi karar kuralı adaylarıdır**.

## AS2 – Düşük yanlış pozitif oranı
**Soru:** Doğrulamada hedeflenen %1 ve %5 FPR eşikleri, testteki gerçek saldırı duyarlılığını ve model sıralamasını değiştiriyor mu?

- Her modelin eşikleri yalnız eğitimden türetilen doğrulama kümesinde seçilir ve saklanır.
- Testte bu eşikler değiştirilmez; hedeflenen/gerçekleşen FPR, recall@FPR, precision ve 95% GA raporlanır.
- Normal doğrulama satırı 2.000'in altında ise %1 hedefi **birincil kesin iddia** olarak sunulmaz; duyarlılık/GA ile keşif analizi raporlanır. Bu eşik onay bekleyen ön karardır.
- İstatistik: eşleştirilmiş bootstrap ve Kendall tau; >= 0,02 mutlak recall farkı aday pratik önem eşiği.

## AS3 – Kaynak verimliliği
**Soru:** Benzer tespit performansı sağlayan modeller arasından CPU gecikmesi/bellek/model boyutu daha düşük bir seçenek belirlenebilir mi?

- Ölçütler: eğitim duvar süresi, tek/batch CPU tahmin gecikmesi, maksimum RAM, serileştirilmiş model boyutu.
- Aynı CPU ve iş parçacığı sayısı; sabit batch; ısınma ve tekrarlanan ölçümler.
- Karşılaştırma: öncelikle mutlak F1 farkı 0,01’i aşmayan **betimsel olarak yakın** adaylar. Bu ölçüt tek başına istatistiksel eşdeğerlik kanıtı değildir; eşdeğerlik iddiası kurulacaksa ayrı test ve önceden belirlenmiş marj gerekir. Ardından kaynak göstergelerindeki oransal fark (aday önem eşiği: >= %20).
- Süre güven aralıkları bağımsız tekrarlar üzerinden raporlanır; gerekirse eşleştirilmiş farklar.

## Kesinleşmiş değişmez ilkeler
1. CICIoMT2024: Birincil Wi-Fi/MQTT CSV; resmi train/test öncelikle denetlenir. Oturum çakışması varsa grup bazlı alternatif koşul testten önce tasarlanır.
2. WUSTL-EHMS-2020: Ayrı ikincil analiz; veri setleri birleştirilmez ve doğrudan cross-dataset transfer yapılmış gibi sunulmaz.
3. Beş model: LR, RF, XGBoost, LightGBM, CatBoost. Derin öğrenme deney kapsamına girmez.
4. Eksik veri, ölçekleme, kodlama ve özellik seçimi eğitim verisinden öğrenilir; test verisi **asla** ayar seçimi/özellik seçimi için kullanılmaz.
5. İkili görev: Normal/Benign = 0; gerçek saldırı etiketleri = 1. Kesin etiket dönüşümü `docs/veri_karti.md`'ye eklenecektir.
6. Sızıntı alanları yalnız MAC değil; IP, oturum, cihaz, yakalama zamanı ve test düzenini ele veren vekiller açısından denetlenir.
7. Tek/çok sınıflı görevler, protokoller ve farklı veri setleri birbirine karıştırılmaz.
8. Başarısız/olumsuz deneyler dahil bütün test sonuçları raporlanır; deney sonrası eşik oynanmaz.

## Veri incesi ve protokolü dondurma kapısı
- Dosyalar, lisans, boyut, SHA-256, etiketler, normal sayısı, tekrarlar ve train/test satır/oturum örtüşmesi belgeye girilir.
- Model arama alanları ve bütçeler, en az 5 tohum, kıstaslar ve istatistiksel yöntem yazılıp gözden geçirilir.
- **Henüz gerçekleştirilmedi:** gerçek veri denetimi, eğitim, bağımsız test, deneysel sonuçlar.
- İlk bağımsız test ölçümünden önce `configs/deney.yaml` + `docs/protokol.md` commit edilip `protokol-v1` Git etiketi oluşturulur.
