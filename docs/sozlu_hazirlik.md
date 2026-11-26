# Danışman görüşmesi: üç temel çalışmayı tartışma notları

Aşağıdaki notlar, hocanın seçtiği makaleler için **konuşma iskeletidir**; özgün PDF'leri okuma ve kontrol etme yükümlülüğünün yerini almaz.

## Rahaman vd. (2026) — WUSTL-EHMS-2020, sızıntıya duyarlılık

**Temel soru:** Ağ kayıtlarının kaynağını/etiketleme düzenini ele veren bilgi, yüksek saldırı tespit başarısını olduğundan yüksek gösteriyor mu?

- WUSTL-EHMS-2020'nin resmî tanımında sınıf etiketlerinin **kaynak MAC adresi** üzerinden oluşturulduğu belirtilir.
- Bu nedenle kimlik alanları, etiketle ilişkili doğrudan veya dolaylı kısayol oluşturabilir.
- Çalışmamıza uyarlama: kimlik alanları korunmuş ablasyon koşulu ile kimlik alanları çıkarılmış ana koşulu **aynı geçerli veri bölmesi** üzerinde karşılaştırmak.
- Sınırlılık: MAC alanını silmek dolaylı sızıntının tamamen giderildiğini kanıtlamaz; zaman/oturum/cihaz vekilleri ayrıca incelenmelidir.

## Tawfik vd. (2026) — CICIoMT2024, şüpheli özellikler

**Temel soru:** Veri yakalama düzeninden türeyen bazı alanlar ağ saldırısının kendisi yerine kayıt oturumunu mu tanımlar?

- Hocanın tam metin kontrolünde `identificador` ve `IAT` için yüksek NMI bildirilmiştir; bu alanlar ön incelemede özellikle gözden geçirilmelidir.
- Yüksek ilişkili olmak tek başına veri sızıntısı ispatı değildir; özelliklerin kaynağı, ne zaman üretildiği ve hedefe erişim olup olmadığı araştırılmalıdır.
- Çalışmamıza uyarlama: bu alanları otomatik silmek yerine önce neden şüpheli olduklarını kayda geçirmek, sonra korunan/çıkarılan koşullarda farkı ölçmek.
- Sınırlılık: Çalışmanın çoklu model/çok sınıflı sonucu bizim beş klasik ML modelimizin test sonucuyla doğrudan eşit sayılamaz.

## Palaniappan ve Sengan (2026, özellik seçimi) — kaynak/performans dengesi

**Temel soru:** Daha az sayıda özellik kullanılırken %1 FPR koşulunda ne kadar saldırı yakalanabiliyor?

- Hocanın kontrol ettiği çalışmada CICIoMT2024 için 43'ten 15 özelliğe düşüş ve %1 FPR'de recall 0,938, PR-AUC 0,956 raporlanmıştır.
- Çalışmamız için katkı: yalnız doğruluk raporlamak yerine, doğrulamada seçilmiş FPR eşiği ve CPU maliyetini birlikte ele almak.
- Sınırlılık: Makalenin deneme bölmeleri, etiket yapısı ve özellik seçim bütçesi aynı değilse sayılarımız doğrudan üstünlük kıyası oluşturmaz.

## Görüşmede sorulursa

**Neden beş klasik model?** Araştırma hipotezimiz yeni mimari üretmek değil; sızıntı, yanlış alarm ve kaynak tüketimi kontrol edildiğinde **model sıralamasının ne ölçüde değiştiğini** ölçmek.

**Neden iki veri seti birleştirilmedi?** Özellik uzayları ve etiketleme düzenleri farklı; ayrı analiz gerçekçi olmayan dış doğrulama iddiasını önlüyor.

**%1 FPR neden zor?** Normal doğrulama sayısı yetersizse eşik tahmini oynaktır; doğrulamada seçilen eşik, kilitli testte %1'in mutlaka sağlandığını garanti etmez.
