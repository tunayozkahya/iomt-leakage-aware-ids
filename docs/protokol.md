# Deney Protokolü v0.1 — TEST ÖNCESİ TASLAK

**Temel protokol korunur:** `Proje Önerisi.docx` ve `ANA_ARASTIRMA_PROTOKOLU_v1` kapsamı. Bu dosya kararları görünürleştirir; henüz `protokol-v1` etiketiyle dondurulmamıştır.

## AS1–AS3 birleşik araştırma soruları tablosu

| Soru | Ölçütler | Karşılaştırma | İstatistik yöntemi | Aday pratik önem marjı |
|---|---|---|---|---|
| **AS1:** Şüpheli kimlik/oturum/etiket vekili özelliklerin çıkarılması performansı ve beş ML modelinin sıralamasını değiştiriyor mu? | Birincil saldırı F1 ve PR-AUC; destekleyici %1 FPR'de recall | Aynı geçerli ayrımda (A) sızıntıya elverişli özellikleri tutan kontrol/ablasyon ve (B) ana sızıntı-denetimli özellik kümesi | Aynı test birimlerinde eşleştirilmiş bootstrap %95 GA; bağımlı kayıtlarda cihaz/oturum bootstrap; sıralamada Kendall tau | Mutlak F1 veya PR-AUC farkı ≥0,01 |
| **AS2:** Doğrulamada hedeflenen %1 ve %5 FPR eşikleri, testteki gerçek saldırı duyarlılığını ve model sıralamasını değiştiriyor mu? | Hedeflenen/gerçekleşen FPR, recall@FPR, precision ve %95 GA | Beş modelin yalnız eğitimden ayrılan doğrulamada seçilmiş, testte değişmeyen eşikleri | Eşleştirilmiş bootstrap ve Kendall tau | Mutlak recall farkı ≥0,02 |
| **AS3:** Benzer tespit performansı sağlayan modeller arasından CPU gecikmesi/bellek/model boyutu daha düşük bir seçenek belirlenebilir mi? | Eğitim duvar süresi, tekil/toplu CPU tahmin gecikmesi, maksimum RAM, serileştirilmiş model boyutu; Word tablosuyla uyumlu işleme hızı (akış/sn) | Aynı CPU, iş parçacığı sayısı ve sabit batch; ısınma ve tekrarlı ölçümler; önce betimsel olarak yakın adaylar | Süre güven aralıkları bağımsız tekrarlar üzerinden; gerektiğinde eşleştirilmiş farklar | Mutlak F1 farkı ≤0,01 ile yakınlık; ardından kaynak göstergelerinde ≥%20 fark |

Bu marjlar **test öncesi karar kuralı adaylarıdır**, istatistiksel anlamlılık veya eşdeğerlik kanıtı değildir. AS3'te eşdeğerlik iddiası için ayrı test ve önceden belirlenmiş marj gerekir. Enerji ölçümü planlanmamıştır; hız/kaynak üstünlüğü henüz ölçülmemiştir.

AS2 eşikleri ve bütün hiperparametreler yalnız eğitim/doğrulamada seçilir. Normal doğrulama kaydı 2.000'in altındaysa %1 FPR hedefi birincil kesin iddia olarak sunulmaz; güven aralığıyla keşifsel raporlanır. Bu asgari sayı onay bekleyen taslak karardır.

## Normal sınıf azınlığı ve ölçüt yorumu

Gerçek veri kartındaki CICIoMT2024 sayıları 230.339 normal / 8.775.013 toplamdır (yaklaşık %2,625). Saldırı çoğunlukta olduğundan tüm kayıtları saldırı sayan kullanışsız bir karar bile yüksek doğruluk ve yüksek saldırı F1 verebilir. Bu nedenle doğruluk veya saldırı F1 tek başına yeterli değildir; AS1'in mevcut ölçütleri korunurken **FPR ve normal sınıf kesinliği birlikte temel yorum ölçütleri** olarak raporlanmalıdır.

Saldırı pozitif sınıf kabul edildiğinde FPR = FP/(FP+TN), yani normal trafiğin yanlış alarm oranıdır. Normal sınıf kesinliği = TN/(TN+FN), yani normal tahmin edilen trafik içinde gerçekten normal olanların oranıdır; saldırı sınıfı kesinliğiyle veya normal sınıf duyarlılığı (1−FPR) ile karıştırılmaz. Hiç normal tahmin yoksa normal sınıf kesinliği tanımsızdır; 1 olarak gösterilmez. Az normal örnek, düşük FPR tahmininin belirsizliğini artırır; güven aralığı ve payda sayısı açıklanmalıdır.

`configs/deney.yaml` içindeki %20 doğrulama oranı, model başına 20 deneme ve [11, 23, 47, 71, 101] tohumları mevcut aday tasarımdır. Sağlayıcı eğitimindeki 192.732 normalin %20'si yaklaşık 38.546 kayıttır; bu yalnız aritmetik beklentidir, **oluşturulmuş doğrulama bölmesinin sayısı değildir**. Nihai doğrulama bölmesi, özellik dışlama listesi ve karar kuralları bu aşamada kesinleştirilmedi.

## Kesinleşmiş değişmez ilkeler
1. CICIoMT2024: Birincil Wi-Fi/MQTT CSV; resmi train/test öncelikle denetlenir. Oturum çakışması varsa grup bazlı alternatif koşul testten önce tasarlanır.
2. WUSTL-EHMS-2020: Ayrı ikincil analiz; veri setleri birleştirilmez ve doğrudan cross-dataset transfer yapılmış gibi sunulmaz.
3. Beş model: LR, RF, XGBoost, LightGBM, CatBoost. Derin öğrenme deney kapsamına girmez.
4. Eksik veri, ölçekleme, kodlama ve özellik seçimi eğitim verisinden öğrenilir; test verisi **asla** ayar seçimi/özellik seçimi için kullanılmaz.
5. İkili görev: Normal/Benign = 0; gerçek saldırı etiketleri = 1. Denetimde kullanılan dönüşüm `configs/ciciomt_labels.json` ve `docs/veri_karti.md` içinde kayıtlıdır; nihai deney kararları taslaktır.
6. Sızıntı alanları yalnız MAC değil; IP, oturum, cihaz, yakalama zamanı ve test düzenini ele veren vekiller açısından denetlenir.
7. Tek/çok sınıflı görevler, protokoller ve farklı veri setleri birbirine karıştırılmaz.
8. Başarısız/olumsuz deneyler dahil bütün test sonuçları raporlanır; deney sonrası eşik oynanmaz.

## Veri incelemesi ve protokolü dondurma kapısı
- Dosyalar, lisans, boyut, SHA-256, etiketler, normal sayısı, tekrarlar ve train/test satır/oturum örtüşmesi belgeye girilir.
- Model arama alanları ve bütçeler, en az 5 tohum, kıstaslar ve istatistiksel yöntem yazılıp gözden geçirilir.
- Gerçek CSV ön denetimi ve kaynak manifesti 4 Aralık teslimi kapsamındadır; çıktılar `docs/veri_karti.md` ve `docs/cakisma_raporu.md` içindedir.
- **Henüz gerçekleştirilmedi:** nihai doğrulama bölmesi, eğitim, bağımsız test performansı ve deneysel sonuçlar. Protokol taslaktır; bu aşamada etiket oluşturulmaz.
- İlk bağımsız test ölçümünden önce `configs/deney.yaml` + `docs/protokol.md` commit edilip `protokol-v1` Git etiketi oluşturulur.
